"""GW15 release check: latest app shows genuinely frozen fixed 40/60 primary.

Never regenerate or change the underlying model, market or GW15 snapshot.
"""
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from app.live_predictions import get_latest_prediction_file, display_provisional_primary

ROOT=Path(__file__).resolve().parents[1]
P="2026_27_gw15"
KEYS=["FixtureDate","FixtureTime","HomeTeam","AwayTeam"]


class GW15PrimaryDisplayTests(unittest.TestCase):
    def test_latest_prediction_file_selects_gw15_not_already_completed_gw14(self):
        path=get_latest_prediction_file()
        self.assertIsNotNone(path)
        self.assertEqual(path.name,f"{P}_predictions.csv")
        current=pd.read_csv(path)
        self.assertEqual(len(current),10)
        self.assertTrue(current.Gameweek.eq(15).all())
        self.assertTrue(current.ActualResult.isna().all())

    def test_latest_app_1x2_is_frozen_primary_not_market_or_model2(self):
        model=pd.read_csv(ROOT/"data/live/predictions"/f"{P}_predictions.csv")
        fixed=pd.read_csv(ROOT/"data/live/challenger_predictions"/f"{P}_market_shadow_predictions.csv")
        shown,is_primary=display_provisional_primary(model,"2026/27",15)
        self.assertTrue(is_primary)
        self.assertEqual(len(shown),10)
        self.assertTrue(shown.Model2PredictedResult.eq(model.PredictedResult).all())
        self.assertTrue(shown.MostLikelyScore.eq(model.MostLikelyScore).all())
        merged=shown.merge(fixed[KEYS+["ShadowHomeProbability","ShadowDrawProbability",
                         "ShadowAwayProbability","ShadowPredictedResult"]],
                         on=KEYS,validate="one_to_one")
        self.assertEqual(len(merged),10)
        for display,frozen in [
            ("HomeWinProbability","ShadowHomeProbability"),
            ("DrawProbability","ShadowDrawProbability"),
            ("AwayWinProbability","ShadowAwayProbability")]:
            np.testing.assert_allclose(merged[display].to_numpy(dtype=float),
                                       merged[frozen].to_numpy(dtype=float)*100,
                                       rtol=0,atol=1e-6)
        self.assertTrue((merged.Model2HomeWinProbability==model.HomeWinProbability).all())
        self.assertEqual(int(fixed.ShadowPredictedResult.eq("D").sum()),0)

    def test_wrong_gw15_team_never_silently_uses_unmatched_fixed_forecast(self):
        model=pd.read_csv(ROOT/"data/live/predictions"/f"{P}_predictions.csv")
        model.loc[0,"HomeTeam"]="Invalid fixture source"
        with self.assertRaisesRegex(ValueError,"fixture mismatch"):
            display_provisional_primary(model,"2026/27",15)


if __name__=="__main__":
    unittest.main()
