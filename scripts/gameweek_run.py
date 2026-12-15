"""One parameterised authorised 2026/27 release runner.

Freeze: live FPL source + genuine UK odds using the EXISTING untouched Model2/
40-60 logic, then registered adaptive and a source-derived journal.
Results: all ten FINISHED official FPL records, original fixture identity audit.
Score: only after independent ten-score manifest is reviewed/committed.
Writes are exclusive/write-once. A failed stage is NOT blindly retried.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

from scripts.gameweek_release_gate import read_ten, validate
from scripts.gameweek_lifecycle import execute
from scripts.gameweek_adaptive_freeze import freeze as freeze_adaptive
from scripts.gameweek_fpl_results import publish as fetch_results
from scripts.gameweek_journal import publish as write_journal\nfrom scripts.gameweek_cumulative import calculate as check_cumulative, publish as publish_cumulative\nfrom scripts.gameweek_postmatch_journal import publish as write_postmatch
from scripts.gameweek_docs import publish as update_docs
from scripts.run_gameweek_once import fpl_data, get_fixtures

ROOT = Path(__file__).resolve().parent.parent


def latest_completed_previous(root: Path, gameweek: int):
    if gameweek < 2:
        return
    prev = root / "data/live/results" / f"2026_27_gw{gameweek-1:02d}_results.csv"
    rows = read_ten(prev)
    if any(r.get("Status") != "FINISHED" or not r.get("ActualResultCode") for r in rows):
        raise ValueError(f"GW{gameweek-1} results not complete; refuse source leakage")


def live_preflight(root: Path, gameweek: int):
    validate(root, gameweek, "freeze")
    latest_completed_previous(root, gameweek)
    bootstrap, fixtures, _ = fpl_data(False)  # genuinely fresh official FPL, never archived data
    frame = get_fixtures(bootstrap, fixtures, gameweek)
    hours = (frame.KickoffUTC - pd.Timestamp.now(tz="UTC")).dt.total_seconds() / 3600
    if len(frame) != 10 or frame.FixtureId.nunique() != 10:
        raise ValueError("Incomplete official FPL fixture IDs")
    if not hours.ge(24).all():
        raise ValueError(f"Pre-match T-24h policy failed: {int(hours.ge(24).sum())}/10")
    return {"fixtures": len(frame), "earliest_lead_hours": round(float(hours.min()),2)}


def release(root: Path, gameweek: int, phase: str, authorised=False):
    root = Path(root).resolve()
    if not 1 <= gameweek <= 38:
        raise ValueError("Gameweek outside 1..38")
    if phase not in ("freeze", "results", "score", "cumulative"):
        raise ValueError("Unsupported release stage")
    if not authorised:
        raise ValueError("Official mutations require explicit --authorise-write-once")
    if phase == "freeze":
        gate = live_preflight(root, gameweek)
        if not os.getenv("ODDS_API_KEY"):
            raise ValueError("No live Odds API credential; refuse market fabrication")
        # The existing tested source/model/fixed implementation writes official
        # snapshots only after all FPL and bookmaker requests validate.
        # Subprocess gets no user-supplied shell or secret-bearing arguments.
        subprocess.run([sys.executable, "scripts/run_gameweek_once.py",
                        "--gameweek", str(gameweek)], cwd=root, check=True)
        adaptive, manifest = freeze_adaptive(root, gameweek)
        journal = write_journal(root, gameweek)
        updated = update_docs(root, gameweek, "freeze")
        return {"phase":phase, "gameweek":gameweek, "source":gate,
                "adaptive":str(adaptive), "manifest":str(manifest),"journal":str(journal),
                "documentation": [str(p) for p in updated]}
    if phase == "results":
        # The collector fails before writing if ANY FPL match is unfinished.
        source = fetch_results(root, gameweek)
        return {"phase":phase,"gameweek":gameweek,"results":str(source),
                "independently_verified":False}
    # No scoring without separately reviewed manifest and already archived FPL
    # ten-match snapshot; never re-fetch results or recalculate forecasts.
    return execute(root, gameweek, "score", do_publish=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek",type=int,required=True)
    parser.add_argument("--phase",choices=("freeze","results","score","cumulative"),required=True)
    parser.add_argument("--authorise-write-once",action="store_true")
    args = parser.parse_args()
    print(release(ROOT,args.gameweek,args.phase,args.authorise_write_once))


if __name__ == "__main__":
    main()
