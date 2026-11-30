"""GW12 exact cumulative source consistency; no mutation of frozen artefacts."""
import unittest
import pandas as pd
import numpy as np

from scripts.complete_gw12_postmatch import ROOT, build_cumulative


class GW12CumulativeTests(unittest.TestCase):
    def test_rebuilds_all_70_archived_fixtures_and_50_match_adaptive_window(self):
        fixtures,summary,missing=build_cumulative()
        self.assertEqual(len(fixtures),260)
        self.assertEqual(set(summary.Window),{"GW6-GW12","GW8-GW12"})
        full=summary.set_index(["Window","Approach"])
        self.assertEqual(int(full.loc[("GW6-GW12","Model 2"),"Correct"]),31)
        self.assertEqual(int(full.loc[("GW6-GW12","Fixed 40/60"),"Correct"]),34)
        self.assertEqual(int(full.loc[("GW6-GW12","Market-only"),"Correct"]),34)
        self.assertEqual(int(full.loc[("GW8-GW12","Adaptive"),"Correct"]),23)
        self.assertEqual(int(full.loc[("GW6-GW12","Fixed 40/60"),"ActualDraws"]),17)
        self.assertEqual(int(full.loc[("GW6-GW12","Fixed 40/60"),"SelectedDraws"]),0)
        self.assertEqual(len(missing),2)
        self.assertEqual(sorted(missing.Gameweek.to_list()),[11,12])

    def test_published_cumulative_scorecard_reconciles_against_unmodified_sources(self):
        _,computed,_=build_cumulative()
        saved=pd.read_csv(ROOT/"data/live/evaluations/2026_27_gw06_gw12_comparable_summary.csv")
        columns=["Window","Approach"]
        current=computed.set_index(columns).sort_index()
        published=saved.set_index(columns).sort_index()
        self.assertEqual(current.index.to_list(),published.index.to_list())
        for col in ["Matches","Correct","Accuracy","LogLoss","MulticlassBrier",
                    "ActualDraws","SelectedDraws","ColdStartFixtures","ColdStartCorrect"]:
            np.testing.assert_allclose(current[col].to_numpy(),published[col].to_numpy(),atol=1e-10)


if __name__=="__main__":
    unittest.main()
