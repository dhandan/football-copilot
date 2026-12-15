"""Independent two-provider verification of all ten official FPL results.

Only publish a write-once manifest if *every* match exactly agrees in identity,
played date and score between: original FPL, Football-Data.co.uk E0, ESPN eng.1.
No interpolation, fuzzy match, manually entered scores or fabricated sources.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

from scripts.gameweek_release_gate import read_ten, fixture_keys
from scripts.run_gameweek_once import team_name

ROOT = Path(__file__).resolve().parent.parent
FOOTBALL_DATA_URL = "https://www.football-data.co.uk/mmz4281/2627/E0.csv"
ESPN_URL = "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard"
EXTRA_ALIASES = {
    "Brighton & Hove Albion":"Brighton","Brighton and Hove Albion":"Brighton",
    "AFC Bournemouth":"Bournemouth","Wolverhampton Wanderers":"Wolves",
    "Nottingham Forest":"Nott'm Forest","Manchester Utd":"Man United",
    "Manchester United":"Man United","Manchester City":"Man City",
    "Ipswich Town":"Ipswich","Coventry":"Coventry City",
    "Coventry City FC":"Coventry City","Hull":"Hull City","Hull City AFC":"Hull City",
    "Tottenham Hotspur":"Tottenham","Spurs":"Tottenham",
    "West Ham United":"West Ham","Newcastle United":"Newcastle",
    "Leeds United":"Leeds", "Sheffield United":"Sheffield United"
}


def normalise(value: str) -> str:
    return team_name(EXTRA_ALIASES.get(str(value).strip(), str(value).strip()))


def checked_response(url: str, params=None):
    try:
        response=requests.get(url, params=params, timeout=40,
                              headers={"User-Agent":"FootballCopilot/1.0"})
        response.raise_for_status()
        return response.content
    except requests.RequestException as exc:
        provider="ESPN" if "espn" in url else "Football-Data"
        raise ValueError(f"{provider} verification request failed ({type(exc).__name__}); no verification claimed") from None


def unique_matches(rows):
    output={}
    for date, home, away, goals_h, goals_a in rows:
        if not date or not home or not away:
            continue
        key=(date, normalise(home), normalise(away))
        value=(int(goals_h),int(goals_a))
        if min(value)<0:
            raise ValueError("Negative external final score")
        if key in output and output[key] != value:
            raise ValueError(f"Conflicting external scores for {key}")
        output[key]=value
    return output


def parse_football_data(raw: bytes):
    data=pd.read_csv(io.BytesIO(raw))
    needed={"Date","HomeTeam","AwayTeam","FTHG","FTAG","FTR"}
    if not needed.issubset(data):
        raise ValueError("Football-Data provider missing required published fields")
    rows=[]
    for row in data.itertuples(index=False):
        date=pd.to_datetime(row.Date,format="%d/%m/%Y",errors="coerce")
        if pd.isna(date) or pd.isna(row.FTHG) or pd.isna(row.FTAG):
            continue
        h,a=int(row.FTHG),int(row.FTAG)
        code="H" if h>a else "A" if h<a else "D"
        if str(row.FTR) != code:
            raise ValueError("Football-Data score outcome contradicts goals")
        rows.append((date.strftime("%Y-%m-%d"),row.HomeTeam,row.AwayTeam,h,a))
    return unique_matches(rows)


def parse_score(value):
    if isinstance(value,dict):
        value=value.get("value",value.get("displayValue"))
    if value is None or isinstance(value,bool):
        raise ValueError("ESPN completed fixture missing score")
    if isinstance(value,float) and not value.is_integer():
        raise ValueError("ESPN fractional football goal score")
    return int(value)


def parse_espn(raw: bytes):
    payload=json.loads(raw.decode("utf-8"))
    if not isinstance(payload,dict) or not isinstance(payload.get("events"),list):
        raise ValueError("ESPN scoreboard missing events")
    rows=[]
    for event in payload["events"]:
        competitions=event.get("competitions") or []
        if len(competitions)!=1:
            continue
        comp=competitions[0]
        state=comp.get("status",event.get("status")) or {}
        completed=(state.get("type") or {}).get("completed")
        if completed is not True:
            continue
        competitors=comp.get("competitors") or []
        home=[x for x in competitors if x.get("homeAway")=="home"]
        away=[x for x in competitors if x.get("homeAway")=="away"]
        if len(home)!=1 or len(away)!=1:
            raise ValueError("ESPN completed fixture has ambiguous home/away competitors")
        h,a=home[0],away[0]
        date=pd.to_datetime(comp.get("date",event.get("date")),utc=True,errors="coerce")
        if pd.isna(date):
            raise ValueError("ESPN completed fixture missing played date")
        played=date.tz_convert("Europe/London").strftime("%Y-%m-%d")
        rows.append((played,h.get("team",{}).get("displayName"),
                     a.get("team",{}).get("displayName"),
                     parse_score(h.get("score")),parse_score(a.get("score"))))
    return unique_matches(rows)


def verify(root: Path, gameweek: int, provider_data=None):
    root=Path(root)
    results=read_ten(root/"data/live/results"/f"2026_27_gw{gameweek:02d}_results.csv")
    fixture_keys(results,gameweek)
    if any(r.get("Status")!="FINISHED" for r in results):
        raise ValueError("All ten official final results required")
    official={}
    dates=[]
    for r in results:
        kickoff=pd.to_datetime(r.get("ActualKickoffUTC"),utc=True,errors="coerce")
        if pd.isna(kickoff):
            raise ValueError("Missing audited actual kickoff UTC")
        date=kickoff.tz_convert("Europe/London").strftime("%Y-%m-%d")
        key=(date,r["HomeTeam"],r["AwayTeam"])
        h,a=int(r["ActualHomeGoals"]),int(r["ActualAwayGoals"])
        code="H" if h>a else "A" if h<a else "D"
        if r.get("ActualResultCode")!=code:
            raise ValueError("Official outcome inconsistent with full-time score")
        if key in official:
            raise ValueError("Duplicate official played fixture")
        official[key]=(h,a)
        dates.append(kickoff.tz_convert("Europe/London").strftime("%Y%m%d"))
    window=f"{min(dates)}-{max(dates)}"
    espn_source=ESPN_URL+f"?dates={window}&limit=200"
    if provider_data is None:
        fd_raw=checked_response(FOOTBALL_DATA_URL)
        espn_raw=checked_response(ESPN_URL,params={"dates":window,"limit":"200"})
    else:
        fd_raw,espn_raw=provider_data
    fd=parse_football_data(fd_raw)
    espn=parse_espn(espn_raw)
    for name,provider in (("Football-Data",fd),("ESPN",espn)):
        missing=[key for key in official if key not in provider]
        differences=[key for key in official if key in provider and provider[key]!=official[key]]
        if missing or differences:
            raise ValueError(f"{name} independent verification incomplete: missing {len(missing)}/10, mismatches {len(differences)}/10; no manifest")
    manifest={
        "audit_date_utc":datetime.now(timezone.utc).isoformat(),
        "verification_method":"Automated exact 10/10 2026/27 FPL vs independent Football-Data E0 CSV and ESPN eng.1 completed fixtures; each actual played date, home/away identity and full-time score matched.",
        "gameweek":gameweek,
        "sources":[
            {"publisher":"Football-Data.co.uk","url":FOOTBALL_DATA_URL,"coverage":10,
             "retrieved_sha256":hashlib.sha256(fd_raw).hexdigest()},
            {"publisher":"ESPN","url":espn_source,"coverage":10,
             "retrieved_sha256":hashlib.sha256(espn_raw).hexdigest()}
        ],
        "fixture_results":[
            {field:r[field] for field in ("FixtureDate","HomeTeam","AwayTeam","ActualHomeGoals","ActualAwayGoals")}
            for r in results
        ],
        "status":"INDEPENDENT_10_OF_10_RECONCILED",
    }
    return manifest


def publish(root: Path, gameweek: int):
    root=Path(root)
    output=root/"reports"/f"gw{gameweek:02d}_independent_results_manifest.json"
    if output.exists():
        raise FileExistsError("Independent manifest already published; no overwrite")
    evidence=verify(root,gameweek)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x",encoding="utf-8") as f:
        json.dump(evidence,f,indent=2)
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gameweek",type=int,required=True)
    parser.add_argument("--dry-run",action="store_true")
    args=parser.parse_args()
    if args.dry_run:
        r=verify(ROOT,args.gameweek)
        print(f"GW{args.gameweek:02d} 10/10 FPL, Football-Data and ESPN exact match; no files written",r["status"])
    else:
        print("INDEPENDENT VERIFIED MANIFEST:",publish(ROOT,args.gameweek))


if __name__=="__main__":
    main()
