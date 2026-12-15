"""Fetch ten official FPL full-time results matched to the exact frozen snapshot.

Never synthesises scores. Does not claim independent verification: publishing a
postmatch evaluation additionally requires the separate externally checked
fixture-results manifest. No result is written if any fixture is unfinished.
"""
from __future__ import annotations
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from scripts.gameweek_release_gate import read_ten, fixture_keys, timestamp
from scripts.run_gameweek_once import fetch_json, team_name


def original_snapshot(root: Path, gameweek: int, predictions: list[dict]):
    folder = root / "data/live/players/h07_snapshots"
    keys = {int(row["FixtureId"]) for row in predictions}
    found = []
    for item in sorted(folder.iterdir()) if folder.is_dir() else []:
        if not item.is_dir() or not (item / "manifest.json").is_file():
            continue
        meta = json.loads((item / "manifest.json").read_text(encoding="utf-8"))
        if int(meta.get("Gameweek", -1)) != gameweek:
            continue
        if not (item / "fixtures.json").is_file() or not (item / "bootstrap.json").is_file():
            continue
        fixtures = json.loads((item / "fixtures.json").read_text(encoding="utf-8"))
        archived = {int(x["id"]): x for x in fixtures if x.get("event") == gameweek}
        if set(archived) == keys:
            found.append((item, archived, json.loads((item / "bootstrap.json").read_text(encoding="utf-8"))))
    if len(found) != 1:
        raise ValueError(f"Expected exactly one matching immutable GW{gameweek} FPL source snapshot; found {len(found)}")
    return found[0]


def collect(root: Path, gameweek: int, live_fixtures: list | None = None):
    root = Path(root)
    if not 1 <= gameweek <= 38:
        raise ValueError("Invalid gameweek")
    live = root / "data/live"
    prefix = f"2026_27_gw{gameweek:02d}"
    predictions = read_ten(live / "predictions" / f"{prefix}_predictions.csv")
    fixture_keys(predictions, gameweek)
    out = live / "results" / f"{prefix}_results.csv"
    if out.exists():
        raise FileExistsError("Official results already archived; no overwrite")
    if set(str(r.get("FixtureIdSource")) for r in predictions) != {"FPL"}:
        raise ValueError("Only FPL identity-supported 2026/27 snapshots accepted")
    source, archived, bootstrap = original_snapshot(root, gameweek, predictions)
    if live_fixtures is None:
        live_fixtures, _ = fetch_json("https://fantasy.premierleague.com/api/fixtures/")
    current = {int(f["id"]): f for f in live_fixtures if f.get("event") == gameweek}
    if len(current) != 10 or set(current) != set(archived):
        raise ValueError("Live FPL fixture IDs do not match frozen gameweek")
    teams = {int(t["id"]): team_name(t["name"]) for t in bootstrap["teams"]}
    collected = []
    for prediction in predictions:
        fixture_id = int(prediction["FixtureId"])
        previous, now = archived[fixture_id], current[fixture_id]
        if any(previous.get(field) != now.get(field) for field in ("id","event","team_h","team_a")):
            raise ValueError(f"Fixture identity changed: {fixture_id}")
        home = teams[int(now["team_h"])]
        away = teams[int(now["team_a"])]
        if (home, away) != (prediction["HomeTeam"],prediction["AwayTeam"]):
            raise ValueError(f"Frozen team-name identity changed: {fixture_id}")
        original_kickoff = timestamp(str(previous["kickoff_time"]))
        frozen_kickoff = timestamp(str(prediction["KickoffUTC"]))
        actual_kickoff = timestamp(str(now["kickoff_time"]))
        captured = timestamp(str(prediction["PredictionTimestamp"]))
        if original_kickoff != frozen_kickoff or actual_kickoff <= captured:
            raise ValueError(f"Invalid archived/actual kickoff chronology: {fixture_id}")
        if now.get("finished") is not True or now.get("team_h_score") is None or now.get("team_a_score") is None:
            raise ValueError(f"GW{gameweek} unfinished fixture {fixture_id}: nothing published")
        hg, ag = int(now["team_h_score"]), int(now["team_a_score"])
        if min(hg, ag) < 0:
            raise ValueError("Negative full-time goals")
        code = "H" if hg > ag else "A" if hg < ag else "D"
        collected.append({
            "ResultTimestamp": datetime.now(timezone.utc).isoformat(),
            "Season": "2026/27", "Gameweek": gameweek, "FixtureId": fixture_id,
            "FixtureDate": prediction["FixtureDate"], "HomeTeam": home, "AwayTeam": away,
            "APIHomeTeam": home, "APIAwayTeam": away, "Status": "FINISHED",
            "ActualHomeGoals": hg, "ActualAwayGoals": ag, "ActualScore": f"{hg}-{ag}",
            "ActualResult": home if code == "H" else away if code == "A" else "Draw",
            "ActualResultCode": code,
            "APIWinner": "HOME_TEAM" if code == "H" else "AWAY_TEAM" if code == "A" else "DRAW",
            "LastUpdated": now.get("kickoff_time"), "OriginalKickoffUTC": original_kickoff.isoformat(),
            "ActualKickoffUTC": actual_kickoff.isoformat(),
            "ScheduleChanged": original_kickoff != actual_kickoff,
        })
    if len(collected) != 10:
        raise ValueError("Incomplete full-time batch")
    return out, collected, source


def publish(root: Path, gameweek: int):
    out, rows, source = collect(root, gameweek)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"GW{gameweek:02d}: 10/10 FINISHED FPL score rows saved once: {out}")
    print(f"Original source snapshot: {source}")
    print("Independent third-party verification STILL REQUIRED before scoring")
    return out
