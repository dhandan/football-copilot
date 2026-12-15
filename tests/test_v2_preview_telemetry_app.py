"""Headless real Streamlit preview telemetry/ratings acceptance.

This tests the actual preview app with no Groq key. It is not a real browser,
not a remote hosted session and does not generate human feedback ratings.
"""
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app/v2_groq_preview.py")


class PreviewTelemetryAcceptance(unittest.TestCase):
    def setUp(self):
        self.disabled = patch.dict(os.environ, {"FOOTBALL_GROQ_ENABLED": "0"})
        self.disabled.start()
        self.addCleanup(self.disabled.stop)
        self.app = AppTest.from_file(APP, default_timeout=35).run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))

    def test_verified_answer_exposes_actual_metadata_without_remote_model(self):
        self.app.button(key="sample_Recent form").click().run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))
        assistant = self.app.session_state["v2_private_messages"][-1]
        self.assertTrue(assistant["quality"]["completed"])
        self.assertEqual(assistant["quality"]["remote_requests"], 0)
        self.assertGreaterEqual(assistant["quality"]["elapsed_ms"], 0)
        self.assertEqual(assistant["quality"]["route"], "deterministic_investigation")
        self.assertEqual(assistant["quality"]["rating"], None)
        self.assertTrue(any("Session quality" in str(x.value)
                            for x in self.app.markdown))

    def test_feedback_is_optional_and_reset_discards_metadata(self):
        self.app.button(key="sample_Recent form").click().run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))
        good = next(b for b in self.app.button if b.label == "Useful")
        good.click().run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))
        messages = self.app.session_state["v2_private_messages"]
        self.assertEqual(messages[-1]["quality"]["rating"], "useful")
        self.app.button(key="sample_Five-match trend").click().run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))
        self.assertEqual(len(self.app.session_state["v2_private_messages"]), 4)
        clear = next(b for b in self.app.button if b.label == "Clear conversation")
        clear.click().run()
        self.assertEqual(len(self.app.exception), 0, list(self.app.exception))
        self.assertEqual(self.app.session_state["v2_private_messages"], [])


if __name__ == "__main__":
    unittest.main()
