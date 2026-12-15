"""Prove the generic scorer reproduces archived GW15 without modifying it."""
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.score_gameweek_four_way import ROOT, calculate, publish, verify_manifest


class ParameterizedFourWayTests(unittest.TestCase):
    def test_gw15_real_archive_matches_original_retrospective(self):
        scores, summary, manifest = calculate(ROOT, 15)
        self.assertTrue(manifest.is_file())
        self.assertEqual(len(scores), 40)
        self.assertEqual(len(summary), 4)
        self.assertEqual(set(summary.Gameweek), {15})
        self.assertEqual(set(scores.Gameweek), {15})
        self.assertEqual(set(summary.Correct), {5})
        self.assertEqual(set(summary.ActualDraws), {3})
        self.assertEqual(set(summary.PredictedDraws), {0})
        self.assertEqual(set(summary.Matches), {10})
        existing = pd.read_csv(ROOT / "data/live/evaluations/2026_27_gw15_four_way_summary.csv")
        observed = summary.set_index("Approach").sort_index()
        original = existing.set_index("Approach").sort_index()
        for metric in ("Correct", "Accuracy", "LogLoss", "MulticlassBrier", "ActualDraws", "PredictedDraws"):
            self.assertTrue((abs(observed[metric] - original[metric]) < 1e-10).all(), metric)

    def test_existing_gw15_outputs_cannot_be_overwritten(self):
        scores, summary, _ = calculate(ROOT, 15)
        with self.assertRaises(FileExistsError):
            publish(ROOT, 15, scores, summary)

    def test_independent_source_mismatch_rejected(self):
        result = pd.read_csv(ROOT / "data/live/results/2026_27_gw15_results.csv")
        original = json.loads((ROOT / "reports/gw15_independent_results_manifest.json").read_text())
        original["fixture_results"][0]["ActualHomeGoals"] = 99
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "reports/gw15_independent_results_manifest.json"
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps(original))
            with self.assertRaisesRegex(ValueError, "disagree"):
                verify_manifest(root, 15, result)

    def test_new_gameweek_without_independent_evidence_rejected(self):
        result = pd.read_csv(ROOT / "data/live/results/2026_27_gw15_results.csv")
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "mandatory"):
                verify_manifest(Path(folder), 16, result)


if __name__ == "__main__":
    unittest.main()
