"""Prove private V2 session metrics are honest and never leak chat content."""
import json
import unittest

from agent.v2_session_quality import (
    failed_turn, json_report, measure_turn, rate_turn, report,
)


class PrivateSessionQualityTests(unittest.TestCase):
    def test_observed_real_tool_trace_and_no_private_strings(self):
        data = {
            "route": "deterministic_investigation", "complete": True,
            "answer": "SECRET_FROM_USER_MESSAGE",
            "trace": ["tool:form_summary", "synthesis_rejected_grounding"],
            "evidence": [{"tool": "form_summary", "result": {
                "source": "SECRET_RAW_SOURCE", "data": [{"GoalsFor": 5}]}}],
        }
        turn = measure_turn(data, 100.75, 0)
        self.assertEqual(turn["synthesis"], "rejected")
        self.assertEqual(turn["evidence_items"], 1)
        self.assertTrue(turn["completed"])
        safe = json_report([turn])
        self.assertNotIn("SECRET", safe)
        self.assertNotIn("form_summary", safe)
        self.assertEqual(json.loads(safe)["turns"], 1)

    def test_real_synthesis_observations_are_not_invented(self):
        accepted = measure_turn({"route": "legacy_v2", "complete": True,
                                 "trace": ["synthesis_accepted"]}, 20, 1)
        absent = measure_turn({"route": "deterministic_investigation",
                               "complete": True, "trace": []}, 10, 0)
        observed = report([accepted, absent])
        self.assertEqual(observed["synthesis_attempts_observed"], 1)
        self.assertEqual(observed["synthesis_accepted_observed"], 1)
        self.assertEqual(observed["synthesis_acceptance_rate"], 1)
        self.assertEqual(observed["remote_requests"], 1)

    def test_even_sample_p50_and_nearest_rank_p95(self):
        values = [measure_turn({"route": "unsupported", "complete": False}, n, 0)
                  for n in (10, 20, 30, 100)]
        outcome = report(values)
        self.assertEqual(outcome["p50_ms"], 25)
        self.assertEqual(outcome["p95_ms"], 100)
        self.assertEqual(outcome["completed"], 0)

    def test_empty_summary_does_not_claim_performance(self):
        result = report([])
        self.assertEqual(result["turns"], 0)
        self.assertIsNone(result["p50_ms"])
        self.assertIsNone(result["completion_rate"])
        self.assertIsNone(result["synthesis_acceptance_rate"])

    def test_ratings_and_safe_error(self):
        a = failed_turn(44, 2)
        b = measure_turn({"route": "deterministic_investigation", "complete": True},
                         10, 0)
        rate_turn(a, "needs_work")
        rate_turn(b, "useful")
        outcome = report([a, b])
        self.assertEqual(outcome["safe_errors"], 1)
        self.assertEqual(outcome["rated_turns"], 2)
        self.assertEqual(outcome["useful_ratings"], 1)
        self.assertEqual(outcome["needs_work_ratings"], 1)
        with self.assertRaises(ValueError):
            rate_turn(b, "excellent")

    def test_bad_timing_or_remote_request_count_fails(self):
        for value, requests in ((float("nan"), 0), (-1, 0), (10, -1)):
            with self.assertRaises(ValueError):
                measure_turn({"route": "unsupported"}, value, requests)


if __name__ == "__main__":
    unittest.main()
