"""Read-only parameterised safety checks for gameweek releases.

This is a preflight/evaluation gate, NOT a forecast or result writer.
Usage: python -m scripts.gameweek_release_gate --gameweek 16 --stage freeze
       python -m scripts.gameweek_release_gate --gameweek 16 --stage evaluate
"""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
from scripts.gameweek_model_governance import adaptive_eligible, require_no_adaptive_release

def read_ten(path):
    if not path.is_file():
        raise ValueError(f"Missing required file: {path}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if len(rows) != 10:
        raise ValueError(f"{path.name}: expected 10 fixtures, got {len(rows)}")
    return rows

def fixture_keys(rows, gameweek):
    fields = ("FixtureDate", "HomeTeam", "AwayTeam")
    if any(not all(r.get(f, "").strip() for f in fields) for r in rows):
        raise ValueError("Incomplete fixture identity")
    keys = {tuple(r[f] for f in fields) for r in rows}
    if len(keys) != 10:
        raise ValueError("Duplicate fixtures")
    for r in rows:
        if r.get("Gameweek") and int(r["Gameweek"]) != gameweek:
            raise ValueError("Wrong gameweek")
        if r.get("Season") and r["Season"] != "2026/27":
            raise ValueError("Wrong season")
    return keys

def timestamp(raw):
    try:
        value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (ValueError, AttributeError) as exc:
        raise ValueError("Missing or malformed timestamp") from exc
    if value.tzinfo is None:
        raise ValueError("Timestamp must include UTC offset")
    return value.astimezone(timezone.utc)

def validate(root, gameweek, stage):
    """Fail closed and never write, fetch, or recalculate a frozen artefact."""
    root = Path(root)
    if not 1 <= gameweek <= 38:
        raise ValueError("Gameweek outside 1..38")
    if stage not in ("freeze", "evaluate"):
        raise ValueError("Stage must be freeze or evaluate")
    prefix = f"2026_27_gw{gameweek:02d}"
    live = root / "data" / "live"
    model = live / "predictions" / f"{prefix}_predictions.csv"
    fixed = live / "challenger_predictions" / f"{prefix}_market_shadow_predictions.csv"
    adaptive = live / "challenger_predictions" / f"{prefix}_adaptive_confidence_v1.csv"
    results = live / "results" / f"{prefix}_results.csv"
    markets = sorted((live / "market").glob(f"{prefix}_opening_market_official_*.csv"))
    require_no_adaptive_release(root, gameweek)
    if stage == "freeze":
        journal = root / "docs" / "gameweeks" / f"GW{gameweek:02d}.md"
        if any(p.exists() for p in (model, fixed, adaptive, results, journal)) or markets:
            raise ValueError("Official gameweek already exists; refuse new freeze")
        return {"gameweek": gameweek, "stage": stage, "status": "READY_FOR_SOURCE_PREFLIGHT"}
    if len(markets) != 1:
        raise ValueError(f"Need exactly one immutable official market capture, got {len(markets)}")
    paths = {"Model2": model, "Fixed": fixed, "Market": markets[0], "Results": results}
    if adaptive_eligible(gameweek):
        paths["Adaptive"] = adaptive
    data = {name: read_ten(path) for name, path in paths.items()}
    identities = {name: fixture_keys(rows, gameweek) for name, rows in data.items()}
    if any(keys != identities["Model2"] for keys in identities.values()):
        raise ValueError("Source fixture sets do not match exactly")
    fields = ("FixtureDate", "HomeTeam", "AwayTeam")
    lookup = {name: {tuple(r[f] for f in fields): r for r in data[name]}
              for name in ("Model2", "Fixed", "Market")}
    for key in identities["Model2"]:
        p, f, m = (lookup[n][key] for n in ("Model2", "Fixed", "Market"))
        kickoff = timestamp(p.get("KickoffUTC", ""))
        if timestamp(p.get("PredictionTimestamp", "")) >= kickoff:
            raise ValueError("Model2 prediction captured after kickoff")
        if timestamp(m.get("SnapshotTimestamp", "")) >= kickoff:
            raise ValueError("Market capture after kickoff")
        if p.get("ModelVersion") != "Model2_v1.0":
            raise ValueError("Unexpected Model2 version")
        if f.get("ChallengerVersion") != "Model2_OpeningMarket_40_60_v1.0":
            raise ValueError("Unexpected fixed blend version")
        if f.get("SnapshotType") != "OFFICIAL":
            raise ValueError("Not an official fixed blend")
        if abs(float(f.get("ModelWeight", "nan")) - .4) > 1e-9 or abs(float(f.get("MarketWeight", "nan")) - .6) > 1e-9:
            raise ValueError("Official weights changed")
    for r in data["Results"]:
        if r.get("Status") != "FINISHED":
            raise ValueError("Partial results; evaluation is forbidden")
        try:
            h, a = int(r["ActualHomeGoals"]), int(r["ActualAwayGoals"])
        except (KeyError, ValueError) as exc:
            raise ValueError("Missing actual goals") from exc
        if min(h, a) < 0:
            raise ValueError("Negative actual goals")
        outcome = "H" if h > a else "A" if h < a else "D"
        if r.get("ActualResultCode") != outcome:
            raise ValueError("Actual result disagrees with score")
    return {"gameweek": gameweek, "stage": stage, "status": "COMPLETE_SOURCE_BUNDLE", "fixtures": 10}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek", type=int, required=True)
    parser.add_argument("--stage", choices=("freeze", "evaluate"), required=True)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    print(validate(args.root, args.gameweek, args.stage))

if __name__ == "__main__":
    main()
