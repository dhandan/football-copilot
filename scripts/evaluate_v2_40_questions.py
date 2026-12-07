"""Forty realistic, source-grounded V2 football conversation acceptance probes.

This is a bounded *offline deterministic* route assessment, not a Groq/hosted
language-model quality claim. Explicitly record both unsupported boundaries
and incorrect routing. Never fabricate football truths to make a test pass.

Run: python -m scripts.evaluate_v2_40_questions
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone

from agent.product_conversation_v2 import ProductConversation

V = "deterministic_investigation"
H = "verified_full_season"
U = "unsupported"
E = "verified_historical_unavailable"

# Question, expected route(s), label, optional exact teams & window / season.
# First 32 are independent threads; 33-40 are one real continuing chat.
CASES = [
    ("Compare Arsenal and Liverpool over their last 10 Premier League matches", V, "current comparison"),
    ("Compare Chelsea and Liverpool over their last 10 matches", V, "current comparison"),
    ("How has Arsenal scored over its last seven matches?", V, "current attack"),
    ("How has Man City defended over its last 10 games?", V, "current defence"),
    ("Compare Brighton and Brentford's last seven Premier League matches", V, "current comparison"),
    ("How do Arsenal and Liverpool compare at home and away over their last 10 matches?", V, "current venue"),
    ("Has Arsenal's defence improved in its most recent five matches compared with the previous five?", V, "current trend"),
    ("Could Arsenal and Liverpool's opponents explain differences in their last ten games?", V, "opponent context"),
    ("Why did Brighton score more than Brentford over their last seven matches?", V, "cautious why"),
    ("Compare Chelsea and Man United over their last five matches", V, "current comparison"),
    ("Compare Sunderland and Newcastle over their last seven matches", V, "current comparison"),
    ("How has Hull City performed in its last five league games?", V, "promoted team"),
    ("How has Coventry City scored over its last five games?", V, "promoted team"),
    ("How has Ipswich scored over its last five matches?", V, "promoted team"),
    ("Compare Liverpool and Arsenal's goals conceded over the last 10 games", V, "current defence"),
    ("Which of Chelsea and Liverpool scored more over their last ten matches?", V, "current attack"),
    ("Compare Arsenal and Liverpool's goals scored over their last 10 matches in 2023/24", V, "historical window"),
    ("How did Chelsea defend over its last seven matches in 2024/25?", V, "historical window"),
    ("Compare Tottenham and Arsenal over their last five games in 2022/23", V, "historical window"),
    ("Compare Arsenal and Liverpool over the full 2023/24 season", H, "historical full season"),
    ("Show Chelsea's whole season record in 2022/23", H, "historical full season"),
    ("Compare Brighton and Brentford's complete 2023/24 season", H, "historical full season"),
    ("Show Arsenal's home and away record in 2023/24", H, "historical venue"),
    ("Compare Chelsea and Liverpool's home and away record in 2023/24", H, "historical venue"),
    ("What was the Arsenal versus Liverpool head-to-head in 2023/24?", H, "historical head-to-head"),
    ("Tottenham vs Arsenal head to head in 2023/24", H, "historical head-to-head"),
    ("Compare Arsenal and Liverpool head-to-head and home away in 2023/24", H, "combined history"),
    ("Compare Arsenal and Hull City for the whole season in 2023/24", E, "unsupported historical absence"),
    ("Show Arsenal's whole season record in 2026/27", U, "unsupported unfinished season"),
    ("Predict Arsenal vs Liverpool's next match", U, "prediction legacy boundary"),
    ("Why was H07 rejected?", U, "experiment legacy boundary"),
    ("Tell me about Liverpool", U, "underspecified current request"),
    ("How has Arsenal scored over its last seven matches?", V, "chain: starting team"),
    ("What about Chelsea?", V, "chain: new team"),
    ("And Liverpool?", V, "chain: abbreviated new team"),
    ("What about Tottenham's defending over their last five matches?", V, "chain: window/focus override"),
    ("Compare Arsenal and Liverpool across the whole 2023/24 season", H, "chain: historical switch"),
    ("How about their home and away performance?", H, "chain: season venue followup"),
    ("What was their head-to-head?", H, "chain: season H2H followup"),
    ("What about Chelsea?", H, "chain: historical team switch"),
]
assert len(CASES) == 40


def assessment():
    chat=ProductConversation()
    rows=[]
    for number,(question,expected,category) in enumerate(CASES,1):
        thread="multiturn-real-user" if number>=33 else f"individual-{number:02d}"
        row={"id":number,"category":category,"question":question,
             "expected_route":expected,"thread":thread}
        try:
            r=chat.ask(question,thread_id=thread)
            row["actual_route"]=r.get("route")
            row["complete"]=bool(r.get("complete"))
            row["sources"]=sorted(set(str(e["result"].get("source",""))
                for e in r.get("evidence",[]) if isinstance(e.get("result"),dict)))
            row["tools"]=[e.get("tool") for e in r.get("evidence",[])
                          if e.get("result") is not None]
            row["evidence_count"]=len(r.get("evidence",[]))
            row["answer_preview"]=r.get("answer","")[:250].replace("\n"," ")
            row["trace"]=r.get("trace",[])
            errors=[]
            if row["actual_route"]!=expected:
                errors.append("incorrect_route")
            if expected in (V,H):
                if not row["complete"]:
                    errors.append("missing_answer")
                if not row["tools"] or not row["sources"]:
                    errors.append("unverified_numbers")
                if "Source:" not in r.get("answer","") and "source:" not in r.get("answer",""):
                    errors.append("missing_provenance_label")
                if expected==V and "2023/24" not in question and "2024/25" not in question and "2022/23" not in question and number not in (34,35,36):
                    if r.get("freshness") is None:
                        errors.append("missing_freshness")
            else:
                if row["complete"] or row["evidence_count"]:
                    errors.append("unsupported_exposed_as_verified")
            # Multi-turn: subjects, seasons and window must not drift.
            if number==34 and (not any(e.get("arguments",{}).get("team")=="Chelsea"
                    and e.get("arguments",{}).get("games")==7 for e in r.get("evidence",[]))):
                errors.append("lost_team_or_window")
            if number==35 and not any(e.get("arguments",{}).get("team")=="Liverpool"
                    and e.get("arguments",{}).get("games")==7 for e in r.get("evidence",[])):
                errors.append("lost_team_or_window")
            if number==36 and not any(e.get("arguments",{}).get("team")=="Tottenham"
                    and e.get("arguments",{}).get("games")==5 for e in r.get("evidence",[])):
                errors.append("lost_team_or_window")
            if number>=37 and number<=40 and "2023/24" not in r.get("answer",""):
                errors.append("historical_season_drift")
            row["errors"]=errors
        except Exception as exc:
            row.update(actual_route="EXCEPTION",complete=False,tools=[],
                       sources=[],evidence_count=0,
                       answer_preview="",errors=["exception_"+type(exc).__name__])
        rows.append(row)
    return rows


def main():
    rows=assessment()
    for row in rows:
        state="PASS" if not row["errors"] else "FAIL"
        print(f"{state} {row['id']:02d}/40 {row['category']}: "
              f"actual={row['actual_route']}, expected={row['expected_route']}, "
              f"errors={row['errors']} | {row['question']}",flush=True)
    passed=sum(not r["errors"] for r in rows)
    by_type=Counter(e for r in rows for e in r["errors"])
    report={"assessment":"Offline deterministic V2 forty-question real-world acceptance",
            "date_utc":datetime.now(timezone.utc).isoformat(),
            "total":len(rows),"passed":passed,"failed":len(rows)-passed,
            "failure_types":dict(by_type),"rows":rows,
            "important_limitations":[
                "Expected unsupported routes are safe boundary checks, not full answers.",
                "No live Groq, browser-hosted Codespace or language model planner evaluated.",
                "Factual values are guaranteed by source-backed tool evidence and existing independent regression, not by string presence alone.",
                "Do not claim tested questions cover every natural-language paraphrase.",
            ]}
    print("ACCEPTANCE_SUMMARY "+json.dumps({"total":len(rows),"passed":passed,
                                           "failed":len(rows)-passed,
                                           "failure_types":dict(by_type)},sort_keys=True))
    with open("v2_acceptance_40_results.json","w",encoding="utf-8") as f:
        json.dump(report,f,indent=2,ensure_ascii=False)
    return 0 if passed==40 else 1


if __name__=="__main__":
    sys.exit(main())
