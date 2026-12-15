"""Exact browser complaints: two questions must answer from real historical data.

These independent acceptance cases deliberately run with NO Ollama and NO
Groq, so narrow V2 routing cannot silently fall into a dead model and hide
the failure behind a generic exception. All answers are grounded in DuckDB.
"""
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from agent.general_match_analyst import try_verified_source_question, catalog

ROOT=Path(__file__).resolve().parent.parent
APP=str(ROOT/"app"/"streamlit_app.py")

WIN_QUESTION="which club has the most wins over the period the data goes back?"
STREAK_QUESTION="Which Premier League team had the longest unbeaten run in 2023/24?"


class UserComplaintSourceAcceptance(unittest.TestCase):
    def test_all_loaded_seasons_win_leader_without_model(self):
        result=try_verified_source_question(WIN_QUESTION)
        self.assertIsNotNone(result)
        self.assertTrue(result["complete"])
        q=result["evidence"][0]["arguments"]
        self.assertEqual(q["mode"],"aggregate")
        self.assertEqual(q["metric"],"wins")
        self.assertEqual(q["group_by"],["Team"])
        self.assertEqual(q["seasons"],[])
        rows=result["evidence"][0]["result"]["data"]
        self.assertGreater(len(rows),20)
        self.assertTrue(all(int(x["MetricValue"])>=int(rows[-1]["MetricValue"]) for x in rows))
        self.assertEqual(rows[0]["MetricValue"],
                         max(x["MetricValue"] for x in rows))
        self.assertIn("ALL loaded historical seasons",result["answer"])
        self.assertEqual(result["planner_requests"],0)

    def test_explicit_historical_streak_without_model(self):
        result=try_verified_source_question(STREAK_QUESTION)
        self.assertIsNotNone(result)
        q=result["evidence"][0]["arguments"]
        self.assertEqual(q["mode"],"streak")
        self.assertEqual(q["seasons"],["2023/24"])
        self.assertEqual(q["streak"],"unbeaten")
        rows=result["evidence"][0]["result"]["data"]
        self.assertEqual(rows[0]["Length"],max(x["Length"] for x in rows))
        self.assertTrue(all(x["SourceMatches"]==38 for x in rows))
        self.assertIn(rows[0]["Team"],result["answer"])
        self.assertIn("2023/24",result["answer"])

    def test_does_not_invent_player_or_current_season_data(self):
        for question in ("Which player had the most wins in 2023/24?",
                         "Which club has most wins this season?",
                         "Who scored the most goals in the 90th minute?",
                         "Who had the longest unbeaten run across all five seasons?"):
            with self.subTest(question=question):
                self.assertIsNone(try_verified_source_question(question))

    def test_no_model_main_browser_answers_both_original_questions(self):
        with patch("agent.groq_v2.groq_ready",return_value=False), \
             patch("agent.general_match_analyst.local_ollama_ready",return_value=False):
            app=AppTest.from_file(APP,default_timeout=55).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            self.assertTrue(next(t.value for t in app.get("toggle")
                                 if t.label=="V2 facts-first chat"))
            for question in (WIN_QUESTION,STREAK_QUESTION):
                app.chat_input[0].set_value(question).run()
                self.assertEqual(len(app.exception),0,list(app.exception))
                answer=app.session_state["conversation"][-1]
                self.assertTrue(answer.get("v2_verified"),answer)
                self.assertIn("database/football.duckdb",answer["content"])
                self.assertNotIn("couldn't complete that analysis",answer["content"])
                self.assertNotIn("AI model is unavailable",answer["content"])
            self.assertEqual(len(app.session_state["conversation"]),4)

    def test_unavailable_ai_is_explicit_not_generic_exception(self):
        with patch("agent.groq_v2.groq_ready",return_value=False), \
             patch("agent.general_match_analyst.local_ollama_ready",return_value=False):
            app=AppTest.from_file(APP,default_timeout=45).run()
            app.chat_input[0].set_value(
                "Could opponents' strength explain Liverpool's improved form?"
            ).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            answer=app.session_state["conversation"][-1]["content"]
            self.assertIn("not active",answer)
            self.assertNotIn("couldn't complete that analysis",answer)


if __name__=="__main__":
    unittest.main()
