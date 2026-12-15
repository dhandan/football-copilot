"""Issue #41 model retirement is enforced, without tampering with GW8-GW15.

Tests protect historical GW15 maths plus the first post-retirement release.
"""
import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.gameweek_model_governance import (
    adaptive_eligible, expected_approaches, require_no_adaptive_release
)
from scripts.score_gw15_four_way import validate_and_score
from scripts.gameweek_journal import publish as publish_journal
from scripts.gameweek_adaptive_freeze import freeze as freeze_adaptive
from scripts.score_gameweek_four_way import ROOT


class AdaptiveRetirementTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def copy(self, name):
        dst = self.root / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dst)
        return dst

    def test_no_new_adaptive_after_gw15(self):
        self.assertTrue(adaptive_eligible(15))
        self.assertFalse(adaptive_eligible(16))
        self.assertFalse(adaptive_eligible(17))
        self.assertEqual(len(expected_approaches(15)),4)
        self.assertEqual(len(expected_approaches(16)),3)
        require_no_adaptive_release(self.root, 16)
        path=self.root/"data/live/challenger_predictions/2026_27_gw16_adaptive_confidence_v1.csv"
        path.parent.mkdir(parents=True)
        path.write_text("unapproved extra forecast")
        with self.assertRaisesRegex(ValueError,"retired"):
            require_no_adaptive_release(self.root,16)

    def test_direct_generic_adaptive_freeze_refuses_gw16(self):
        with self.assertRaisesRegex(ValueError,"retired after GW15"):
            freeze_adaptive(self.root,16)

    def test_original_gw15_four_way_scores_are_unchanged(self):
        root=ROOT/"data/live"
        prefix="2026_27_gw15"
        fixed=pd.read_csv(root/"challenger_predictions"/f"{prefix}_market_shadow_predictions.csv")
        adaptive=pd.read_csv(root/"challenger_predictions"/f"{prefix}_adaptive_confidence_v1.csv")
        results=pd.read_csv(root/"results"/f"{prefix}_results.csv")
        rows, summary = validate_and_score(fixed,adaptive,results)
        self.assertEqual(len(rows),40)
        self.assertEqual(len(summary),4)
        prior=pd.read_csv(root/"evaluations"/f"{prefix}_four_way_summary.csv")
        for key in ("Correct","Accuracy","LogLoss","MulticlassBrier"):
            old=prior.set_index("Approach")[key].sort_index()
            new=summary.set_index("Approach")[key].sort_index()
            self.assertTrue((abs(old-new) < 1e-10).all(),key)

    def test_three_method_scoring_uses_same_frozen_vectors(self):
        root=ROOT/"data/live"
        prefix="2026_27_gw15"
        fixed=pd.read_csv(root/"challenger_predictions"/f"{prefix}_market_shadow_predictions.csv")
        results=pd.read_csv(root/"results"/f"{prefix}_results.csv")
        scores, summary=validate_and_score(fixed,None,results,gameweek=16)
        self.assertEqual(len(scores),30)
        self.assertEqual(len(summary),3)
        self.assertEqual(set(summary.Approach),set(expected_approaches(16)))
        original=pd.read_csv(root/"evaluations"/f"{prefix}_four_way_summary.csv")
        for label in expected_approaches(16):
            old=original.loc[original.Approach.eq(label)].iloc[0]
            new=summary.loc[summary.Approach.eq(label)].iloc[0]
            for key in ("Correct","Accuracy","LogLoss","MulticlassBrier"):
                self.assertAlmostEqual(float(old[key]),float(new[key]),places=10)

    def test_post_retirement_journal_never_requires_shadow(self):
        prefix="2026_27_gw16"
        originals="2026_27_gw15"
        for folder, suffix in (("predictions","predictions"),("challenger_predictions","market_shadow_predictions")):
            src=f"data/live/{folder}/{originals}_{suffix}.csv"
            dst=f"data/live/{folder}/{prefix}_{suffix}.csv"
            dataframe=pd.read_csv(ROOT/src)
            if "Gameweek" in dataframe:
                dataframe["Gameweek"]=16
            target=self.root/dst
            target.parent.mkdir(parents=True,exist_ok=True)
            dataframe.to_csv(target,index=False)
        sources=list((ROOT/"data/live/market").glob("2026_27_gw15_opening_market_official_*.csv"))
        self.assertEqual(len(sources),1)
        data=pd.read_csv(sources[0])
        if "Gameweek" in data:data["Gameweek"]=16
        dst=self.root/"data/live/market"/sources[0].name.replace("gw15","gw16")
        dst.parent.mkdir(parents=True)
        data.to_csv(dst,index=False)
        journal=publish_journal(self.root,16)
        content=journal.read_text()
        self.assertIn("retired after GW15",content)
        self.assertNotIn("Adaptive H/D/A",content)
        self.assertIn("Fixed H/D/A",content)
        self.assertFalse((self.root/"data/live/challenger_predictions/2026_27_gw16_adaptive_confidence_v1.csv").exists())


if __name__=="__main__":
    unittest.main()
