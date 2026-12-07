"""GW14 independently published external score manifest vs immutable FPL finals.

A saved, human-transcribed 10-match score table comes from two complete public
2026-12-05/06 results listings (RTÉ Sport and All Football), with date and URLs
committed in reports/gw14_independent_results_manifest.json. This is NOT a
programmatic retrieval of those pages and must never be claimed as such.
Football-Data E0 CSV is an optional *third* cross-check; if it has no GW14
results, record source lag explicitly, and never claim Football-Data verified.
No source model/market/prediction/result is modified by this script.
"""
from io import StringIO
import json
from pathlib import Path
import pandas as pd
import requests

ROOT=Path(__file__).resolve().parents[1]
LIVE=ROOT/"data/live"
P="2026_27_gw14"
KEYS=["FixtureDate","HomeTeam","AwayTeam"]
r=pd.read_csv(LIVE/"results"/f"{P}_results.csv")
p=pd.read_csv(LIVE/"predictions"/f"{P}_predictions.csv")
m=pd.read_csv(LIVE/"challenger_predictions"/f"{P}_market_shadow_predictions.csv")
external_manifest=json.loads((ROOT/"reports/gw14_independent_results_manifest.json").read_text(encoding="utf-8"))
sources=external_manifest["sources"]
if len(sources)<2 or not all(str(x.get("publisher","")).strip() and str(x.get("url","")).startswith("https://") for x in sources):
    raise ValueError("External published scoreboard provenance incomplete")
external=pd.DataFrame(external_manifest["fixture_results"])
for name,d in (("frozen FPL",p),("archived official results",r),("frozen UK market",m),("independent published report",external)):
    if len(d)!=10 or d.duplicated(KEYS).any() or d[KEYS].isna().any().any():
        raise ValueError(f"{name}: expected 10 uniquely identified matches")
if not r.Status.eq("FINISHED").all():
    raise ValueError("FPL not complete")
joined=p[KEYS+["FixtureId","KickoffUTC","PredictionTimestamp"]].merge(
    r[KEYS+["FixtureId","ActualHomeGoals","ActualAwayGoals","ActualResultCode",
            "OriginalKickoffUTC","ActualKickoffUTC","ScheduleChanged"]],
    on=KEYS,how="outer",indicator=True,validate="one_to_one",suffixes=("_frozen","_actual"))
if len(joined)!=10 or not joined._merge.eq("both").all():
    raise ValueError("Archived FPL final fixtures differ from immutable pre-match fixtures")
if not joined.FixtureId_frozen.eq(joined.FixtureId_actual).all():
    raise ValueError("FPL stable IDs changed")
if not pd.to_datetime(joined.KickoffUTC,utc=True).eq(pd.to_datetime(joined.OriginalKickoffUTC,utc=True)).all():
    raise ValueError("Original FPL kickoff was silently rewritten")
if not (pd.to_datetime(joined.PredictionTimestamp,utc=True)<pd.to_datetime(joined.KickoffUTC,utc=True)).all():
    raise ValueError("Original pre-match capture occurred after frozen kickoff")
if not (pd.to_datetime(joined.PredictionTimestamp,utc=True)<pd.to_datetime(joined.ActualKickoffUTC,utc=True)).all():
    raise ValueError("Original pre-match capture occurred after actual rescheduled kickoff")
if not m[KEYS].merge(p[KEYS],on=KEYS,how="outer",validate="one_to_one",indicator=True)._merge.eq("both").all():
    raise ValueError("Market identities did not match original fixtures")
cross=joined.drop(columns="_merge").merge(external,on=KEYS,how="outer",validate="one_to_one",indicator=True,
                  suffixes=("_fpl","_published"))
if len(cross)!=10 or not cross._merge.eq("both").all():
    raise ValueError("Published external score list does not contain exactly ten frozen FPL fixtures")
for row in cross.itertuples(index=False):
    actual_date=pd.Timestamp(row.ActualKickoffUTC).tz_convert("Europe/London").strftime("%Y-%m-%d")
    if actual_date!=row.FixtureDate:
        raise ValueError(f"Actual fixture date differs from independently published date: {row.HomeTeam} vs {row.AwayTeam}")
    h,a=int(row.ActualHomeGoals_fpl),int(row.ActualAwayGoals_fpl)
    eh,ea=int(row.ActualHomeGoals_published),int(row.ActualAwayGoals_published)
    code="H" if eh>ea else "A" if eh<ea else "D"
    if (h,a,row.ActualResultCode)!=(eh,ea,code):
        raise ValueError(f"FPL vs independently published score DISAGREEMENT: {row.HomeTeam} vs {row.AwayTeam}")
    print(f"INDEPENDENT PUBLISHED CHECK {row.FixtureDate}: {row.HomeTeam} {h}-{a} {row.AwayTeam} ({code})",flush=True)
shifts=int(joined.ScheduleChanged.astype(str).str.lower().eq("true").sum())
print(f"FPL original-versus-actual kickoff changes explicitly audited: {shifts}/10",flush=True)
# Third-source best-effort. Never infer an external score from later events.
try:
    u="https://www.football-data.co.uk/mmz4281/2627/E0.csv"
    response=requests.get(u,timeout=40,headers={"User-Agent":"FootballCopilot/1.0"})
    response.raise_for_status()
    fd=pd.read_csv(StringIO(response.content.decode("utf-8-sig")))
    if not {"Date","HomeTeam","AwayTeam","FTHG","FTAG","FTR"}.issubset(fd.columns):
        raise ValueError("Football-Data missing mandatory fields")
    fd["ActualFixtureDate"]=pd.to_datetime(fd.Date,format="%d/%m/%Y",errors="coerce").dt.strftime("%Y-%m-%d")
    for c in ("HomeTeam","AwayTeam"):
        fd[c]=fd[c].replace({"Coventry":"Coventry City","Hull":"Hull City","Spurs":"Tottenham","Man Utd":"Man United"})
    covered=0
    for row in cross.itertuples(index=False):
        matched=fd.loc[fd.ActualFixtureDate.eq(row.FixtureDate)&fd.HomeTeam.eq(row.HomeTeam)&fd.AwayTeam.eq(row.AwayTeam)]
        if len(matched)>1:
            raise ValueError("Duplicated external Football-Data fixture")
        if len(matched)==0:
            continue
        x=matched.iloc[0]
        if (int(x.FTHG),int(x.FTAG),str(x.FTR))!=(int(row.ActualHomeGoals_fpl),int(row.ActualAwayGoals_fpl),row.ActualResultCode):
            raise ValueError(f"Football-Data contradicts FPL and two published scoreboards: {row.HomeTeam} vs {row.AwayTeam}")
        covered+=1
    print(f"FOOTBALL-DATA THIRD-SOURCE COVERAGE: {covered}/10 (missing matches are not counted as independently verified by Football-Data)",flush=True)
except (requests.exceptions.RequestException,UnicodeError,pd.errors.ParserError) as err:
    print(f"FOOTBALL-DATA THIRD SOURCE UNAVAILABLE ({type(err).__name__}); no verification credit claimed",flush=True)
print("GW14 INDEPENDENT VERIFICATION PASS: 10/10 FPL exact full-time results match TWO separately published full-round results listings (static audited manifest).",flush=True)
