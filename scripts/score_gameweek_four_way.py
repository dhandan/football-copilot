"""Parameterised write-once four-way scoring against independently audited results.

Reuses the previously accepted GW15 scoring maths; no forecasts are regenerated.
This does NOT fetch or independently verify results. Source verification must
produce a correctly reconciled reports/gwNN_independent_results_manifest.json.

Read-only: python -m scripts.score_gameweek_four_way --gameweek 15
Publish:   python -m scripts.score_gameweek_four_way --gameweek 16 --write
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import pandas as pd

from scripts.gameweek_release_gate import validate
from scripts.score_gw15_four_way import validate_and_score
from scripts.gameweek_model_governance import adaptive_eligible, require_no_adaptive_release, expected_approaches

ROOT = Path(__file__).resolve().parent.parent
KEYS = ("FixtureDate", "HomeTeam", "AwayTeam")


def verify_manifest(root: Path, gameweek: int, results: pd.DataFrame) -> Path:
    """Reconcile an existing independent source manifest; do not claim to re-fetch its links."""
    manifest_path = root / "reports" / f"gw{gameweek:02d}_independent_results_manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Independent result-verification manifest is mandatory")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    sources = manifest.get("sources", [])
    urls = [s.get("url", "") for s in sources if isinstance(s, dict)]
    if len(set(url for url in urls if url.startswith("https://"))) < 2:
        raise ValueError("At least two distinct documented external result sources required")
    external = manifest.get("fixture_results", [])
    if len(external) != 10:
        raise ValueError("Independent manifest must include exactly ten final results")
    manifest_keys = [tuple(str(r.get(field, "")) for field in KEYS) for r in external]
    if len(set(manifest_keys)) != 10:
        raise ValueError("Duplicate/missing independent fixture identities")
    actual = results.set_index(list(KEYS))
    if set(manifest_keys) != set(actual.index.tolist()):
        raise ValueError("Independent manifest and official archive fixture sets differ")
    for source in external:
        key = tuple(str(source[field]) for field in KEYS)
        row = actual.loc[key]
        if (int(source["ActualHomeGoals"]), int(source["ActualAwayGoals"])) != (
            int(row["ActualHomeGoals"]), int(row["ActualAwayGoals"])
        ):
            raise ValueError(f"Independent results disagree with official archive: {key}")
    return manifest_path


def calculate(root: Path, gameweek: int):
    """Score source-verified frozen vectors only; all operations in memory."""
    validate(root, gameweek, "evaluate")
    prefix = f"2026_27_gw{gameweek:02d}"
    live = root / "data" / "live"
    fixed = pd.read_csv(live / "challenger_predictions" / f"{prefix}_market_shadow_predictions.csv")
    require_no_adaptive_release(root, gameweek)
    adaptive = (pd.read_csv(live / "challenger_predictions" / f"{prefix}_adaptive_confidence_v1.csv")
                if adaptive_eligible(gameweek) else None)
    results = pd.read_csv(live / "results" / f"{prefix}_results.csv")
    manifest = verify_manifest(root, gameweek, results)
    scores, summary = validate_and_score(fixed, adaptive, results, gameweek=gameweek)
    # The original tested scoring helper labels GW15. Replace metadata only,
    # without changing the validated probability vectors or scoring formula.
    summary["Gameweek"] = gameweek
    scores.insert(0, "Gameweek", gameweek)
    approaches = expected_approaches(gameweek)
    if len(scores) != 10 * len(approaches) or len(summary) != len(approaches) or set(summary.Approach) != set(approaches) or not summary["Matches"].eq(10).all():
        raise ValueError("Incomplete preregistered approaches or retired method included")
    if int(scores["Correct"].sum()) != int(summary["Correct"].sum()):
        raise ValueError("Fixture-level scoring does not reconcile to summary")
    return scores, summary, manifest


def publish(root: Path, gameweek: int, scores: pd.DataFrame, summary: pd.DataFrame):
    """Exclusive-create two official files; refuse either if already published."""
    folder = root / "data" / "live" / "evaluations"
    a = folder / f"2026_27_gw{gameweek:02d}_four_way_fixture_scores.csv"
    b = folder / f"2026_27_gw{gameweek:02d}_four_way_summary.csv"
    if a.exists() or b.exists():
        raise FileExistsError("Existing official evaluation; refusing any overwrite")
    folder.mkdir(parents=True, exist_ok=True)
    # Exclusive-create prevents even a concurrent process from overwriting a result.
    # If the second file fails, keep the first for audit, and fail closed.
    with a.open("x", encoding="utf-8", newline="") as output:
        scores.to_csv(output, index=False)
    with b.open("x", encoding="utf-8", newline="") as output:
        summary.to_csv(output, index=False)
    return a, b


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek", type=int, required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--write", action="store_true", help="Exclusive-create official evaluation files")
    args = parser.parse_args()
    scores, summary, manifest = calculate(args.root, args.gameweek)
    print(f"GW{args.gameweek:02d}: 10 verified finals, {len(scores)} frozen-method scoring rows")
    print(f"Manifest reconciled: {manifest}")
    print(summary[["Approach", "Matches", "Correct", "Accuracy", "LogLoss",
                   "MulticlassBrier", "ActualDraws", "PredictedDraws"]].to_string(index=False))
    if args.write:
        paths = publish(args.root, args.gameweek, scores, summary)
        print("PUBLISHED WRITE-ONCE:", *(str(p) for p in paths))
    else:
        print("READ-ONLY PASS: no files changed; add --write only after source verification")


if __name__ == "__main__":
    main()
