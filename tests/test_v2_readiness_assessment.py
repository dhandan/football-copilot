"""Formal V2 release assessment must not turn curated offline success into hosted GO."""
import unittest
from scripts.evaluate_v2_readiness import assess


class ReadinessAssessmentTests(unittest.TestCase):
    def test_all_offline_gates_green_still_no_hosted_promotion(self):
        actual=assess({"cases":40,"verified_acceptance_passed":40,
                       "fully_answered":34,"safe_unsupported":6})
        self.assertEqual(actual["facts_first_regression_gate"],"PASS")
        self.assertEqual(actual["general_promotion_decision"],"NO_GO")
        self.assertEqual(actual["remote_groq_live_quality_and_latency"],"NOT_OBSERVED")
        self.assertEqual(actual["blind_human_originated_query_quality"],"NOT_OBSERVED")

    def test_safely_unsupported_is_not_falsely_counted_as_answered(self):
        fake=assess({"cases":40,"verified_acceptance_passed":40,
                     "fully_answered":40,"safe_unsupported":0})
        self.assertEqual(fake["facts_first_regression_gate"],"FAIL")
        self.assertEqual(fake["general_promotion_decision"],"NO_GO")

    def test_incomplete_offline_regression_fails(self):
        fake=assess({"cases":40,"verified_acceptance_passed":39,
                     "fully_answered":34,"safe_unsupported":6})
        self.assertEqual(fake["facts_first_regression_gate"],"FAIL")
        self.assertEqual(fake["general_promotion_decision"],"NO_GO")


if __name__=="__main__":
    unittest.main()
