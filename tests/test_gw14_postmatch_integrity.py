"""Immutable GW14 actual result, reschedule, model role, cohort regression.

These tests only compare archived factual evidence; no model is fitted,
reweighted or regenerated. Tests execute on post-match PR with saved files.
"""
from pathlib import Path
import json
import unittest

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
LIVE=ROOT/"data/live"
P="2026_27_gw14"
KEY=["FixtureDate","HomeTeam","AwayTeam"]


class GW14PostmatchIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder=LIVE/"results"/f"{P}_results.csv"
        if not folder.is_file():
            raise unittest.SkipTest("GW14 post-match results not yet frozen; run after completed results")
        cls.pred=pd.read_csv(LIVE/"predictions"/f"{P}_predictions.csv")
        cls.result=pd.read_csv(folder)
        cls.model=pd.read_csv(LIVE/"challenger_predictions"/f"{P}_market_shadow_predictions.csv")
        cls.adaptive=pd.read_csv(LIVE/"challenger_predictions"/f"{P}_adaptive_confidence_v1.csv")
        cls.scored=pd.read_csv(LIVE/"evaluations"/f"{P}_four_way_fixture_scores.csv")
        cls.summary=pd.read_csv(LIVE/"evaluations"/f"{P}_four_way_summary.csv")
        cls.cumulative=pd.read_csv(LIVE/"evaluations/2026_27_gw06_gw14_comparable_summary.csv")
        cls.audit=pd.read_csv(LIVE/"evaluations/2026_27_gw06_gw14_comparable_fixture_scores.csv")

    def test_10_complete_fpl_scores_match_original_unchanged_fixture_ids(self):
        p=self.pred
        r=self.result
        self.assertEqual(len(p),10)
        self.assertEqual(len(r),10)
        self.assertEqual(int(r.ActualResultCode.eq("D").sum()),5)
        self.assertTrue(r.Status.eq("FINISHED").all())
        self.assertTrue(p.ActualResult.isna().all())
        self.assertTrue(p.ModelVersion.eq("Model2_v1.0").all())
        self.assertTrue(self.model.ChallengerVersion.eq("Model2_OpeningMarket_40_60_v1.0").all())
        self.assertTrue(self.adaptive.ExperimentVersion.eq("AdaptiveMarketConfidence_v1.0").all())
        both=p[KEY+["FixtureId","KickoffUTC","PredictionTimestamp"]].merge(
            r[KEY+["FixtureId","OriginalKickoffUTC","ActualKickoffUTC"]],
            on=KEY,validate="one_to_one",how="outer",indicator=True,suffixes=("_p","_r"))
        self.assertEqual(len(both),10)
        self.assertTrue(both._merge.eq("both").all())
        self.assertTrue(both.FixtureId_p.eq(both.FixtureId_r).all())
        self.assertTrue(pd.to_datetime(both.KickoffUTC,utc=True).eq(pd.to_datetime(both.OriginalKickoffUTC,utc=True)).all())
        self.assertTrue((pd.to_datetime(both.PredictionTimestamp,utc=True)<pd.to_datetime(both.ActualKickoffUTC,utc=True)).all())

    def test_reschedule_is_explicit_and_does_not_rewrite_original_freeze(self):
        changed=self.result[self.result.ScheduleChanged.astype(str).str.lower().eq("true")]
        self.assertEqual(len(changed),1)
        r=changed.iloc[0]
        self.assertEqual(r.FixtureId,137)
        self.assertEqual((r.HomeTeam,r.AwayTeam),("Man United","Coventry City"))
        self.assertEqual(r.OriginalKickoffUTC,"2026-12-05T15:00:00Z")
        self.assertEqual(r.ActualKickoffUTC,"2026-12-05T16:35:00Z")

    def test_independent_scoreboard_manifest_has_exact_ten_final_matches(self):
        audit=json.loads((ROOT/"reports/gw14_independent_results_manifest.json").read_text())
        self.assertGreaterEqual(len(audit["sources"]),2)
        manifest=pd.DataFrame(audit["fixture_results"])
        both=self.result[KEY+["ActualHomeGoals","ActualAwayGoals"]].merge(
            manifest,on=KEY,how="outer",validate="one_to_one",indicator=True,
            suffixes=("_fpl","_independent"))
        self.assertEqual(len(both),10)
        self.assertTrue(both._merge.eq("both").all())
        for goals in ("ActualHomeGoals","ActualAwayGoals"):
            self.assertTrue(both[f"{goals}_fpl"].eq(both[f"{goals}_independent"]).all())

    def test_complete_40_predictions_same_source_roles_and_metrics(self):
        self.assertEqual(len(self.scored),40)
        self.assertEqual(len(self.summary),4)
        self.assertTrue(self.summary.Matches.eq(10).all())
        s=self.summary.set_index("Approach")
        self.assertEqual(int(s.loc["Model2_v1.0","Correct"]),1)
        for approach in ("Market_only_GW14","Model2_OpeningMarket_40_60_v1.0","AdaptiveMarketConfidence_v1.0"):
            self.assertEqual(int(s.loc[approach,"Correct"]),2)
        self.assertTrue(self.summary.PredictedDraws.eq(0).all())
        self.assertTrue(self.summary.ActualDraws.eq(5).all())
        for name,rows in self.scored.groupby("Approach"):
            self.assertEqual(len(rows),10)
            self.assertEqual(int(rows.Correct.sum()),int(s.loc[name,"Correct"]))
            self.assertAlmostEqual(float(rows.LogLoss.mean()),float(s.loc[name,"LogLoss"]),places=11)
            self.assertAlmostEqual(float(rows.MulticlassBrier.mean()),float(s.loc[name,"MulticlassBrier"]),places=11)

    def test_cumulative_denominators_90_and_70_never_mixed(self):
        self.assertEqual(len(self.audit),340)
        c=self.cumulative
        self.assertEqual(set(c.Window),{"GW6-GW14","GW8-GW14"})
        self.assertEqual(set(c.loc[c.Window.eq("GW6-GW14"),"Matches"]),{90})
        self.assertEqual(set(c.loc[c.Window.eq("GW8-GW14"),"Matches"]),{70})
        common=c.loc[c.Window.eq("GW6-GW14")].set_index("Approach")
        self.assertEqual(int(common.loc["Model 2","Correct"]),38)
        self.assertEqual(int(common.loc["Market-only","Correct"]),42)
        self.assertEqual(int(common.loc["Fixed 40/60","Correct"]),42)
        self.assertEqual(set(common.ActualDraws),{26})
        self.assertEqual(set(common.SelectedDraws),{0})
        self.assertNotIn("Adaptive",common.index)
        later=c.loc[c.Window.eq("GW8-GW14")].set_index("Approach")
        self.assertEqual(int(later.loc["Adaptive","Correct"]),31)
        self.assertEqual(int(later.loc["Model 2","Correct"]),30)
        season=pd.read_csv(LIVE/"evaluations/2026_27_season_performance.csv")
        # Historical GW14 archive must remain unchanged even after the
        # live season tracker legitimately gains GW15, GW16, and later rows.
        self.assertEqual(season.Gameweek.tolist()[:14],list(range(1,15)))
        self.assertEqual(len(set(season.Gameweek)),len(season))
        gw14=season.loc[season.Gameweek.eq(14)].iloc[0]
        self.assertEqual(int(gw14.ModelCorrect),1)
        self.assertEqual(int(gw14.ActualDraws),5)

if __name__=="__main__":
    unittest.main()
