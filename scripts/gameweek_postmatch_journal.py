"""Publish a separate source-backed post-match journal, leaving pre-match frozen."""
from __future__ import annotations
from pathlib import Path

import pandas as pd

from scripts.score_gameweek_four_way import verify_manifest


def publish(root: Path, gameweek: int):
    root = Path(root)
    out = root / "docs/gameweeks" / f"GW{gameweek:02d}_POSTMATCH.md"
    if out.exists():
        raise FileExistsError("Post-match journal already exists; no overwrite")
    live = root / "data/live"
    stem = f"2026_27_gw{gameweek:02d}"
    summary = pd.read_csv(live/"evaluations"/f"2026_27_gw06_gw{gameweek:02d}_comparable_summary.csv")
    tracker = pd.read_csv(live/"evaluations"/"2026_27_season_performance.csv")
    if len(summary) != 7 or list(tracker.Gameweek) != list(range(1,gameweek+1)):
        raise ValueError("Cumulative archival release not complete")
    season = tracker.iloc[-1].to_dict()
    results = pd.read_csv(live/"results"/f"{stem}_results.csv")
    manifest = verify_manifest(root, gameweek, results)
    four = pd.read_csv(live/"evaluations"/f"{stem}_four_way_summary.csv")
    if len(four)!=3 or not four.Matches.eq(10).all():
        raise ValueError("Incomplete four-way scorecard")
    labels = {"Model2_v1.0":"Model 2 benchmark","Market_only_GW15":"Market-only external",
              "Model2_OpeningMarket_40_60_v1.0":"Fixed 40/60 provisional primary",
              "AdaptiveMarketConfidence_v1.0":"Adaptive unpromoted shadow"}
    table = "\n".join(f"| {labels[row.Approach]} | {int(row.Correct)}/10 | {float(row.Accuracy):.1%} | {float(row.LogLoss):.6f} | {float(row.MulticlassBrier):.6f} |"
                       for row in four.itertuples(index=False))
    cumul = "\n".join(f"| {r.Window} | {r.Approach} | {int(r.Correct)}/{int(r.Matches)} | {float(r.Accuracy):.1%} | {float(r.LogLoss):.6f} | {float(r.MulticlassBrier):.6f} |"
                      for r in summary.itertuples(index=False))
    content=f"""# 2026/27 GW{gameweek:02d} — official post-match retrospective

**All ten FINISHED FPL results archived; independently documented fixture-by-fixture verification passed.**
This document is separate from the immutable [pre-match journal](GW{gameweek:02d}.md).

## Three active prospective methods, same ten matches

| Method / governance role | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---:|---:|---:|---:|
{table}

- Actual draws: **{int(season['ActualDraws'])}/10**; Model2 argmax draw selections: **{int(season['PredictedDraws'])}/10**.
- Model2 modal exact-score hits: **{int(season['ExactScores'])}/10**; cold-start correctness: **{int(season['ColdStartCorrect'])}/{int(season['ColdStartMatches'])}**.
- Market-only is an **external reference**, not an automatic promotion candidate.
- Fixed 40/60 is the **unchanged provisional primary**; adaptive v1.0 was **retired after GW15** and its 80-match evaluation remains historical evidence only.
- Never treat this small gameweek as proof of ≥56% accuracy or a causal effect.

## Prospective equal-fixture cumulative performance

| Window | Method | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---|---:|---:|---:|---:|
{cumul}

## Audit links and governance

- [Original frozen 10-gameweek results](../../data/live/results/{stem}_results.csv)
- [Source-by-source independent check](../../{manifest.relative_to(root)})
- [Four-way fixture-level scoring](../../data/live/evaluations/{stem}_four_way_fixture_scores.csv)
- [Four-way gameweek summary](../../data/live/evaluations/{stem}_four_way_summary.csv)
- [Cumulative same-fixture scoring](../../data/live/evaluations/2026_27_gw06_gw{gameweek:02d}_comparable_fixture_scores.csv)
- [Season performance tracker](../../data/live/evaluations/2026_27_season_performance.csv)

This journal documents completed numerical analysis only. The full release also
requires V2 current-gameweek freshness tests, docs navigation and model-card
governance review, CI release and issue/board status reconciliation.
No forecast, historical gameweek archive, model weight or odds snapshot changed.
"""
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open("x",encoding="utf-8") as handle:
        handle.write(content)
    return out
