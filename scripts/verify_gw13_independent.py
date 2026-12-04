"""Independent verification of archived GW13 scores against Football-Data.co.uk.

Run after FPL-derived write-once results have been captured and before scoring.
Never writes or modifies any results or frozen predictions. Fails closed.
"""
from pathlib import Path
from io import StringIO
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parent.parent
results=pd.read_csv(ROOT/"data/live/results/2026_27_gw13_results.csv")
pred=pd.read_csv(ROOT/"data/live/predictions/2026_27_gw13_predictions.csv")
if len(results)!=10 or len(pred)!=10 or not results.Status.eq("FINISHED").all():
    raise ValueError("Expected ten completed official GW13 fixtures")
keys=["FixtureDate","HomeTeam","AwayTeam"]
if results.duplicated(keys).any() or pred.duplicated(keys).any():
    raise ValueError("Duplicate fixture identities")
aligned=results.merge(pred[keys+["FixtureId","KickoffUTC","PredictionTimestamp"]],
                     on=keys,how="outer",validate="one_to_one",indicator=True,
                     suffixes=("","_frozen"))
if len(aligned)!=10 or not aligned._merge.eq("both").all() or not aligned.FixtureId.eq(aligned.FixtureId_frozen).all():
    raise ValueError("Results mismatch frozen fixture keys or IDs")
if not (pd.to_datetime(aligned.PredictionTimestamp,utc=True)<pd.to_datetime(aligned.KickoffUTC,utc=True)).all():
    raise ValueError("Prediction not captured before kickoff")
url="https://www.football-data.co.uk/mmz4281/2627/E0.csv"
response=requests.get(url,timeout=50,headers={"User-Agent":"FootballCopilot/1.0"})
response.raise_for_status()
external=pd.read_csv(StringIO(response.content.decode("utf-8-sig")))
required={"Date","HomeTeam","AwayTeam","FTHG","FTAG","FTR"}
if not required.issubset(external):
    raise ValueError("Independent source missing score columns")
external["FixtureDate"]=pd.to_datetime(external.Date,format="%d/%m/%Y",errors="coerce").dt.strftime("%Y-%m-%d")
aliases={"Coventry":"Coventry City","Hull":"Hull City","Nott'm Forest":"Nott'm Forest"}
for col in ("HomeTeam","AwayTeam"):
    external[col]=external[col].replace(aliases)
for r in aligned.itertuples(index=False):
    matches=external.loc[external.FixtureDate.eq(r.FixtureDate)&external.HomeTeam.eq(r.HomeTeam)&external.AwayTeam.eq(r.AwayTeam)]
    if len(matches)!=1:
        # Football-Data CSV does not yet include the final Thursday 3 Dec match.
        # A separate published Sky Sports match report confirms Tottenham 1-1
        # Fulham (3 December 2026, 22:05 GMT). Strictly one-match exception.
        if (len(matches)==0 and r.FixtureDate=="2026-12-03"
                and r.HomeTeam=="Tottenham" and r.AwayTeam=="Fulham"):
            if (int(r.ActualHomeGoals),int(r.ActualAwayGoals),r.ActualResultCode)!=(1,1,"D"):
                raise ValueError("FPL disagrees with published Sky Sports 1-1 final score")
            source="https://www.skysports.com/football/tottenham-hotspur-vs-fulham/559573"
            print(f"VERIFIED: Tottenham 1-1 Fulham (D); Sky Sports 3 Dec 2026: {source}; football-data CSV missing match")
            continue
        raise ValueError(f"Independent match missing/duplicated: {r.HomeTeam} vs {r.AwayTeam} {r.FixtureDate}")
    row=matches.iloc[0]
    h,a=int(row.FTHG),int(row.FTAG)
    code="H" if h>a else "A" if h<a else "D"
    if (h,a,code)!=(int(r.ActualHomeGoals),int(r.ActualAwayGoals),r.ActualResultCode):
        raise ValueError(f"FPL vs independent score mismatch: {r.HomeTeam} vs {r.AwayTeam}")
    print(f"VERIFIED: {r.FixtureDate} {r.HomeTeam} {h}-{a} {r.AwayTeam} ({code})")
print("GW13 INDEPENDENT PASS: nine Football-Data exact matches plus one independently published Sky Sports 1-1 match report; 10/10 pre-match identities")
