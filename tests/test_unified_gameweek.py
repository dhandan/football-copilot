"""Regression of immutable GW15 sources and isolated synthetic GW16 rollover.

No live network, no bookmaker requests, and no historical file mutations.
"""
from __future__ import annotations
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from scripts.gameweek_fpl_results import collect, original_snapshot, publish as publish_results
from scripts.gameweek_cumulative import calculate, publish as publish_cumulative
from scripts.gameweek_journal import publish as publish_journal
from scripts.gameweek_postmatch_journal import publish as publish_postmatch
from scripts.gameweek_docs import publish as publish_docs
from scripts.gameweek_run import release
from scripts.score_gameweek_four_way import ROOT


class UnifiedGameweekTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def copy(self, src, dst):
        target=self.root/dst
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/src,target)
        return target

    def test_mutation_requires_explicit_authorisation(self):
        for phase in ("freeze","results","score"):
            with self.subTest(phase=phase),self.assertRaisesRegex(ValueError,"authorise-write-once"):
                release(self.root,16,phase,False)

    def test_gw15_journal_parity_from_frozen_sources(self):
        stem="2026_27_gw15"
        for source in (
            f"data/live/predictions/{stem}_predictions.csv",
            f"data/live/challenger_predictions/{stem}_market_shadow_predictions.csv",
            f"data/live/challenger_predictions/{stem}_adaptive_confidence_v1.csv"
        ):
            self.copy(source,source)
        market_dir=ROOT/"data/live/market"
        names=list(market_dir.glob(f"{stem}_opening_market_official_*.csv"))
        self.assertEqual(len(names),1)
        self.copy(f"data/live/market/{names[0].name}",f"data/live/market/{names[0].name}")
        output=publish_journal(self.root,15)
        text=output.read_text(encoding="utf-8")
        self.assertIn("GW15",text)
        self.assertIn("40/60",text)
        self.assertIn("Liverpool",text)
        with self.assertRaises(FileExistsError):
            publish_journal(self.root,15)

    def test_fpl_results_require_ten_finished_and_write_once(self):
        stem="2026_27_gw15"
        self.copy(f"data/live/predictions/{stem}_predictions.csv",
                  f"data/live/predictions/{stem}_predictions.csv")
        original, archived, bootstrap = original_snapshot(ROOT,15,
            pd.read_csv(ROOT/f"data/live/predictions/{stem}_predictions.csv").to_dict("records"))
        snapshot = f"data/live/players/h07_snapshots/{original.name}"
        for name in ("manifest.json","fixtures.json","bootstrap.json"):
            self.copy(f"{snapshot}/{name}",f"{snapshot}/{name}")
        final = pd.read_csv(ROOT/f"data/live/results/{stem}_results.csv")
        scores={int(r.FixtureId):(int(r.ActualHomeGoals),int(r.ActualAwayGoals))
                for r in final.itertuples(index=False)}
        current=[]
        for fixture in archived.values():
            row=dict(fixture)
            row["finished"]=True
            row["team_h_score"],row["team_a_score"]=scores[int(row["id"])]
            current.append(row)
        output, rows, folder=collect(self.root,15,current)
        self.assertEqual(len(rows),10)
        self.assertFalse(output.exists())
        current[0]["finished"]=False
        with self.assertRaisesRegex(ValueError,"unfinished"):
            collect(self.root,15,current)
        self.assertFalse(output.exists())

    def test_synthetic_gw16_cumulative_preserves_prior_rows(self):
        source="data/live/evaluations/"
        old="2026_27_gw06_gw15_comparable_fixture_scores.csv"
        self.copy(source+old,source+old)
        fixture=pd.read_csv(ROOT/(source+"2026_27_gw15_four_way_fixture_scores.csv"))
        fixture=fixture.loc[fixture.Approach.ne("AdaptiveMarketConfidence_v1.0")].copy()
        fixture["Gameweek"]=16
        target=self.root/(source+"2026_27_gw16_four_way_fixture_scores.csv")
        target.parent.mkdir(parents=True,exist_ok=True)
        fixture.to_csv(target,index=False)
        summary=pd.read_csv(ROOT/(source+"2026_27_gw15_four_way_summary.csv"))
        summary=summary.loc[summary.Approach.ne("AdaptiveMarketConfidence_v1.0")].copy()
        summary["Gameweek"]=16
        summary.to_csv(self.root/(source+"2026_27_gw16_four_way_summary.csv"),index=False)
        for section in ("predictions","results"):
            self.copy(f"data/live/{section}/2026_27_gw15_{'predictions' if section=='predictions' else 'results'}.csv",
                      f"data/live/{section}/2026_27_gw16_{'predictions' if section=='predictions' else 'results'}.csv")
        tracker=self.copy(source+"2026_27_season_performance.csv",source+"2026_27_season_performance.csv")
        # Replay the historical rollover with only the header and GW1–15.
        tracker.write_bytes(b"".join(tracker.read_bytes().splitlines(keepends=True)[:16]))
        before=tracker.read_bytes()
        new_rows,roll,season,_,_,_=calculate(self.root,16)
        self.assertEqual(len(new_rows),410)
        self.assertEqual(set(roll.loc[roll.Window.eq("GW6-GW16"),"Matches"]),{110})
        self.assertEqual(set(roll.loc[roll.Window.eq("GW8-GW16"),"Matches"]),{90})
        self.assertEqual(set(roll.loc[roll.Approach.eq("Adaptive"),"Matches"]),{80})
        self.assertEqual(set(roll.loc[roll.Approach.eq("Adaptive"),"Window"]),{"GW8-GW15 (retired)"})
        self.assertEqual(int(season["Gameweek"]),16)
        outputs=publish_cumulative(self.root,16)
        self.assertEqual(len(outputs),3)
        self.assertTrue(tracker.read_bytes().startswith(before))
        self.assertEqual((self.root/(source+old)).read_bytes(),(ROOT/(source+old)).read_bytes())
        self.copy("reports/gw15_independent_results_manifest.json","reports/gw16_independent_results_manifest.json")
        post=publish_postmatch(self.root,16)
        self.assertIn("GW16",post.read_text(encoding="utf-8"))
        self.assertIn("110",post.read_text(encoding="utf-8"))
        with self.assertRaises(FileExistsError):
            publish_cumulative(self.root,16)

    def test_living_docs_append_both_stages_once(self):
        documents=[self.root/"README.md",self.root/"MODEL_CARD.md",self.root/"docs/index.md"]
        for path in documents:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text("# Original\n\nExisting historical content.\n",encoding="utf-8")
        published=publish_docs(self.root,16,"freeze")
        self.assertEqual(len(published),3)
        self.assertTrue(all("GW16-FREEZE-RELEASE" in p.read_text() for p in documents))
        published=publish_docs(self.root,16,"cumulative")
        self.assertEqual(len(published),3)
        self.assertTrue(all("GW16-CUMULATIVE-RELEASE" in p.read_text() for p in documents))
        previous={str(p):p.read_bytes() for p in documents}
        with self.assertRaises(FileExistsError):
            publish_docs(self.root,16,"freeze")
        self.assertEqual(previous,{str(p):p.read_bytes() for p in documents})

    def test_cumulative_rejects_missing_scorer(self):
        with self.assertRaises(FileNotFoundError):
            calculate(self.root,16)


if __name__ == "__main__":
    unittest.main()
