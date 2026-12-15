"""Main Streamlit routes general AI plans into real verified match calculations.

A mocked LLM output simulates only a plan, NOT football values or a successful
live Groq/Qwen deployment. All displayed numbers come from real DuckDB rows.
"""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app" / "streamlit_app.py")


class MainAppGeneralAITests(unittest.TestCase):
    def test_main_app_general_question_executes_real_db(self):
        def planner(system, question, response_format):
            self.assertIn("Loaded catalog:", system)
            self.assertIn("clean sheets", question.lower())
            return json.dumps({"queries":[{
                "mode":"aggregate","seasons":["2023/24"],
                "group_by":["Team"],"metric":"clean_sheets","limit":5
            }]})
        with patch("agent.groq_v2.groq_ready",return_value=True),\
             patch("agent.groq_v2._chat",side_effect=planner):
            app=AppTest.from_file(APP,default_timeout=55).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            ai=[t for t in app.get("toggle") if t.label=="AI general match analyst (experimental)"]
            self.assertEqual(len(ai),1)
            self.assertFalse(ai[0].value)
            ai[0].set_value(True).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            app.chat_input[0].set_value(
                "Which teams kept the most clean sheets in 2023/24?"
            ).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            debug=app.session_state["debug_info"]
            self.assertTrue(any(item.get("routing")=="general_ai_plan_verified"
                                for item in debug))
            assistant=app.session_state["conversation"][-1]
            self.assertTrue(assistant.get("v2_verified"))
            self.assertIn("2023/24",assistant["content"])
            self.assertIn("clean sheets",assistant["content"])
            self.assertIn("database/football.duckdb",assistant["content"])

    def test_without_model_main_v2_facts_first_remains_enabled(self):
        with patch("agent.groq_v2.groq_ready",return_value=False),\
             patch("agent.general_match_analyst.local_ollama_ready",return_value=False):
            app=AppTest.from_file(APP,default_timeout=45).run()
            self.assertEqual(len(app.exception),0,list(app.exception))
            switches={t.label:t.value for t in app.get("toggle")}
            self.assertFalse(switches["AI general match analyst (experimental)"])
            self.assertTrue(switches["V2 facts-first chat"])


if __name__=="__main__":
    unittest.main()
