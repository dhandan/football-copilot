"""True local Qwen planning smoke — never claim mocked tests are live AI.

Requires a separately installed/running Ollama server and pulled model.
This assesses a few specific, developer-authored questions and writes an
explicit JSON report even on model planning failure. No secrets or paid APIs.
"""
from __future__ import annotations

import json
from pathlib import Path

from agent.general_match_analyst import GeneralMatchAnalyst
from analytics.football_analytics import get_teams

OUT=Path("reports/v2_acceptance/general_ai_live_qwen_shadow.json")
QUESTIONS=[
    ("Who kept the most clean sheets in the Premier League in 2023/24?",
     "aggregate","clean_sheets","2023/24"),
    ("Which club had the longest unbeaten run during 2023/24?",
     "streak","unbeaten","2023/24"),
    ("Which club improved most in points between 2023/24 and 2024/25?",
     "delta","points","2023/24"),
    ("Show Arsenal's biggest away defeats in 2023/24.",
     "matches",None,"2023/24"),
    ("give me a stack ranked table my club with most wins over the period of the database",
     "aggregate","wins",None),
]


def main():
    agent=GeneralMatchAnalyst(provider="ollama")
    outcomes=[]
    for index,(question,mode,metric,season) in enumerate(QUESTIONS):
        try:
            result=agent.ask(question,thread_id=f"shadow-{index}")
            evidence=result.get("evidence",[])
            args=evidence[0]["arguments"] if evidence else {}
            correct=bool(
                result.get("complete") and evidence and
                args.get("mode")==mode and (season in args.get("seasons",[]) if season is not None else not args.get("seasons",[])) and
                (metric is None or
                 (args.get("streak") if mode=="streak" else args.get("metric"))==metric)
            )
            if mode=="matches":
                correct=correct and args.get("venue")=="Away" and args.get("result")=="L"
            if index==len(QUESTIONS)-1:
                correct=correct and "Team" in args.get("group_by",[]) and args.get("direction")=="desc" and not args.get("teams",[]) and args.get("limit")==len(get_teams()) and len(evidence[0]["result"]["data"])==len(get_teams())
            outcomes.append({"case":index+1,"correct_plan":correct,
                             "route":result.get("route"),
                             "safe_trace":result.get("trace",[]),
                             "plan":args,"result_rows":len(evidence[0]["result"]["data"]) if evidence else 0,
                             "source":evidence[0]["result"]["source"] if evidence else None})
        except Exception as exc:
            outcomes.append({"case":index+1,"correct_plan":False,
                             "safe_failure_type":type(exc).__name__})
    passed=sum(r["correct_plan"] for r in outcomes)
    final={
        "model_provenance":"real Ollama local Qwen model, not a mocked JSON planner",
        "test_origin":"developer-authored first live smoke; NOT blind fan questions",
        "questions":len(QUESTIONS),"correct_plan_and_execution":passed,
        "minimum_release_threshold":len(QUESTIONS),
        "ready_for_general_default":passed==len(QUESTIONS),
        "model_inference_was_real":True,
        "actual_human_usability_proven":False,
        "data_source":"read-only football DuckDB, seasons explicitly selected",
        "cases":outcomes,
    }
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(final,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(final,indent=2))
    if passed!=len(QUESTIONS):
        raise SystemExit(f"SHADOW NO-GO: {passed}/{len(QUESTIONS)} correct analysis plans")


if __name__=="__main__":
    main()
