"""AI-led general Premier League match analyst — constrained plans, exact DuckDB.

The model interprets arbitrary user wording into a small typed analytical
program. It NEVER supplies executable SQL, file paths, table names, Python,
formulas or factual answers. Python validates every field and runs only read-
only parameterised queries against the already-loaded team_match_stats table.
Results and explanations are rendered strictly from tool output.

The current 2026/27 FPL snapshot isn't silently mixed into the historical
DuckDB: the source years displayed here are exactly those loaded in DuckDB.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from analytics.football_analytics import get_connection, get_seasons, get_teams

METRICS = {
    "matches": "COUNT(*)",
    "wins": "SUM(Win)",
    "draws": "SUM(Draw)",
    "losses": "SUM(Loss)",
    "points": "SUM(Points)",
    "goals_for": "SUM(GoalsFor)",
    "goals_against": "SUM(GoalsAgainst)",
    "goal_difference": "SUM(GoalDifference)",
    "ppg": "ROUND(AVG(Points),3)",
    "goals_per_match": "ROUND(AVG(GoalsFor),3)",
    "goals_against_per_match": "ROUND(AVG(GoalsAgainst),3)",
    "win_percentage": "ROUND(100*AVG(Win),2)",
    "clean_sheets": "SUM(CASE WHEN GoalsAgainst=0 THEN 1 ELSE 0 END)",
    "failed_to_score": "SUM(CASE WHEN GoalsFor=0 THEN 1 ELSE 0 END)",
}
GROUP_FIELDS = frozenset(("Team", "Season", "Opponent", "Venue"))
SORT_FIELDS = frozenset(("Date", "GoalsFor", "GoalsAgainst", "Points", "GoalDifference"))
STREAK_TYPES = frozenset(("unbeaten", "winning", "winless", "losing", "scoring", "clean_sheet"))

class PlanContractError(ValueError):
    """Model did not produce an accepted typed plan; never expose raw output."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")

class Query(_Strict):
    mode: Literal["aggregate", "matches", "streak", "delta"]
    seasons: list[str] = Field(default_factory=list, max_length=6)
    teams: list[str] = Field(default_factory=list, max_length=3)
    opponents: list[str] = Field(default_factory=list, max_length=3)
    venue: Literal["Home", "Away"] | None = None
    result: Literal["W", "D", "L"] | None = None
    group_by: list[Literal["Team", "Season", "Opponent", "Venue"]] = Field(default_factory=list, max_length=3)
    metric: Literal[
        "matches","wins","draws","losses","points","goals_for","goals_against",
        "goal_difference","ppg","goals_per_match","goals_against_per_match",
        "win_percentage","clean_sheets","failed_to_score"
    ] = "points"
    direction: Literal["asc", "desc"] = "desc"
    sort_by: Literal["Date", "GoalsFor", "GoalsAgainst", "Points", "GoalDifference"] = "Date"
    streak: Literal["unbeaten","winning","winless","losing","scoring","clean_sheet"] = "unbeaten"
    limit: int = Field(default=10, ge=1, le=25)
    from_date: str | None = None
    to_date: str | None = None

    @model_validator(mode="after")
    def check_shape(self):
        if len(set(self.group_by)) != len(self.group_by):
            raise ValueError("Duplicate group-by dimension")
        if self.mode == "matches" and len(self.teams) != 1:
            raise ValueError("Match-list mode requires exactly one named team")
        if self.mode == "streak" and len(self.seasons) != 1:
            raise ValueError("Streak mode requires exactly one historical season")
        if self.mode == "delta" and len(self.seasons) != 2:
            raise ValueError("Year-on-year delta requires exactly two seasons")
        if self.from_date and (len(self.from_date)!=10 or not __import__("re").fullmatch(r"\d{4}-\d{2}-\d{2}",self.from_date)):
            raise ValueError("Date must be YYYY-MM-DD")
        if self.to_date and (len(self.to_date)!=10 or not __import__("re").fullmatch(r"\d{4}-\d{2}-\d{2}",self.to_date)):
            raise ValueError("Date must be YYYY-MM-DD")
        return self

class Plan(_Strict):
    queries: list[Query] = Field(min_length=1, max_length=3)


def _normal_team(team: str, allowed: set[str]):
    aliases = {"manchester city":"Man City","manchester united":"Man United",
               "nottingham forest":"Nott'm Forest","tottenham hotspur":"Tottenham",
               "spurs":"Tottenham","newcastle united":"Newcastle",
               "brighton & hove albion":"Brighton","west ham united":"West Ham",
               "leicester city":"Leicester","wolverhampton wanderers":"Wolves"}
    value = aliases.get(team.strip().lower(), team.strip())
    matched = next((x for x in allowed if x.lower() == value.lower()), None)
    if matched is None:
        raise ValueError(f"Team not present in the loaded database: {team!r}")
    return matched


def _validated(q: Query):
    seasons = set(get_seasons())
    missing = set(q.seasons) - seasons
    if missing:
        raise ValueError(f"Season(s) not loaded in historical database: {sorted(missing)}")
    teams = set(get_teams())
    home = [_normal_team(s,teams) for s in q.teams]
    away = [_normal_team(s,teams) for s in q.opponents]
    return home, away


def _where(q: Query, home: list[str], away: list[str]):
    terms, args = [], []
    for key, values in (("Season",q.seasons),("Team",home),("Opponent",away)):
        if values:
            terms.append(f"{key} IN (" + ",".join("?" for _ in values) + ")")
            args.extend(values)
    if q.venue:
        terms.append("LOWER(Venue) IN (?,?)")
        args += [q.venue.lower(),q.venue[0].lower()]
    if q.result:
        terms.append("UPPER(Result) IN (?,?)")
        args += [q.result, {"W":"WIN","D":"DRAW","L":"LOSS"}[q.result]]
    for op, date in ((">=",q.from_date),("<=",q.to_date)):
        if date:
            terms.append(f"CAST(Date AS DATE) {op} CAST(? AS DATE)")
            args.append(date)
    return (" WHERE " + " AND ".join(terms) if terms else ""), args


def _execute_query(q: Query) -> dict:
    home,away = _validated(q)
    where, args = _where(q,home,away)
    with get_connection() as con:
        if q.mode == "aggregate":
            dims = list(q.group_by)
            expr = METRICS[q.metric]
            select = (", ".join(dims)+", " if dims else "") + f"{expr} AS MetricValue"
            sql = f"SELECT {select}, COUNT(*) AS EvidenceMatches FROM team_match_stats{where}"
            if dims:
                sql += " GROUP BY " + ", ".join(dims)
            sql += " ORDER BY MetricValue " + ("ASC" if q.direction=="asc" else "DESC")
            if dims:
                sql += ", " + ", ".join(dims)
            sql += " LIMIT ?"
            results = con.execute(sql,args+[q.limit]).fetchdf().to_dict(orient="records")
        elif q.mode == "delta":
            sql = ("SELECT Team, Season, " + METRICS[q.metric] + " AS MetricValue "
                   + "FROM team_match_stats" + where + " GROUP BY Team, Season")
            data = con.execute(sql, args).fetchdf()
            values = {(str(r.Team), str(r.Season)): float(r.MetricValue)
                      for r in data.itertuples(index=False)}
            clubs = {t for t, season in values
                     if all((t, s) in values for s in q.seasons)}
            results = [
                {"Team": team, "FromSeason": q.seasons[0],
                 "ToSeason": q.seasons[1],
                 "Before": values[(team, q.seasons[0])],
                 "After": values[(team, q.seasons[1])],
                 "Change": round(values[(team, q.seasons[1])] -
                                 values[(team, q.seasons[0])], 3)}
                for team in clubs
            ]
            results.sort(key=lambda r: (-r["Change"] if q.direction == "desc"
                                        else r["Change"], r["Team"]))
            results = results[:q.limit]
        elif q.mode == "matches":
            sort_col = q.sort_by
            sql = ("SELECT Date, Season, Team, Opponent, Venue, GoalsFor, GoalsAgainst, "
                   "Result, Points, GoalDifference FROM team_match_stats"
                   +where+f" ORDER BY {sort_col} "
                   +("ASC" if q.direction=="asc" else "DESC")
                   +", Date DESC LIMIT ?")
            results = con.execute(sql,args+[q.limit]).fetchdf().to_dict(orient="records")
        else:
            sql = ("SELECT Date, Season, Team, Opponent, Venue, GoalsFor, GoalsAgainst, "
                   "Result, Win, Draw, Loss FROM team_match_stats" + where +
                   " ORDER BY Team, Date ASC")
            rows = con.execute(sql, args).fetchdf().to_dict(orient="records")
            if len(rows) > 800:
                raise ValueError("Streak sample exceeds validated limit")
            from itertools import groupby
            def included(row):
                return {
                    "unbeaten": not bool(row["Loss"]),
                    "winning": bool(row["Win"]),
                    "winless": not bool(row["Win"]),
                    "losing": bool(row["Loss"]),
                    "scoring": int(row["GoalsFor"]) > 0,
                    "clean_sheet": int(row["GoalsAgainst"]) == 0,
                }[q.streak]
            results = []
            for team, subset in groupby(rows, key=lambda row: str(row["Team"])):
                sequence = list(subset)
                best, current = [], []
                for row in sequence:
                    if included(row):
                        current.append(row)
                        if len(current) > len(best):
                            best = list(current)
                    else:
                        current = []
                results.append({
                    "Team": team, "Season": q.seasons[0], "Streak": q.streak,
                    "Length": len(best),
                    "From": str(best[0]["Date"])[:10] if best else None,
                    "To": str(best[-1]["Date"])[:10] if best else None,
                    "SourceMatches": len(sequence),
                })
            results.sort(key=lambda row: (
                -row["Length"] if q.direction == "desc" else row["Length"],
                row["Team"]))
            results = results[:q.limit]
    import math
    import datetime
    def serial(v):
        if isinstance(v,(datetime.date,datetime.datetime)):
            return str(v)[:10]
        if hasattr(v,"item"):
            return serial(v.item())
        if isinstance(v,float) and not math.isfinite(v):
            raise ValueError("Nonfinite output")
        return v
    rows = [{k:serial(v) for k,v in row.items()} for row in results]
    return {"query":q.model_dump(exclude_none=True),"rows":rows,
            "source":"database/football.duckdb:team_match_stats (read-only)",
            "season_scope":q.seasons or "ALL loaded historical seasons",
            "note":"One perspective row per team/match. No live 2026/27 FPL results silently joined."}


def execute_plan(raw: dict | Plan):
    plan = raw if isinstance(raw,Plan) else Plan.model_validate(raw)
    results=[_execute_query(q) for q in plan.queries]
    return results


def render_plan(question: str, results: list[dict]) -> str:
    """No LLM authored football claims: display exactly executed data and scope."""
    output=["### Answer",
            "These are verified results from the loaded historical Premier League match database.",
            "Each metric is calculated from team-match records, not generated by the language model."]
    for idx,item in enumerate(results,1):
        q=item["query"]; rows=item["rows"]
        dims=", ".join(q.get("group_by", [])) if q["mode"]=="aggregate" else q["mode"]
        output += ["",f"**Analysis {idx}:** {q['metric'] if q['mode']=='aggregate' else dims} "
                   f"({', '.join(q['seasons']) if q['seasons'] else 'all loaded seasons'})."]
        if not rows:
            output.append("No matching records in the selected source.")
            continue
        leader=rows[0]
        if q["mode"] == "streak":
            output.append(
                f"**Finding:** {leader['Team']} recorded a {leader['Length']}-match "
                f"{leader['Streak'].replace('_',' ')} streak in {leader['Season']}; "
                f"{leader['From']} to {leader['To']}. "
                "This is a run of completed match results, not a causal explanation."
            )
        elif q["mode"] == "delta":
            output.append(
                f"**Finding:** {leader['Team']} changed from "
                f"{leader['Before']:g} to {leader['After']:g} {q['metric']} "
                f"({leader['Change']:+g}) between {leader['FromSeason']} and "
                f"{leader['ToSeason']}, among clubs appearing in both seasons."
            )
        elif q["mode"] == "aggregate":
            labels=", ".join(f"{k}: {leader[k]}" for k in q.get("group_by", []))
            output.append(
                f"**Leading returned row:** {labels or 'All selected matches'}: "
                f"{leader['MetricValue']} {q['metric'].replace('_',' ')} "
                f"from {leader['EvidenceMatches']} team-match records. "
                f"Direction: {q['direction']}."
            )
        keys=list(rows[0])
        output += ["| "+" | ".join(keys)+" |","| "+" | ".join("---" for _ in keys)+" |"]
        for row in rows:
            output.append("| "+" | ".join(str(row.get(k,"")) for k in keys)+" |")
        output += [f"Source: `{item['source']}`. "
                   f"Filters: {', '.join(q['teams']) or 'all teams'}; "
                   f"venue {q.get('venue') or 'both'}; "
                   f"opposition {', '.join(q['opponents']) or 'all'}. "]
    return "\n".join(output)


def catalog():
    return {"seasons":get_seasons(),"teams":get_teams(),
            "metrics":sorted(METRICS),"modes":["aggregate","matches","streak","delta"],
            "group_by":sorted(GROUP_FIELDS),"sort_by":sorted(SORT_FIELDS),
            "streak_types":sorted(STREAK_TYPES)}


def local_ollama_ready() -> bool:
    """Check a local Qwen model exists; never pull/download one automatically."""
    import os
    from ollama import Client
    try:
        found = Client(host="http://127.0.0.1:11434", timeout=0.8).list()
        records = found.get("models", []) if isinstance(found, dict) else found.models
        expected = os.getenv("FOOTBALL_AGENT_MODEL", "qwen3:4b")
        return any(
            (m.get("model") if isinstance(m, dict) else m.model) == expected
            for m in records
        )
    except Exception:
        return False


def plan_from_llm(question: str, previous: dict | None=None, provider: str="groq") -> Plan:
    if not question.strip() or len(question)>1200:
        raise ValueError("Question empty or too long")
    info=catalog()
    rules=(
        "You are an AI PLANNER, not a football knowledge source. Interpret the user's "
        "football question into JSON with exactly one key 'queries' (1-3 objects). "
        "Use only the loaded data catalog. Each query has mode aggregate|matches|streak|delta. "
        "Optional filters: seasons (list), teams (list), opponents (list), venue Home|Away, "
        "result W|D|L, "
        "from_date/to_date YYYY-MM-DD, group_by (Team,Season,Opponent,Venue), "
        "metric (from catalog), direction asc|desc, sort_by Date|GoalsFor|GoalsAgainst|"
        "Points|GoalDifference, streak unbeaten|winning|winless|losing|scoring|clean_sheet, "
        "limit 1..25. Output only valid JSON. Do NOT output SQL, answer text, code, paths, "
        "unsupported metrics or invented numbers. "
        "For biggest defeats choose mode matches, result L, sort_by GoalDifference asc. "
        "For most improved club between two seasons choose mode delta, chronologically ordered seasons and metric points. For other season comparisons use aggregate grouped Team and Season. "
        "For a league record use group_by Team and select one season. "
        "For a last-N listing use mode matches with exactly one team. "
        "For streak rankings include exactly one season and optionally a named team; leave teams empty to rank all teams. "
        "For time-of-goal, half-time comeback, player and "
        "event questions the loaded schema cannot answer: return JSON with "
        "queries=[]; such a plan fails safely. Use previous turn plan for "
        "unqualified 'what about...' follow-ups, retaining season/metric unless changed."
        "\nLoaded catalog: "+json.dumps(info)
        +"\nPrevious validated plan (context only): "+json.dumps(previous or {})
    )
    if provider=="groq":
        from agent.groq_v2 import _chat
        text = _chat(rules, question, {"type":"json_object"})
    elif provider=="ollama":
        from ollama import Client
        import os
        model=os.getenv("FOOTBALL_AGENT_MODEL","qwen3:4b")
        timeout=max(5,min(120,int(os.getenv("FOOTBALL_AGENT_TIMEOUT","60"))))
        reply=Client(host="http://127.0.0.1:11434",timeout=timeout).chat(model=model,
             messages=[{"role":"system","content":rules},{"role":"user","content":question}],
             format=Plan.model_json_schema(),think=False,
             options={"num_predict":850,"temperature":0})
        text=reply.message.content
    else:
        raise ValueError("Unknown provider")
    try:
        plan=Plan.model_validate_json(text)
    except (ValueError,TypeError):
        raise PlanContractError("AI plan invalid or unsupported by current data contract") from None
    return plan


def validate_question_alignment(question: str, plan: Plan,
                                previous: dict | None = None):
    """Reject invented source filters; never claim typed JSON alone proves intent.

    This guard only checks filters and mandatory ranking semantics. It does
    not generate plans from keywords or calculate results. All values still
    originate in the LLM's plan, then a separately validated SQL compiler.
    """
    import re
    text = question.lower()
    prev = previous or {}
    prev_queries = prev.get("queries", []) if isinstance(prev, dict) else []
    allowed_previous = [q for q in prev_queries if isinstance(q, dict)]
    explicit_seasons = {
        f"{year}/{int(end)%100:02d}"
        for year, end in re.findall(
            r"\b(20\d{2})\s*[/\-]\s*(20\d{2}|\d{2})\b", question
        )
    }
    required_metrics = set()
    metric_cues = (
        (r"\bclean sheets?\b", "clean_sheets"),
        (r"\b(?:points?|pts)\b", "points"),
        (r"\b(?:wins?|victor(?:y|ies))\b", "wins"),
        (r"\b(?:goals? scored|scored goals?|goals? for)\b", "goals_for"),
        (r"\b(?:goals? conceded|conceded goals?|goals? against)\b",
         "goals_against"),
    )
    for pattern, name in metric_cues:
        if re.search(pattern,text):
            required_metrics.add(name)
    computed_metrics = {q.metric for q in plan.queries
                        if q.mode in ("aggregate","delta")}
    if required_metrics and not required_metrics.issubset(computed_metrics):
        # A run-list or explicit match-list may answer a question about wins
        # without aggregating. This exception never changes the requested
        # metric inside an aggregate or season-over-season analysis.
        list_only = all(q.mode in ("matches","streak") for q in plan.queries)
        if not list_only:
            raise ValueError("AI failed to calculate an explicitly requested metric")
    for q in plan.queries:
        if q.mode in ("aggregate","delta") and re.search(
            r"\b(?:most|highest|largest|greatest)\b", text
        ) and q.direction != "desc":
            raise ValueError("AI reversed an explicit maximum ranking")
        if q.mode == "streak" and re.search(
            r"\b(?:longest|most consecutive)\b", text
        ) and q.direction != "desc":
            raise ValueError("AI reversed an explicit longest-run ranking")
        if q.mode == "delta" and re.search(
            r"\b(?:improved most|biggest improvement)\b", text
        ) and q.direction != "desc":
            raise ValueError("AI reversed a requested improvement ranking")
        data = q.model_dump(exclude_none=True)
        if explicit_seasons and set(q.seasons) != explicit_seasons:
            raise ValueError("AI omitted or invented a requested historical season")
        if not explicit_seasons and q.seasons and not any(
            set(q.seasons).issubset(set(p.get("seasons") or []))
            for p in allowed_previous
        ):
            raise ValueError("AI introduced an unrequested historical season")
        def previous_had(key,value):
            return any(p.get(key) == value for p in allowed_previous)
        if q.venue and q.venue.lower() not in text and not previous_had("venue",q.venue):
            raise ValueError("AI invented a venue restriction")
        if q.result is not None:
            if q.mode in ("streak","delta"):
                raise ValueError("AI applied an outcome filter that invalidates streak/delta")
            accepted={
                "W":r"\b(?:win|wins|won|victor(?:y|ies))\b",
                "D":r"\b(?:draw|draws|drawn|tie|ties)\b",
                "L":r"\b(?:loss|losses|lost|defeat|defeats)\b",
            }[q.result]
            if not re.search(accepted,text) and not previous_had("result",q.result):
                raise ValueError("AI invented an outcome filter")
        for key, value in (("from_date",q.from_date),("to_date",q.to_date)):
            if value and value not in question and not previous_had(key,value):
                raise ValueError("AI invented exact date boundaries")
        for candidate in q.opponents:
            if candidate.lower() not in text and not any(
                candidate in p.get("opponents",[]) for p in allowed_previous
            ):
                raise ValueError("AI introduced an unrequested opponent")
        for candidate in q.teams:
            if candidate.lower() not in text and not any(
                candidate in p.get("teams",[]) for p in allowed_previous
            ):
                raise ValueError("AI invented a team")
        if (q.mode=="aggregate" and q.group_by and
                "Opponent" in q.group_by and not
                re.search(r"\b(?:opponent|opposition|against)\b",text)):
            raise ValueError("AI grouped by opposing teams when user did not ask")
        if q.mode=="streak" and re.search(r"\bunbeaten\b",text) and q.streak!="unbeaten":
            raise ValueError("AI selected the wrong streak definition")
        if q.mode=="matches" and re.search(r"\b(?:defeat|defeats|loss|losses)\b",text):
            if q.result!="L":
                raise ValueError("AI did not restrict requested defeats to losses")
            if re.search(r"\b(?:biggest|heaviest|worst)\b",text) and (
                    q.sort_by!="GoalDifference" or q.direction!="asc"):
                raise ValueError("AI did not rank defeats by actual goal margin")


class GeneralMatchAnalyst:
    def __init__(self, planner=None, provider="groq"):
        self.planner=planner
        self.provider=provider
        self.context={}

    def ask(self, question: str, thread_id="default"):
        try:
            old=self.context.get(thread_id)
            plan=(self.planner(question,old) if self.planner else
                  plan_from_llm(question,old,provider=self.provider))
            validated=plan if isinstance(plan,Plan) else Plan.model_validate(plan)
            validate_question_alignment(question,validated,old)
            evidence=execute_plan(validated)
            self.context[thread_id]=validated.model_dump()
            tools=[{"tool":"general_match_query","arguments":item["query"],
                    "result":{"source":item["source"],"data":item["rows"],
                              "season_scope":item["season_scope"]}} for item in evidence]
            return {"route":"ai_general_match_analysis","complete":True,
                    "answer":render_plan(question,evidence),"evidence":tools,
                    "trace":["llm_proposed_typed_plan","validated_read_only_query",
                             "deterministic_answer"],"followups":[],
                    "planner_requests":1}
        except (ValueError,KeyError,TypeError) as exc:
            return {"route":"ai_plan_rejected","complete":False,
                    "answer":"I couldn't verify that analysis against the loaded match data. "
                             "Try specifying a team, season and a match-level statistic. "
                             "No football facts have been invented.",
                    "evidence":[],"trace":["unsupported_or_invalid_plan",
                                          "safe_error_type:"+type(exc).__name__],
                    "followups":[],"planner_requests":1}
