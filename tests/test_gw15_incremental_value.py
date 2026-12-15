"""GW15 cumulative incremental value audit: does blending change any pick?

Uses only archived, real prospectively frozen and independently scored GW6–GW15
fixture-by-approach rows. No model refitting or new forecasts. The identical
adaptive and fixed picks are a critical product/candidate economics finding.
"""
from pathlib import Path
import unittest
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
FILE=ROOT/"data/live/evaluations/2026_27_gw06_gw15_comparable_fixture_scores.csv"
KEY=["Gameweek","FixtureDate","HomeTeam","AwayTeam"]


class GW15IncrementalValueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not FILE.is_file():
            raise unittest.SkipTest("GW15 100-match cumulative immutable archive not available yet")
        cls.data=pd.read_csv(FILE)
        if len(cls.data)!=380:
            raise AssertionError("Expected 380 same-fixture model predictions")

    def paired(self,a,b):
        df=self.data
        left=df.loc[df.Approach.eq(a),KEY+["Prediction","Correct","LogLoss","MulticlassBrier"]]
        right=df.loc[df.Approach.eq(b),KEY+["Prediction","Correct","LogLoss","MulticlassBrier"]]
        # Adaptive was registered at GW8, whereas the other models exist
        # since GW6. Pair *only* the shared prospective eligible fixtures.
        common=set(left.Gameweek)&set(right.Gameweek)
        left=left[left.Gameweek.isin(common)]
        right=right[right.Gameweek.isin(common)]
        p=left.merge(right,on=KEY,how="outer",validate="one_to_one",indicator=True,suffixes=("_a","_b"))
        self.assertTrue(p._merge.eq("both").all())
        self.assertTrue(p.ActualResult.notna().all() if "ActualResult" in p else True)
        return p

    def test_fixed_vs_market_differences_only_six_of_100_with_zero_net_accuracy_gain(self):
        p=self.paired("Fixed 40/60","Market-only")
        self.assertEqual(len(p),100)
        diff=p.Prediction_a.ne(p.Prediction_b)
        self.assertEqual(int(diff.sum()),6)
        self.assertEqual(int(p.loc[diff,"Correct_a"].sum()),2)
        self.assertEqual(int(p.loc[diff,"Correct_b"].sum()),2)
        self.assertEqual(int(p.Correct_a.sum()),47)
        self.assertEqual(int(p.Correct_b.sum()),47)
        self.assertGreater(float((p.LogLoss_a-p.LogLoss_b).mean()),0)

    def test_fixed_vs_model2_changed_nine_and_added_four_correct_results(self):
        p=self.paired("Fixed 40/60","Model 2")
        self.assertEqual(len(p),100)
        diff=p.Prediction_a.ne(p.Prediction_b)
        self.assertEqual(int(diff.sum()),9)
        self.assertEqual(int(p.loc[diff,"Correct_a"].sum()),5)
        self.assertEqual(int(p.loc[diff,"Correct_b"].sum()),1)
        self.assertEqual(int(p.Correct_a.sum()-p.Correct_b.sum()),4)

    def test_adaptive_never_changed_fixed_argmax_in_all_80_eligible_fixtures(self):
        p=self.paired("Adaptive","Fixed 40/60")
        self.assertEqual(len(p),80)
        self.assertFalse(p.Prediction_a.ne(p.Prediction_b).any())
        self.assertEqual(int(p.Correct_a.sum()),36)
        self.assertEqual(int(p.Correct_b.sum()),36)
        # The altered probability vectors are not identical, but their
        # proper scores are marginally worse over this specific finite cohort.
        self.assertGreater(float((p.LogLoss_a-p.LogLoss_b).mean()),0)
        self.assertGreater(float((p.MulticlassBrier_a-p.MulticlassBrier_b).mean()),0)

    def test_100_fixture_draw_issue_is_historical_evidence_not_new_tuning(self):
        fixed=self.data.loc[self.data.Approach.eq("Fixed 40/60")]
        self.assertEqual(len(fixed),100)
        self.assertEqual(int(fixed.ActualResult.eq("D").sum()),29)
        self.assertEqual(int(fixed.Prediction.eq("D").sum()),0)


if __name__=="__main__":
    unittest.main()
