"""Single controlled 2026/27 official gameweek release runner.

Freeze: original Model2 + genuine UK odds/fixed 40/60, registered adaptive and
source-led journal. Results: only 10/10 FINISHED official FPL with frozen fixture
identity. Score: only after independent reviewed results manifest.
Cumulative: append current week and produce separate postmatch documentation.
Every stage is explicitly authorised and write-once; failures are not retried
by deleting or replacing a historic source.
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
from scripts.gameweek_independent_verify import publish as verify_independently
from scripts.gameweek_journal import publish as write_journal
from scripts.gameweek_cumulative import calculate as check_cumulative
from scripts.gameweek_cumulative import publish as publish_cumulative
from scripts.gameweek_postmatch_journal import publish as write_postmatch
from scripts.gameweek_docs import publish as update_docs
from scripts.run_gameweek_once import fpl_data, get_fixtures

ROOT = Path(__file__).resolve().parent.parent


def latest_completed_previous(root: Path, gameweek: int):
    if gameweek < 2:
        return
    previous = root / "data/live/results" / f"2026_27_gw{gameweek-1:02d}_results.csv"
    rows = read_ten(previous)
    if any(r.get("Status") != "FINISHED" or not r.get("ActualResultCode") for r in rows):
        raise ValueError(f"GW{gameweek-1} not complete; source leakage protection")


def live_preflight(root: Path, gameweek: int):
    validate(root, gameweek, "freeze")
    latest_completed_previous(root, gameweek)
    bootstrap, fixtures, _ = fpl_data(False)
    frame = get_fixtures(bootstrap, fixtures, gameweek)
    lead = (frame.KickoffUTC - pd.Timestamp.now(tz="UTC")).dt.total_seconds() / 3600
    if len(frame) != 10 or frame.FixtureId.nunique() != 10:
        raise ValueError("Incomplete official FPL source")
    if not lead.ge(24).all():
        raise ValueError(f"Pre-match T-24h policy failed: {int(lead.ge(24).sum())}/10")
    return {"fixtures": len(frame), "minimum_lead_hours": round(float(lead.min()),2)}


def release(root: Path, gameweek: int, phase: str, authorised=False):
    root = Path(root).resolve()
    if not 1 <= gameweek <= 38:
        raise ValueError("Gameweek outside 1..38")
    if phase not in ("freeze", "results", "verify", "score", "cumulative"):
        raise ValueError("Unsupported release stage")
    if not authorised:
        raise ValueError("Official mutations require explicit --authorise-write-once")
    if phase == "freeze":
        gate = live_preflight(root, gameweek)
        if not os.getenv("ODDS_API_KEY"):
            raise ValueError("Missing real Odds API secret, refuse market fabrication")
        subprocess.run([sys.executable, "scripts/run_gameweek_once.py",
                        "--gameweek", str(gameweek)], cwd=root, check=True)
        adaptive, manifest = freeze_adaptive(root, gameweek)
        journal = write_journal(root, gameweek)
        docs = update_docs(root, gameweek, "freeze")
        return {"phase":phase, "gameweek":gameweek, "source":gate,
                "adaptive":str(adaptive), "manifest":str(manifest),
                "journal":str(journal), "docs":[str(p) for p in docs]}
    if phase == "results":
        source = fetch_results(root, gameweek)
        return {"phase":phase,"gameweek":gameweek,"results":str(source),
                "independently_verified":False}
    if phase == "verify":
        path = verify_independently(root, gameweek)
        return {"phase":phase, "gameweek":gameweek, "manifest":str(path)}
    if phase == "score":
        return execute(root, gameweek, "score", do_publish=True)
    journal = root / "docs/gameweeks" / f"GW{gameweek:02d}_POSTMATCH.md"
    if journal.exists():
        raise FileExistsError("Post-match journal exists, refuse cumulative repeat")
    check_cumulative(root, gameweek)
    archives = publish_cumulative(root, gameweek)
    post = write_postmatch(root, gameweek)
    docs = update_docs(root, gameweek, "cumulative")
    return {"phase":phase, "gameweek":gameweek,
            "archives":[str(p) for p in archives],
            "journal":str(post), "docs":[str(p) for p in docs]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek", type=int, required=True)
    parser.add_argument("--phase", choices=("freeze","results","verify","score","cumulative"), required=True)
    parser.add_argument("--authorise-write-once", action="store_true")
    args = parser.parse_args()
    print(release(ROOT, args.gameweek, args.phase, args.authorise_write_once))


if __name__ == "__main__":
    main()
