"""Live-app routing acceptance for genuinely unanticipated natural wording.

A mocked model tests the *routing* and deterministic data execution, not
general model understanding. The genuine model's own separate shadow workflow
must provide independent LLM planning evidence.
"""
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

APP=str(Path(__file__).resolve().parent.parent/"app"/"streamlit_app.py")
QUERY="give me a stack ranked table my club with most wins over the period of the database"


class RealUserOpenQuestionRouting(unittest.TestCase):
    def test_new_unprogrammed_wording_reaches_general_ai_without_manual_toggle(self):
        seen=[]
        def planner(system,question,format):
            seen.append(question)
            return json.dumps({"queries":[{"mode":"aggregate","metric":"wins",
                                            "group_by":["Team"],"direction":"desc",
                                            "limit":25}]})
        with patch("agent.groq_v2.groq_ready",return_value=True),\
             patch("agent.groq_v2._chat",side_effect=planner):
            app=AppTest.from_file(APP,default_timeout=60).run()
            self.assertEqual(list(app.exception),[])
            switch=next(x for x in app.get("toggle")
                        if x.label=="AI general match analyst (experimental)")
            self.assertTrue(switch.value)
            app.chat_input[0].set_value(QUERY).run()
            self.assertEqual(list(app.exception),[])
            self.assertEqual(seen,[QUERY])
            final=app.session_state["conversation"][-1]
            self.assertTrue(final.get("v2_verified"))
            self.assertIn("database/football.duckdb",final["content"])
            self.assertIn("Man City",final["content"])
            self.assertIn("129",final["content"])
            from analytics.football_analytics import get_teams
            relevant=[x for x in app.session_state["debug_info"]
                      if x.get("routing")=="general_ai_plan_verified"]
            self.assertEqual(len(relevant),1)
            self.assertEqual(relevant[0]["arguments"]["limit"],len(get_teams()))
            self.assertNotIn("couldn't complete",final["content"].lower())
            self.assertTrue(any(x.get("routing")=="general_ai_plan_verified"
                                for x in app.session_state["debug_info"]))

    def test_no_model_unsupported_wording_discloses_missing_planner(self):
        with patch("agent.groq_v2.groq_ready",return_value=False),\
             patch("agent.general_match_analyst.local_ollama_ready",return_value=False):
            app=AppTest.from_file(APP,default_timeout=55).run()
            self.assertEqual(list(app.exception),[])
            app.chat_input[0].set_value(QUERY).run()
            self.assertEqual(list(app.exception),[])
            response=app.session_state["conversation"][-1]["content"]
            self.assertIn("not active",response)
            self.assertNotIn("couldn't complete that analysis",response)
            self.assertTrue(any(x.get("routing")=="general_ai_not_enabled"
                                for x in app.session_state["debug_info"]))

    def test_failing_narrow_parser_does_not_crash_app(self):
        with patch("agent.groq_v2.groq_ready",return_value=False),\
             patch("agent.general_match_analyst.local_ollama_ready",return_value=False),\
             patch("agent.product_conversation_v2.ProductConversation.ask",
                   side_effect=RuntimeError("unexpected parser failure")):
            app=AppTest.from_file(APP,default_timeout=55).run()
            app.chat_input[0].set_value(QUERY).run()
            self.assertEqual(list(app.exception),[])
            response=app.session_state["conversation"][-1]["content"]
            self.assertIn("not active",response)
            self.assertNotIn("couldn't complete",response.lower())

    def test_prediction_routing_is_not_redirected_to_general_ai(self):
        with patch("agent.groq_v2.groq_ready",return_value=True),\
             patch("agent.groq_v2._chat",
                   side_effect=AssertionError("Model must not handle prediction")):
            app=AppTest.from_file(APP,default_timeout=55).run()
            app.chat_input[0].set_value("show predictions for GW8").run()
            self.assertEqual(list(app.exception),[])
            self.assertFalse(any(x.get("routing")=="general_ai_plan_verified"
                                 for x in app.session_state["debug_info"]))


if __name__=="__main__":
    unittest.main()
