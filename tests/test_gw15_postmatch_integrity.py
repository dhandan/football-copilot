"""GW15 strict immutable four-way postmatch and cumulative source acceptance.

Skips before completed GW15 outputs exist; asserts exact frozen source joins and
pre-registered metrics after official final scores have been archived.
"""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"data/live"
P="2026_27_gw15"
KEYS=["FixtureDate","HomeTeam","AwayTeam"]


class GW15PostmatchIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=BASE/"results"/f"{P}_results.csv"
        score=BASE/"evaluations"/f"{P}_four_way_fixture_scores.csv"
        if not source.is_file() or not score.is_file():
            raise unittest.SkipTest("GW15 final FPL scores and evaluation not yet frozen")
        cls.original=pd.read_csv(BASE/"predictions"/f"{P}_predictions.csv")
        cls.actual=pd.read_csv(source)
        cls.fixed=pd.read_csv(BASE/"challenger_predictions"/f"{P}_market_shadow_predictions.csv")
        cls.adaptive=pd.read_csv(BASE/"challenger_predictions"/f"{P}_adaptive_confidence_v1.csv")
        cls.scores=pd.read_csv(score)
        cls.summary=pd.read_csv(BASE/"evaluations"/f"{P}_four_way_summary.csv")
        cls.cumulative=pd.read_csv(BASE/"evaluations/2026_27_gw06_gw15_comparable_summary.csv")
        cls.audit=pd.read_csv(BASE/"evaluations/2026_27_gw06_gw15_comparable_fixture_scores.csv")
        cls.tracker=pd.read_csv(BASE/"evaluations/2026_27_season_performance.csv")

    def test_archived_fpl_final_ten_scores_against_original_fixture_ids(self):
        orig,act=self.original,self.actual
        self.assertEqual(len(orig),10)
        self.assertEqual(len(act),10)
        self.assertEqual(int(act.ActualResultCode.eq("D").sum()),3)
        self.assertTrue(act.Status.eq("FINISHED").all())
        self.assertTrue(orig.ActualResult.isna().all())
        self.assertTrue(orig.Gameweek.eq(15).all())
        self.assertTrue(orig.ModelVersion.eq("Model2_v1.0").all())
        joined=orig[KEYS+["FixtureId","KickoffUTC","PredictionTimestamp"]].merge(
            act[KEYS+["FixtureId","OriginalKickoffUTC","ActualKickoffUTC"]],
            on=KEYS,how="outer",validate="one_to_one",indicator=True,suffixes=("_p","_r"))
        self.assertEqual(len(joined),10)
        self.assertTrue(joined._merge.eq("both").all())
        self.assertTrue(joined.FixtureId_p.eq(joined.FixtureId_r).all())
        self.assertTrue(pd.to_datetime(joined.KickoffUTC,utc=True).eq(
            pd.to_datetime(joined.OriginalKickoffUTC,utc=True)).all())
        self.assertTrue((pd.to_datetime(joined.PredictionTimestamp,utc=True) <
                         pd.to_datetime(joined.ActualKickoffUTC,utc=True)).all())

    def test_each_frozen_approach_scores_five_out_of_ten_without_posthoc_changes(self):
        self.assertEqual(len(self.scores),40)
        self.assertEqual(len(self.summary),4)
        self.assertEqual(set(self.summary.Matches),{10})
        self.assertEqual(set(self.summary.Correct),{5})
        self.assertEqual(set(self.summary.PredictedDraws),{0})
        self.assertEqual(set(self.summary.ActualDraws),{3})
        self.assertTrue(self.fixed.ForecastRole.eq("ProvisionalChampion").all())
        self.assertTrue(self.fixed.ModelWeight.eq(.4).all())
        self.assertTrue(self.fixed.MarketWeight.eq(.6).all())
        self.assertTrue(self.adaptive.ForecastRole.eq("ProspectiveChallenger").all())
        self.assertEqual(int(self.original.MostLikelyScore.astype(str).eq("1-1").sum()),8)
        # Probability quality from individually scored fixtures must match the archived
        # four-row summary to machine precision, not merely round-trip broad accuracy.
        for metric in ("LogLoss","MulticlassBrier"):
            direct=self.scores.groupby("Approach")[metric].mean()
            recorded=self.summary.set_index("Approach")[metric]
            np.testing.assert_allclose(direct.loc[recorded.index],recorded,atol=1e-12,rtol=0)

    def test_cumulative_100_and_80_matched_game_cohorts_not_overwritten(self):
        self.assertEqual(len(self.audit),380)
        self.assertGreaterEqual(len(self.tracker), 15)
        self.assertEqual(self.tracker.Gameweek.tolist(), list(range(1, len(self.tracker) + 1)))
        self.assertEqual(set(self.cumulative.Window),{"GW6-GW15","GW8-GW15"})
        overall=self.cumulative.loc[self.cumulative.Window.eq("GW6-GW15")]
        same=self.cumulative.loc[self.cumulative.Window.eq("GW8-GW15")]
        self.assertEqual(set(overall.Matches),{100})
        self.assertEqual(set(same.Matches),{80})
        self.assertEqual(set(overall.Approach),{"Model 2","Market-only","Fixed 40/60"})
        self.assertEqual(set(same.Approach),{"Model 2","Market-only","Fixed 40/60","Adaptive"})
        self.assertFalse(self.audit.duplicated(["Gameweek"]+KEYS+["Approach"]).any())
        self.assertTrue(self.audit.groupby(["Gameweek","Approach"]).size().eq(10).all())


if __name__=="__main__":
    unittest.main()
