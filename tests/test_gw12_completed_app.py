"""Regression: completed GW11/GW12 app uses verified archived outputs, not reforecasting."""
import unittest
import re
import pandas as pd
from app.live_predictions import PREDICTION_DIR

from app.live_predictions import get_evaluation_file, get_completed_four_way_scorecard, get_latest_prediction_file


class CompletedGameweekAppTests(unittest.TestCase):
    def test_default_latest_gameweek_tracks_new_verified_freezes_independent_of_mtime(self):
        # A hard-coded GW14 expectation becomes factually wrong as soon as
        # GW15 is frozen. Read the actual immutable filename sequence instead.
        p=get_latest_prediction_file()
        self.assertIsNotNone(p)
        available = [
            int(match.group(1))
            for path in PREDICTION_DIR.glob("2026_27_gw??_predictions.csv")
            if (match := re.fullmatch(
                r"2026_27_gw(\d{2})_predictions\.csv", path.name))
        ]
        self.assertTrue(available)
        self.assertGreaterEqual(max(available),14)
        self.assertEqual(p.name, f"2026_27_gw{max(available):02d}_predictions.csv")
        if max(available) >= 15:
            latest=pd.read_csv(p)
            self.assertEqual(len(latest),10)
            self.assertTrue(latest.Gameweek.eq(max(available)).all())
            self.assertTrue(latest.ActualResult.isna().all())

    def test_gw11_gw12_have_complete_displayable_model2_evaluations(self):
        for gw,hits in ((11,5),(12,4)):
            with self.subTest(gameweek=gw):
                path=get_evaluation_file("2026/27",gw)
                self.assertIsNotNone(path)
                df=pd.read_csv(path)
                self.assertEqual(len(df),10)
                self.assertEqual(int(df.OutcomeCorrect.sum()),hits)
                self.assertEqual(len(set(df.FixtureId)),10)
                self.assertTrue(df.ActualScore.notna().all())

    def test_gw12_verified_four_way_is_all_four_registered_methods(self):
        df=get_completed_four_way_scorecard("2026/27",12)
        self.assertEqual(len(df),4)
        self.assertEqual(set(df.Correct),{"4/10"})
        self.assertEqual(set(df.Accuracy),{"40%"})
        fixed=df.loc[df.Method.str.startswith("Fixed 40/60")].iloc[0]
        self.assertAlmostEqual(float(fixed["Log Loss"]),1.1436,places=4)
        self.assertAlmostEqual(float(fixed.Brier),0.6979,places=4)
        self.assertIsNone(get_completed_four_way_scorecard("2026/27",8))
        self.assertIsNone(get_completed_four_way_scorecard("2025/26",12))

    def test_gw11_and_earlier_scored_weeks_show_archived_comparators(self):
        for gw in (9,10,11):
            with self.subTest(gameweek=gw):
                df=get_completed_four_way_scorecard("2026/27",gw)
                self.assertEqual(len(df),4)
                self.assertTrue(df.Correct.str.endswith("/10").all())


if __name__=="__main__":
    unittest.main()
