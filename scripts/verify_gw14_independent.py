"""GW14 independent exact score cross-check, fail closed on unmatched sources.

The canonical source is the saved finished-FPL result ledger matched to the
original immutable FPL fixture IDs. Independent verification uses the entire
2026/27 Football-Data E0 match CSV; it may only verify a fixture if exact date,
home team, away team, goals and H/D/A all agree. No data is written here.
"""
from pathlib import Path
from io import StringIO
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parents[1]
LIVE=ROOT/"data/live"
P="2026_27_gw14"
results=pd.read_csv(LIVE/"results"/f"{P}_results.csv")
pred=pd.read_csv(LIVE/"predictions"/f"{P}_predictions.csv")
market=pd.read_csv(LIVE/"challenger_predictions"/f"{P}_market_shadow_predictions.csv")
if len(results)!=10 or len(pred)!=10 or len(market)!=10:
    raise ValueError("Required exactly 10 original frozen fixtures, results and market observations")
keys=["FixtureDate","HomeTeam","AwayTeam"]
for n,d in (("FPL",results),("forecast",pred),("market",market)):
    if d.duplicated(keys).any() or d[keys].isna().any().any():
        raise ValueError(f"{n}: invalid fixture identities")
if not results.Status.eq("FINISHED").all():
    raise ValueError("Not all 10 FPL fixtures finished")
joined=pred[keys+["FixtureId","KickoffUTC","PredictionTimestamp"]].merge(
    results[keys+["FixtureId","ActualHomeGoals","ActualAwayGoals","ActualResultCode","ActualKickoffUTC","OriginalKickoffUTC","ScheduleChanged"]],
    on=keys,how="outer",validate="one_to_one",indicator=True,suffixes=("_frozen","_actual"))
if len(joined)!=10 or not joined._merge.eq("both").all():
    raise ValueError("Official result identity differs from frozen predictions")
if not joined.FixtureId_frozen.eq(joined.FixtureId_actual).all():
    raise ValueError("FPL fixture identifier changed")
if not (pd.to_datetime(joined.PredictionTimestamp,utc=True)<pd.to_datetime(joined.KickoffUTC,utc=True)).all():
    raise ValueError("Frozen prediction not before kickoff")
if not pd.to_datetime(joined.OriginalKickoffUTC,utc=True).eq(pd.to_datetime(joined.KickoffUTC,utc=True)).all():
    raise ValueError("Original kickoff in result audit differs from immutable frozen fixture")
if not (pd.to_datetime(joined.PredictionTimestamp,utc=True)<pd.to_datetime(joined.ActualKickoffUTC,utc=True)).all():
    raise ValueError("Rescheduled actual kickoff was before prediction freeze")
if not market[keys].merge(pred[keys],on=keys,how="outer",indicator=True,validate="one_to_one")._merge.eq("both").all():
    raise ValueError("Odds snapshot mismatch")

url="https://www.football-data.co.uk/mmz4281/2627/E0.csv"
response=requests.get(url,timeout=50,headers={"User-Agent":"FootballCopilot/1.0"})
response.raise_for_status()
external=pd.read_csv(StringIO(response.content.decode("utf-8-sig")))
required={"Date","HomeTeam","AwayTeam","FTHG","FTAG","FTR"}
if not required.issubset(external):
    raise ValueError("Football-Data has missing mandatory result fields")
external["FixtureDate"]=pd.to_datetime(external.Date,format="%d/%m/%Y",errors="coerce").dt.strftime("%Y-%m-%d")
aliases={"Coventry":"Coventry City","Hull":"Hull City","Man Utd":"Man United","Spurs":"Tottenham","Nott'm Forest":"Nott'm Forest"}
for column in ("HomeTeam","AwayTeam"):
    external[column]=external[column].replace(aliases)
passed=0
missing=[]
for r in joined.itertuples(index=False):
    actual_date=pd.Timestamp(r.ActualKickoffUTC).tz_convert("Europe/London").strftime("%Y-%m-%d")
    rows=external.loc[external.FixtureDate.eq(actual_date)&
                      external.HomeTeam.eq(r.HomeTeam)&external.AwayTeam.eq(r.AwayTeam)]
    if len(rows)==0:
        missing.append(f"original {r.FixtureDate}, actual {actual_date}, {r.HomeTeam} v {r.AwayTeam}")
        continue
    if len(rows)!=1:
        raise ValueError(f"Duplicate external fixture: {r.HomeTeam} v {r.AwayTeam}")
    actual=rows.iloc[0]
    h,a=int(actual.FTHG),int(actual.FTAG)
    result="H" if h>a else "A" if h<a else "D"
    if (h,a,result)!=(int(r.ActualHomeGoals),int(r.ActualAwayGoals),r.ActualResultCode):
        raise ValueError(f"INDEPENDENT SCORE DISAGREEMENT: {r.HomeTeam} v {r.AwayTeam}")
    passed+=1
    print(f"VERIFIED {actual_date}: {r.HomeTeam} {h}-{a} {r.AwayTeam} ({result})",flush=True)
if missing:
    print(f"INDEPENDENT PROVIDER INCOMPLETE: {passed}/10 matches crosschecked; missing {len(missing)}:",*missing,sep="\n",flush=True)
    raise RuntimeError("Football-Data incomplete; source-specific external verification required before GW14 scoring")
if passed!=10:
    raise RuntimeError("Independent 10/10 verification incomplete")
print("GW14 INDEPENDENT VERIFICATION PASSED: 10/10 Football-Data exact actual-date/score matches; archived FPL source IDs and original kickoffs unchanged",flush=True)
print("FPL rescheduled kickoffs:",int(joined.ScheduleChanged.astype(str).str.lower().eq("true").sum()),flush=True)
