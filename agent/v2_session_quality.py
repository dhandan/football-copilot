"""Private V2 session quality instrumentation. In-memory only, no question text.

This is observational telemetry for user-reviewed sessions, not a model grader.
Do not silently persist prompts, credentials, raw answers or exact evidence rows.
"""
from __future__ import annotations

import json
import math
import statistics

ALLOWED_FEEDBACK = frozenset(("useful", "needs_work"))


def measure_turn(result: dict, elapsed_ms: float, remote_requests: int) -> dict:
    if not isinstance(result, dict):
        raise ValueError("Missing assistant result")
    if (not math.isfinite(elapsed_ms) or elapsed_ms < 0
            or not isinstance(remote_requests, int) or remote_requests < 0):
        raise ValueError("Invalid non-sensitive runtime measurement")
    route = str(result.get("route", "unknown"))
    trace = result.get("trace") or []
    if not isinstance(trace, list):
        raise ValueError("Trace must be a list")
    synthesis = (
        "accepted" if "synthesis_accepted" in trace else
        "rejected" if any("synthesis_rejected" in str(item) for item in trace) else
        "failed" if any("synthesis_failed" in str(item) for item in trace) else
        "not_observed"
    )
    evidence = result.get("evidence") or []
    if not isinstance(evidence, list):
        raise ValueError("Evidence must be a list")
    return {
        "route": route,
        "completed": bool(result.get("complete", False)),
        "elapsed_ms": round(elapsed_ms, 2),
        "remote_requests": remote_requests,
        "evidence_items": sum(1 for e in evidence if isinstance(e, dict) and "result" in e),
        "synthesis": synthesis,
        "rating": None,
        "error": False,
    }


def failed_turn(elapsed_ms: float, remote_requests: int) -> dict:
    value = measure_turn({"route": "safe_error", "complete": False}, elapsed_ms, remote_requests)
    value["error"] = True
    return value


def rate_turn(turn: dict, rating: str):
    if rating not in ALLOWED_FEEDBACK:
        raise ValueError("Unknown rating")
    if not isinstance(turn, dict):
        raise ValueError("Missing turn")
    turn["rating"] = rating


def report(turns: list[dict]) -> dict:
    """Aggregate only safe metadata. NEVER include prompts, answers, names or keys."""
    clean = [t for t in turns if isinstance(t, dict)]
    durations = sorted(float(t["elapsed_ms"]) for t in clean)
    length = len(clean)
    completed = sum(bool(t.get("completed")) for t in clean)
    attempts = [t for t in clean if t.get("synthesis") != "not_observed"]
    accepted = sum(t.get("synthesis") == "accepted" for t in attempts)
    rated = [t for t in clean if t.get("rating") in ALLOWED_FEEDBACK]
    p95 = durations[math.ceil(.95 * length) - 1] if length else None
    return {
        "schema": "v2-private-session-quality-v1",
        "scope": "this Streamlit session only; self-rated and not externally audited",
        "turns": length,
        "completed": completed,
        "completion_rate": round(completed / length, 4) if length else None,
        "safe_errors": sum(bool(t.get("error")) for t in clean),
        "remote_requests": sum(int(t.get("remote_requests", 0)) for t in clean),
        "p50_ms": round(statistics.median(durations), 2) if length else None,
        "p95_ms": round(p95, 2) if length else None,
        "synthesis_attempts_observed": len(attempts),
        "synthesis_accepted_observed": accepted,
        "synthesis_acceptance_rate": round(accepted / len(attempts), 4) if attempts else None,
        "rated_turns": len(rated),
        "useful_ratings": sum(t.get("rating") == "useful" for t in rated),
        "needs_work_ratings": sum(t.get("rating") == "needs_work" for t in rated),
        "routes": {key: sum(t.get("route") == key for t in clean)
                   for key in sorted({str(t.get("route", "unknown")) for t in clean})},
        "turn_metadata": [
            {key: t.get(key) for key in
             ("route", "completed", "elapsed_ms", "remote_requests",
              "evidence_items", "synthesis", "rating", "error")}
            for t in clean
        ],
    }


def json_report(turns: list[dict]) -> str:
    return json.dumps(report(turns), indent=2, sort_keys=True) + "\n"
