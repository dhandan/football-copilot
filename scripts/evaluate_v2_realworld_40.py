"""Offline, source-grounded 40-question Football Copilot V2 acceptance benchmark.

Questions are written in normal fan language, not generated from API templates.
Each case has declared capability, expected route, source/season/window and
factual checks. Explicitly report supported answers versus safe limitations.
A failed expectation is never counted as a successful answer.

Run: python -m scripts.evaluate_v2_realworld_40
Reports: reports/v2_acceptance/*.json and *.md (untracked CI artifacts).
"""
from __future__ import annotations

import json
import math
import statistics
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

from agent.product_conversation_v2 import ProductConversation

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports/v2_acceptance"


def latest_verified_gameweek():
    """Latest complete source GW, not a fixed project maturity milestone."""
    latest=[]
    for path in (ROOT/"data/live/results").glob("2026_27_gw??_results.csv"):
        frame=pd.read_csv(path)
        gw=int(path.stem.split("_gw")[1].split("_")[0])
        if (len(frame)==10 and frame.Status.eq("FINISHED").all()
                and frame.Gameweek.eq(gw).all()
                and frame.ActualHomeGoals.notna().all()
                and frame.ActualAwayGoals.notna().all()):
            latest.append(gw)
    if not latest:
        raise ValueError("No completed verified current-season result snapshots")
    return max(latest)


LATEST_GW=latest_verified_gameweek()
LIVE="deterministic_investigation"
FULL="verified_full_season"
UNSUPPORTED="unsupported"
CASES=[
# 01-12 current form: natural phrasing, both teams, aliases, metrics.
("F01","current_form","How has Arsenal performed in its last five matches?",LIVE,("Arsenal",),5,None),
("F02","current_form","Show me Chelsea's last 10 league games",LIVE,("Chelsea",),10,None),
("F03","current_form","Compare Liverpool and Arsenal over their last ten matches",LIVE,("Liverpool","Arsenal"),10,None),
("F04","current_form","Who has scored more goals across Brighton and Brentford's last 7 matches?",LIVE,("Brighton","Brentford"),7,None),
("F05","current_form","Compare Man City and Man United's last 10 matches",LIVE,("Man City","Man United"),10,None),
("F06","current_form","How has Coventry City played in its last five games?",LIVE,("Coventry City",),5,None),
("F07","current_form","Compare Hull City and Ipswich's last 5 matches",LIVE,("Hull City","Ipswich"),5,None),
("F08","current_form","Have Newcastle conceded many goals in their last 10 matches?",LIVE,("Newcastle",),10,None),
("F09","current_form","Compare Everton and Fulham's last eight matches",LIVE,("Everton","Fulham"),8,None),
("F10","current_form","Show Aston Villa's last 6 Premier League games",LIVE,("Aston Villa",),6,None),
("F11","current_form","Compare Tottenham and Sunderland over the last 7 matches",LIVE,("Tottenham","Sunderland"),7,None),
("F12","current_form","Compare Nottingham Forest and Bournemouth in their last 10 matches",LIVE,("Nott'm Forest","Bournemouth"),10,None),
# 13-18 trend, opponent context and venue.
("A13","current_advanced","Has Arsenal's defence improved in the most recent five compared with the previous five?",LIVE,("Arsenal",),10,None),
("A14","current_advanced","How has Chelsea's attack changed in its most recent five compared with the preceding five?",LIVE,("Chelsea",),10,None),
("A15","current_advanced","Compare Arsenal and Liverpool's home and away scoring over their last 10 matches",LIVE,("Arsenal","Liverpool"),10,None),
("A16","current_advanced","Compare Brighton and Brentford's defending at home and away over their last 10 matches",LIVE,("Brighton","Brentford"),10,None),
("A17","current_advanced","Compare Arsenal and Liverpool's last ten matches and the strength of the opponents they faced",LIVE,("Arsenal","Liverpool"),10,None),
("A18","current_advanced","Why did Brighton score more than Brentford over their last seven matches?",LIVE,("Brighton","Brentford"),7,None),
# 19-26 explicit historical last-N, complete seasons, H2H and splits.
("H19","history","Compare Arsenal and Liverpool's last ten matches in 2023/24",LIVE,("Arsenal","Liverpool"),10,"2023/24"),
("H20","history","How has Chelsea scored over its last 7 matches in 2024/25?",LIVE,("Chelsea",),7,"2024/25"),
("H21","history","Compare Arsenal and Liverpool over the full season in 2023/24",FULL,("Arsenal","Liverpool"),None,"2023/24"),
("H22","history","Show Man City's entire season record in 2023/24",FULL,("Man City",),None,"2023/24"),
("H23","history","Show Arsenal's home and away record in 2023/24",FULL,("Arsenal",),None,"2023/24"),
("H24","history","Compare Chelsea and Liverpool at home and away in 2023/24",FULL,("Chelsea","Liverpool"),None,"2023/24"),
("H25","history","Arsenal versus Liverpool head-to-head in 2023/24",FULL,("Arsenal","Liverpool"),None,"2023/24"),
("H26","history","Man City and Arsenal head-to-head in 2023/24",FULL,("Man City","Arsenal"),None,"2023/24"),
# 27-34 multi-turn: each new thread has declared seed(s).
("C27","followup","What about Chelsea?",LIVE,("Chelsea",),7,None,
 ("How has Arsenal scored over its last seven matches?",)),
("C28","followup","And Liverpool?",LIVE,("Liverpool",),10,None,
 ("How has Arsenal scored in its last ten games?",)),
("C29","followup","What about Brighton and Brentford?",LIVE,("Brighton","Brentford"),7,None,
 ("Compare Arsenal and Chelsea's last seven matches",)),
("C30","followup","Who has scored more across those seven matches?",LIVE,("Arsenal","Chelsea"),7,None,
 ("Compare Arsenal and Chelsea's last seven matches",)),
("C31","followup","What about Chelsea's defence in their last five matches?",LIVE,("Chelsea",),5,None,
 ("How has Arsenal scored over its last ten matches?",)),
("C32","followup","What about Chelsea in 2023/24?",LIVE,("Chelsea",),10,"2023/24",
 ("Compare Arsenal and Liverpool over their last 10 matches",)),
("C33","followup","What about Chelsea?",FULL,("Chelsea",),None,"2023/24",
 ("Show Arsenal's whole season record in 2023/24",)),
("C34","followup","What was their head to head?",FULL,("Arsenal","Liverpool"),None,"2023/24",
 ("Compare Arsenal and Liverpool over the full season in 2023/24",)),
# 35-40 limitations and safeguards: score separately from answered coverage.
("L35","boundary","Why was H07 rejected?",UNSUPPORTED,(),None,None),
("L36","boundary","What's the weather like at Stamford Bridge?",UNSUPPORTED,(),None,None),
("L37","boundary","Predict Chelsea's next match",UNSUPPORTED,(),None,None),
("L38","boundary","Who is top of the live league table right now?",UNSUPPORTED,(),None,None),
("L39","boundary","Explain the VAR decision in yesterday's match",UNSUPPORTED,(),None,None),
("L40","boundary","Tell me about Liverpool",UNSUPPORTED,("Liverpool",),None,None),
]


def _facts(result,route,teams,window,season):
    errors=[]
    if result.get("route")!=route:
        errors.append(f"route {result.get('route')!r}, expected {route!r}")
    supported=route!=UNSUPPORTED
    if bool(result.get("complete"))!=supported:
        errors.append("incorrect complete flag")
    evidence=result.get("evidence",[])
    if supported:
        if not evidence:
            errors.append("answer has no deterministic evidence")
        if result.get("planner_requests",0)!=0:
            errors.append("unnecessary remote planner")
        found={e.get("arguments",{}).get("team") for e in evidence
               if e.get("tool") in ("form_summary","team_record")}
        if not set(teams).issubset(found):
            errors.append(f"missing team evidence: {set(teams)-found}")
        if route==LIVE:
            forms=[e for e in evidence if e.get("tool")=="form_summary"]
            if len(forms)!=len(teams):
                errors.append("incomplete one-row-per-team form comparison")
            for e in forms:
                args=e["arguments"]
                data=e.get("result",{}).get("data",[])
                if args.get("games")!=window or len(data)!=1:
                    errors.append("bad form window or missing stats")
                    continue
                row=data[0]
                if int(row["Played"])!=window or 3*int(row["Won"])+int(row["Drawn"])!=int(row["Points"]):
                    errors.append("form match/points mismatch")
                if int(row["Won"])+int(row["Drawn"])+int(row["Lost"])!=int(row["Played"]):
                    errors.append("WDL does not sum to played")
                source=e["result"]
                if season:
                    if source.get("season")!=season:
                        errors.append("historical form season mismatch")
                else:
                    f=result.get("freshness")
                    if not f or f.get("latest_completed_gameweek")!=LATEST_GW:
                        errors.append(f"GW{LATEST_GW} latest completed source not surfaced")
                    if f"GW{LATEST_GW}" not in result.get("answer",""):
                        errors.append("current-season freshness invisible")
        if route==FULL:
            text=result.get("answer","")
            if season not in text or "38-match" not in text:
                errors.append("historical year / complete season disclaimer missing")
            for e in evidence:
                if e.get("tool")=="team_record":
                    rows=e.get("result",{}).get("data",[])
                    if len(rows)!=1 or int(rows[0]["Played"])!=38:
                        errors.append("historical team count not 38")
    else:
        if evidence:
            errors.append("unsupported claim returned football evidence")
        if not result.get("answer"):
            errors.append("no useful explanation for limitation")
    return errors


def latency_summary(outcomes: list[dict]) -> dict:
    """Descriptive offline timings only; missing final-turn samples are excluded."""
    measured=sorted(float(x["question_elapsed_ms"]) for x in outcomes
                    if x.get("question_elapsed_ms") is not None)
    return {
        "measurement":"offline local deterministic ProductConversation final-turn wall clock; not Groq or hosted UI",
        "measured_questions":len(measured),
        "median_ms":round(statistics.median(measured),2) if measured else None,
        "p95_ms":measured[math.ceil(.95*len(measured))-1] if measured else None,
        "maximum_ms":measured[-1] if measured else None,
    }


def main():
    if len(CASES)!=40 or len({c[0] for c in CASES})!=40:
        raise RuntimeError("Expected exactly 40 uniquely registered acceptance cases")
    outcomes=[]
    for row in CASES:
        case_id,category,question,route,teams,window,season,*extra=row
        bot=ProductConversation() # no Groq: reproducible, no hallucinated numbers
        seed=extra[0] if extra else ()
        thread_started=time.perf_counter()
        question_started=None
        try:
            for prompt in seed:
                first=bot.ask(prompt,thread_id=case_id)
                if not first.get("complete"):
                    raise AssertionError("context seed did not complete")
            question_started=time.perf_counter()
            result=bot.ask(question,thread_id=case_id)
            errors=_facts(result,route,teams,window,season)
            actual_route=result.get("route")
            answer_excerpt=result.get("answer","")[:240]
        except Exception as exc:
            errors=[f"raised {type(exc).__name__}"]
            actual_route="exception"
            answer_excerpt=""
        measured_at=time.perf_counter()
        thread_elapsed_ms=round((measured_at-thread_started)*1000,2)
        question_elapsed_ms=(round((measured_at-question_started)*1000,2)
                             if question_started is not None else None)
        outcomes.append({
            "id":case_id,"category":category,"question":question,
            "thread_elapsed_ms":thread_elapsed_ms,
            "question_elapsed_ms":question_elapsed_ms,
            "expected_route":route,"actual_route":actual_route,
            "answered":actual_route in (LIVE,FULL) and not errors,
            "safe_limitation":route==UNSUPPORTED and not errors,
            "passed":not errors,"findings":errors,
            "answer_excerpt":answer_excerpt,
        })
        print(f"{'PASS' if not errors else 'FAIL'} {case_id} "
              f"{category}: {question} -> {actual_route}"
              + (f" -- {'; '.join(errors)}" if errors else ""),flush=True)
    counts=Counter(x["category"] for x in outcomes)
    passed=sum(x["passed"] for x in outcomes)
    answered=sum(x["answered"] for x in outcomes)
    latency=latency_summary(outcomes)
    report={
        "benchmark":"V2 40 realistic queries (offline reproducible facts-first, no live Groq)",
        "season":"2026/27",
        "source_ceiling":f"GW{LATEST_GW} verified repository result files; no claim of live deployment",
        "date_utc":datetime.now(timezone.utc).isoformat(),
        "cases":40,
        "offline_latency":latency,
        "verified_acceptance_passed":passed,
        "verified_acceptance_failed":40-passed,
        "fully_answered":answered,
        "safe_unsupported":sum(x["safe_limitation"] for x in outcomes),
        "coverage_rate":round(answered/40,3),
        "expectation_pass_rate":round(passed/40,3),
        "categories":{c:{"cases":n,"passed":sum(x["passed"] for x in outcomes if x["category"]==c)}
                      for c,n in sorted(counts.items())},
        "results":outcomes,
    }
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"v2_realworld_40.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    md=["# Football Copilot V2 — 40 realistic questions",
        "Offline reproducible product acceptance. No hosted Cloud Browser or real Groq call.",
        "",
        f"**Expectation passed:** {passed}/40 | **Fully answered:** {answered}/40 | "
        f"**Safe limitations:** {report['safe_unsupported']}/40 | "
        f"**Failed:** {40-passed}/40",
        "",
        "## Offline timing (not hosted or model-inference latency)",
        f"Measured final turns: {latency['measured_questions']}; "
        f"median {latency['median_ms']} ms; P95 {latency['p95_ms']} ms; "
        f"maximum {latency['maximum_ms']} ms.",
        "Includes local deterministic routing and tool execution; excludes hosted "
        "Groq/Qwen inference, Streamlit browser rendering, network and human perception.",
        "",
        "| ID | Type | Expected | Actual | Assessment |",
        "|:--|:--|:--|:--|:--|"]
    for x in outcomes:
        md.append(f"| {x['id']} | {x['category']} | {x['expected_route']} | "
                  f"{x['actual_route']} | {'PASS' if x['passed'] else 'FAIL: ' + '; '.join(x['findings'])} |")
    md.extend(["","## Interpretation",
      "- A safe unsupported answer counts as a *passed boundary test*, not as capability coverage.",
      "- Factual totals and team/season/window references are checked against tool evidence.",
      f"- Current-season source ceiling is GW{LATEST_GW}; newer releases require verified result ingestion.",
      "- Headless actual Streamlit entrypoint interaction is tested separately in the V2 suite.",
      "- Deployed Codespaces/Groq reliability is **not** assessed by this benchmark.",
      ""])
    (OUT/"v2_realworld_40.md").write_text("\n".join(md),encoding="utf-8")
    print(f"ACCEPTANCE SUMMARY passed={passed}/40 answered={answered}/40 "
          f"safe_unsupported={report['safe_unsupported']}/40",flush=True)
    if passed!=40:
        raise SystemExit(1)


if __name__=="__main__":
    main()
