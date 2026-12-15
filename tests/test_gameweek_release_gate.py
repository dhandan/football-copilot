"""Isolated rollover and fail-closed release gate tests: no live API or writes."""
import csv
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from scripts.gameweek_release_gate import validate

class GameweekReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.gw = 17  # tests that safety checks aren't hard-coded to GW14/15/16
        self.prefix = "2026_27_gw17"
        self.base = self.root / "data/live"
        self.rows = []
        start = datetime(2027, 1, 2, 15, tzinfo=timezone.utc)
        for i in range(10):
            d = start + timedelta(days=i // 5)
            self.rows.append({
                "FixtureDate": d.date().isoformat(),
                "HomeTeam": f"Home{i}", "AwayTeam": f"Away{i}",
                "Season": "2026/27", "Gameweek": "17",
                "KickoffUTC": d.isoformat(),
                "PredictionTimestamp": (start - timedelta(days=2)).isoformat(),
                "SnapshotTimestamp": (start - timedelta(days=2)).isoformat(),
                "ModelVersion": "Model2_v1.0",
                "ChallengerVersion": "Model2_OpeningMarket_40_60_v1.0",
                "SnapshotType": "OFFICIAL",
                "ModelWeight": ".4", "MarketWeight": ".6",
                "Status": "FINISHED", "ActualHomeGoals": "2",
                "ActualAwayGoals": "1", "ActualResultCode": "H",
            })
        self.p = {
            "pred": self.base / "predictions" / f"{self.prefix}_predictions.csv",
            "fixed": self.base / "challenger_predictions" / f"{self.prefix}_market_shadow_predictions.csv",
            "adaptive": self.base / "challenger_predictions" / f"{self.prefix}_adaptive_confidence_v1.csv",
            "market": self.base / "market" / f"{self.prefix}_opening_market_official_20261220_100000.csv",
            "results": self.base / "results" / f"{self.prefix}_results.csv",
        }

    def write(self, name):
        p = self.p[name]
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)

    def bundle(self):
        for name in self.p:
            if name != "adaptive":
                self.write(name)

    def test_gw17_freeze_preflight_without_files(self):
        self.assertEqual(validate(self.root, 17, "freeze")["status"], "READY_FOR_SOURCE_PREFLIGHT")

    def test_freeze_refuses_existing_source(self):
        self.write("pred")
        with self.assertRaisesRegex(ValueError, "already exists"):
            validate(self.root, 17, "freeze")

    def test_complete_gw17_bundle(self):
        self.bundle()
        self.assertEqual(validate(self.root, 17, "evaluate")["fixtures"], 10)

    def test_partial_results_refused(self):
        self.rows[0]["Status"] = "IN_PROGRESS"
        self.bundle()
        with self.assertRaisesRegex(ValueError, "Partial results"):
            validate(self.root, 17, "evaluate")

    def test_retired_adaptive_gw17_release_refused(self):
        self.bundle()
        self.write("adaptive")
        with self.assertRaisesRegex(ValueError, "retired adaptive"):
            validate(self.root, 17, "evaluate")

    def test_duplicate_market_capture_refused(self):
        self.bundle()
        extra = self.p["market"].with_name(f"{self.prefix}_opening_market_official_20261220_110000.csv")
        extra.write_bytes(self.p["market"].read_bytes())
        with self.assertRaisesRegex(ValueError, "exactly one"):
            validate(self.root, 17, "evaluate")

    def test_post_kickoff_prediction_refused(self):
        self.rows[0]["PredictionTimestamp"] = self.rows[0]["KickoffUTC"]
        self.bundle()
        with self.assertRaisesRegex(ValueError, "after kickoff"):
            validate(self.root, 17, "evaluate")

    def test_wrong_weight_refused(self):
        self.rows[0]["MarketWeight"] = ".7"
        self.bundle()
        with self.assertRaisesRegex(ValueError, "weights changed"):
            validate(self.root, 17, "evaluate")

    def test_wrong_score_outcome_refused(self):
        self.rows[0]["ActualResultCode"] = "D"
        self.bundle()
        with self.assertRaisesRegex(ValueError, "disagrees"):
            validate(self.root, 17, "evaluate")

    def test_duplicate_fixtures_refused(self):
        self.rows[1]["HomeTeam"] = self.rows[0]["HomeTeam"]
        self.rows[1]["AwayTeam"] = self.rows[0]["AwayTeam"]
        self.rows[1]["FixtureDate"] = self.rows[0]["FixtureDate"]
        self.bundle()
        with self.assertRaisesRegex(ValueError, "Duplicate fixtures"):
            validate(self.root, 17, "evaluate")

    def test_unexpected_model_version_refused(self):
        self.rows[0]["ModelVersion"] = "Model2_v999"
        self.bundle()
        with self.assertRaisesRegex(ValueError, "Unexpected Model2"):
            validate(self.root, 17, "evaluate")

    def test_no_files_changed_by_evaluation(self):
        self.bundle()
        before = {name: p.read_bytes() for name, p in self.p.items() if p.exists()}
        validate(self.root, 17, "evaluate")
        self.assertEqual(before, {name: p.read_bytes() for name, p in self.p.items() if p.exists()})

if __name__ == "__main__":
    unittest.main()
