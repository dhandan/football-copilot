"""V2 evidence-led release assessment.

The passed deterministic/offline tests are not a proxy for hosted inference,
real-user clarity scores or independent factual adjudication.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "v2_acceptance"


def assess(offline: dict) -> dict:
    cases = int(offline.get("cases", 0))
    passed = int(offline.get("verified_acceptance_passed", -1))
    answered = int(offline.get("fully_answered", -1))
    unsupported = int(offline.get("safe_unsupported", -1))
    offline_pass = (
        cases == 40 and passed == 40 and answered == 34
        and unsupported == 6 and answered + unsupported == cases
    )
    return {
        "assessment_version": "v2-readiness-v1",
        "facts_first_regression_gate": "PASS" if offline_pass else "FAIL",
        "offline_expected_behaviour": f"{passed}/{cases}",
        "offline_grounded_answers": f"{answered}/{cases}",
        "correctly_unsupported": f"{unsupported}/{cases}",
        "headless_streamlit_acceptance": "run separately under GitHub CI",
        "hosted_codespaces_real_browser_proof": "NOT_OBSERVED",
        "remote_groq_live_quality_and_latency": "NOT_OBSERVED",
        "blind_human_originated_query_quality": "NOT_OBSERVED",
        "independently_scored_human_clarity_factuality": "NOT_OBSERVED",
        "general_promotion_decision": "NO_GO",
        "reason": (
            "Existing facts-first route may remain as configured with rollback; "
            "do not expand default to unverified LLM or claim general production "
            "readiness from selected offline tests alone."
        ),
        "requires": [
            "Authenticated private Codespaces/browser multi-turn test",
            "Real local Qwen or authorised free Groq model synthesis and fallback audit",
            "Previously unseen human-originated questions, independent source/factual review",
            "Actual hosted final-turn P50/P95 and failure rates",
            "Recorded UX clarity and completeness assessments, plus review of material defects",
        ],
        "no_prediction_or_historical_changes": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline-report", type=Path,
                        default=OUT / "v2_realworld_40.json")
    parser.add_argument("--output", type=Path,
                        default=OUT / "v2_readiness_assessment.json")
    args = parser.parse_args()
    source = json.loads(args.offline_report.read_text(encoding="utf-8"))
    result = assess(source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    if result["facts_first_regression_gate"] != "PASS":
        raise SystemExit("OFFLINE FACTUAL REGRESSION FAILED")
    # A policy NO_GO for unobserved hosted performance is an honest, expected
    # review result, not a code-test failure and never triggers a promotion.
    print("RELEASE DECISION: NO_GO general hosted LLM promotion; retain current rollback.")


if __name__ == "__main__":
    main()
