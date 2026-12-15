"""Offline timing report maths; no performance SLO or hosted-LLM claim."""
import unittest
from scripts.evaluate_v2_realworld_40 import latency_summary


class V2OfflineLatencyTests(unittest.TestCase):
    def test_even_sized_sample_uses_true_median_and_nearest_rank_p95(self):
        timings=[10.,20.,30.,100.]
        r=latency_summary([{"question_elapsed_ms":x} for x in timings])
        self.assertEqual(r["measured_questions"],4)
        self.assertEqual(r["median_ms"],25.)
        self.assertEqual(r["p95_ms"],100.)
        self.assertEqual(r["maximum_ms"],100.)
        self.assertIn("not Groq",r["measurement"])

    def test_absent_final_turn_is_not_measured_as_zero(self):
        r=latency_summary([{"question_elapsed_ms":None},
                           {"question_elapsed_ms":8.5}])
        self.assertEqual(r["measured_questions"],1)
        self.assertEqual(r["median_ms"],8.5)
        self.assertEqual(r["p95_ms"],8.5)

    def test_empty_timing_group_is_explictly_unknown(self):
        r=latency_summary([])
        self.assertEqual(r["measured_questions"],0)
        for key in ("median_ms","p95_ms","maximum_ms"):
            self.assertIsNone(r[key])


if __name__=="__main__":
    unittest.main()
