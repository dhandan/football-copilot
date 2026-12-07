"""Verified complete historical Premier League seasons, venues and head-to-head.

All football facts come from the existing *read-only* DuckDB analytics tools.
Requires an independently reconciled complete 20-team/38-match season; never
assumes an incomplete season is a full season or blends current/live snapshots.
No language model, forecast, data mutation or external credentials.
"""
from __future__ import annotations

from agent.football_tools import league_table, team_record, home_away_record, head_to_head

_FIELDS=("Played","Won","Drawn","Lost","Points","GoalsFor","GoalsAgainst")
_SOURCE="Premier League historical DuckDB team_match_stats (read-only)"


def _integer(row, key):
    value=row[key]
    if isinstance(value,bool) or value is None:
        raise ValueError("Invalid season statistic")
    n=int(value)
    if n!=value or n<0:
        raise ValueError("Invalid season statistic")
    return n


def _record(row):
    r={k:_integer(row,k) for k in _FIELDS}
    if (r["Won"]+r["Drawn"]+r["Lost"]!=r["Played"]
            or 3*r["Won"]+r["Drawn"]!=r["Points"]):
        raise ValueError("Inconsistent record")
    return r


def _full_season(season):
    table=league_table(season)["data"]
    # 20-team, 38-round Premier League seasons. Never falsely call a partial
    # league table complete; old 22-team seasons require a separate contract.
    if len(table)!=20:
        raise ValueError("Full historical 20-team season not verified")
    rows={}
    for row in table:
        team=str(row["Team"])
        if team in rows:
            raise ValueError("Duplicate team in season")
        data=_record(row)
        if data["Played"]!=38:
            raise ValueError("Incomplete or inconsistent historical season")
        rows[team]=data
    if sum(r["Won"] for r in rows.values())!=sum(r["Lost"] for r in rows.values()):
        raise ValueError("Season wins and losses do not reconcile")
    if sum(r["GoalsFor"] for r in rows.values())!=sum(r["GoalsAgainst"] for r in rows.values()):
        raise ValueError("Season goals do not reconcile")
    return rows


def _team(team, season, table):
    if team not in table:
        raise ValueError("Named team did not play in the selected season")
    records=team_record(team,season)["data"]
    if len(records)!=1 or str(records[0].get("Team"))!=team:
        raise ValueError("Missing unique team season record")
    record=_record(records[0])
    if record!=table[team]:
        raise ValueError("Team season row does not reconcile to the league table")
    return record


def _venues(team, season, record):
    result=home_away_record(team, season)["data"]
    if len(result)!=2:
        raise ValueError("Missing historic home/away rows")
    labels={"h":"Home","home":"Home","a":"Away","away":"Away"}
    parts={}
    for row in result:
        venue=labels.get(str(row["Venue"]).strip().lower())
        if not venue or venue in parts:
            raise ValueError("Ambiguous venue labels")
        parts[venue]=_record(row)
    if set(parts)!={"Home","Away"}:
        raise ValueError("Incomplete venue split")
    if any(parts[v]["Played"]!=19 for v in ("Home","Away")):
        raise ValueError("Home and away match counts are incomplete")
    if any(sum(parts[v][k] for v in parts)!=record[k] for k in _FIELDS):
        raise ValueError("Venue totals disagree with whole season")
    return parts


def _meetings(team1,team2,season):
    def selected(a,b):
        return [r for r in head_to_head(a,b)["data"] if str(r["Season"])==season]
    forward=selected(team1,team2)
    backward=selected(team2,team1)
    if len(forward)!=2 or len(backward)!=2:
        raise ValueError("Expected two reciprocal Premier League meetings in a completed season")
    def item(r):
        gf,ga=_integer(r,"GoalsFor"),_integer(r,"GoalsAgainst")
        venue={"h":"Home","home":"Home","a":"Away","away":"Away"}.get(
            str(r["Venue"]).lower())
        if venue is None or str(r["Opponent"])!=team2:
            raise ValueError("Missing H2H venue/opponent evidence")
        outcome="W" if gf>ga else "L" if gf<ga else "D"
        if str(r["Result"]).upper() not in (outcome,
                {"W":"WIN","D":"DRAW","L":"LOSS"}[outcome]):
            raise ValueError("Inconsistent H2H result")
        return (str(r["Date"])[:10],venue,gf,ga)
    observations=[item(r) for r in forward]
    if len({x[0] for x in observations})!=2 or {x[1] for x in observations}!={"Home","Away"}:
        raise ValueError("Invalid two-leg historical fixture evidence")
    inverted={(str(r["Date"])[:10],
        {"h":"Away","home":"Away","a":"Home","away":"Home"}.get(str(r["Venue"]).lower()),
        _integer(r,"GoalsAgainst"),_integer(r,"GoalsFor")) for r in backward}
    if set(observations)!=inverted:
        raise ValueError("Reciprocal H2H records disagree")
    return sorted(observations,reverse=True)


def answer_full_season(scope):
    """Return auditable answer + tool evidence. Raise ValueError to fail closed."""
    season=scope.season
    if not season or season=="2026/27":
        raise ValueError("A completed named historical season is required")
    teams=scope.teams
    if not 1<=len(teams)<=2 or scope.opposition or scope.trend:
        raise ValueError("Historical request outside verified tool scope")
    table=_full_season(season)
    records={team:_team(team,season,table) for team in teams}
    output=[f"### Answer\n**Verified historical season: {season}**",
            "All statistics below cover the **complete 38-match Premier League season**, not last-N form.",
            "", "| Team | P | W | D | L | Points | GF | GA | PPG |",
            "|:--|--:|--:|--:|--:|--:|--:|--:|--:|"]
    for team,r in records.items():
        output.append(f"| {team} | {r['Played']} | {r['Won']} | {r['Drawn']} | "
                      f"{r['Lost']} | {r['Points']} | {r['GoalsFor']} | {r['GoalsAgainst']} | "
                      f"{r['Points']/r['Played']:.2f} |")
    evidence=[{"tool":"league_table","arguments":{"season":season},
               "result":{"source":_SOURCE,"data":[{"Team":t,**v} for t,v in table.items()]}}]
    evidence.extend({"tool":"team_record","arguments":{"team":team,"season":season},
                     "result":{"source":_SOURCE,"data":[{"Team":team,**r}]}}
                    for team,r in records.items())
    followups=[]
    if scope.venues:
        output.extend(["","### Home and away (same 38-match season)",
                       "| Team | Venue | P | W | D | L | Points | GF | GA | PPG |",
                       "|:--|:--|--:|--:|--:|--:|--:|--:|--:|--:|"])
        for team,r in records.items():
            parts=_venues(team,season,r)
            for venue in ("Home","Away"):
                v=parts[venue]
                output.append(f"| {team} | {venue} | {v['Played']} | {v['Won']} | "
                              f"{v['Drawn']} | {v['Lost']} | {v['Points']} | "
                              f"{v['GoalsFor']} | {v['GoalsAgainst']} | {v['Points']/v['Played']:.2f} |")
            evidence.append({"tool":"home_away_record",
                             "arguments":{"team":team,"season":season},
                             "result":{"source":_SOURCE,
                                       "data":[{"Venue":v,**row} for v,row in parts.items()]}})
    if scope.h2h:
        if len(teams)!=2:
            raise ValueError("Season-specific head-to-head requires two named teams")
        a,b=teams
        meetings=_meetings(a,b,season)
        output.extend(["","### Head-to-head in the selected season",
                       f"From {a}'s perspective; **exactly two league meetings**.",
                       "| Date | Venue for first team | Score (first team–opponent) |",
                       "|:--|:--|:--|"])
        for date,venue,gf,ga in meetings:
            output.append(f"| {date} | {venue} | {gf}–{ga} |")
        evidence.append({"tool":"head_to_head","arguments":{"team1":a,"team2":b,"season":season},
                         "result":{"source":_SOURCE,
                                   "data":[{"Date":d,"Venue":v,"GoalsFor":gf,"GoalsAgainst":ga}
                                           for d,v,gf,ga in meetings]}})
    output.extend(["",f"*Source: {_SOURCE}; verified complete 20-team, "
                    "38-match league table, reconciled team records"
                    + (", venue splits" if scope.venues else "")
                    + (", reciprocal H2H match records" if scope.h2h else "")
                    + ".*"])
    if not scope.venues:
        followups.append("How did "+(" and ".join(teams))+
                         f" perform at home and away in {season}?")
    if len(teams)==2 and not scope.h2h:
        followups.append(f"What was the head-to-head between {teams[0]} and {teams[1]} in {season}?")
    return {"answer":"\n".join(output),"evidence":evidence,
            "trace":["historical_complete_season_guard","reconciled_source_rows","complete"],
            "complete":True,"route":"verified_full_season","planner_requests":0,
            "followups":followups[:2]}
