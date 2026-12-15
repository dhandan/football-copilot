"""Single safe entrypoint for gameweek release checks and retrospective scoring.

Existing official source acquisition remains deliberately separate until it can
satisfy the same write-once and independent verification controls.

Examples:
 python -m scripts.gameweek_lifecycle --gameweek 16 --phase preflight
 python -m scripts.gameweek_lifecycle --gameweek 16 --phase results-ready
 python -m scripts.gameweek_lifecycle --gameweek 16 --phase score
 python -m scripts.gameweek_lifecycle --gameweek 16 --phase score --publish

By default every phase is read-only. Never use --publish without separately
verified final results and their evidence manifest.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from scripts.gameweek_release_gate import validate
from scripts.score_gameweek_four_way import calculate, publish

ROOT = Path(__file__).resolve().parent.parent


def execute(root: Path, gameweek: int, phase: str, do_publish: bool = False):
    if phase == "preflight":
        if do_publish:
            raise ValueError("Preflight never publishes")
        return validate(root, gameweek, "freeze")
    if phase == "results-ready":
        if do_publish:
            raise ValueError("Readiness inspection never publishes")
        return validate(root, gameweek, "evaluate")
    if phase == "score":
        scores, summary, manifest = calculate(root, gameweek)
        response = {
            "gameweek": gameweek,
            "phase": phase,
            "fixtures": 10,
            "scoring_rows": len(scores),
            "approaches": len(summary),
            "manifest": str(manifest),
            "status": "READ_ONLY_AUDIT_PASSED",
        }
        if do_publish:
            files = publish(root, gameweek, scores, summary)
            response["published_files"] = [str(p) for p in files]
            response["status"] = "PUBLISHED_WRITE_ONCE"
        return response
    raise ValueError("Unknown phase")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek", type=int, required=True)
    parser.add_argument("--phase", choices=("preflight", "results-ready", "score"), required=True)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--publish", action="store_true",
                        help="Write official scores once, only after independent verification")
    args = parser.parse_args()
    print(execute(args.root, args.gameweek, args.phase, args.publish))


if __name__ == "__main__":
    main()
