"""Finalise GW15 retrospectively with immutable source-backed cumulative metrics.

Runs only after independent final results and four-way scoring have been saved.
Never regenerates or changes any past model, market, prediction or result file.
Archives a canonical exact GW6–GW15 fixture-level comparison and repairs the
season tracker omitted for GW11. Historical GW1–5 remains development evidence.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent.parent
LIVE=ROOT/"data/live"
LABELS=np.array(["H","D","A"])
INDICES={"H":0,"D":1,"A":2}
KEYS=["FixtureDate","HomeTeam","AwayTeam"]
PRED=["HomeWinProbability","DrawProbability","AwayWinProbability"]
FIXED=["ShadowHomeProbability","ShadowDrawProbability","ShadowAwayProbability"]
MARKET=["MarketHomeProbability","MarketDrawProbability","MarketAwayProbability"]
ADAPTIVE=["HomeProbability","DrawProbability","AwayProbability"]
VERSIONS={
    "Model 2":"Model2_v1.0",
    "Market-only":"market_snapshot",
    "Fixed 40/60":"Model2_OpeningMarket_40_60_v1.0",
    "Adaptive":"AdaptiveMarketConfidence_v1.0"
}


def validate_keys(data,name,gw):
    if len(data)!=10 or not set(KEYS).issubset(data):
        raise ValueError(f"{name} GW{gw}: expected exactly 10 fixtures with keys")
    if data.duplicated(KEYS).any() or data[KEYS].isna().any().any():
        raise ValueError(f"{name} GW{gw}: duplicate or missing identity")
    # GW8-10 immutable adaptive snapshots predate the Gameweek metadata column.
    # Their fixtures and original pre-match timestamps are checked separately.
    if "Gameweek" in data:
        if not data.Gameweek.eq(gw).all():
            raise ValueError(f"{name} GW{gw}: incorrect gameweek")
    elif name!="Adaptive":
        raise ValueError(f"{name} GW{gw}: mandatory Gameweek metadata missing")


def valid_probabilities(p,name,gw,atol=1e-6):
    p=np.asarray(p,dtype=float)
    if p.shape!=(10,3) or not np.isfinite(p).all() or (p<0).any() or (p>1).any():
        raise ValueError(f"{name} GW{gw}: invalid probabilities")
    if not np.allclose(p.sum(axis=1),1,atol=atol):
        raise ValueError(f"{name} GW{gw}: sum not 1")
    return p/p.sum(axis=1,keepdims=True)


def load_gameweek(gw):
    prefix=f"2026_27_gw{gw:02d}"
    pred=pd.read_csv(LIVE/"predictions"/f"{prefix}_predictions.csv")
    fixed=pd.read_csv(LIVE/"challenger_predictions"/f"{prefix}_market_shadow_predictions.csv")
    results=pd.read_csv(LIVE/"results"/f"{prefix}_results.csv")
    for label,d in (("prediction",pred),("fixed",fixed),("results",results)):
        validate_keys(d,label,gw)
    if not pred.ModelVersion.eq("Model2_v1.0").all():
        raise ValueError("Model version mismatch")
    if not fixed.ChallengerVersion.eq("Model2_OpeningMarket_40_60_v1.0").all():
        raise ValueError("Fixed champion version mismatch")
    if not (fixed.SnapshotType.eq("OFFICIAL").all() and
            fixed.ModelWeight.eq(.4).all() and fixed.MarketWeight.eq(.6).all()):
        raise ValueError("40/60 official weight mismatch")
    if not results.Status.eq("FINISHED").all():
        raise ValueError("Results incomplete")
    if results[["ActualHomeGoals","ActualAwayGoals"]].isna().any().any():
        raise ValueError("Missing final score")
    expected=np.where(results.ActualHomeGoals>results.ActualAwayGoals,"H",
                      np.where(results.ActualHomeGoals<results.ActualAwayGoals,"A","D"))
    if not np.array_equal(expected,results.ActualResultCode.to_numpy()):
        raise ValueError("Results outcome inconsistent with goals")
    for name,d in (("fixed",fixed),("results",results)):
        joined=pred[KEYS].merge(d[KEYS],on=KEYS,how="outer",indicator=True,validate="one_to_one")
        if len(joined)!=10 or not joined["_merge"].eq("both").all():
            raise ValueError(f"{name} fixture mismatch")
    if "FixtureId" in pred and "FixtureId" in results:
        x=pred[KEYS+["FixtureId"]].merge(results[KEYS+["FixtureId"]],on=KEYS,validate="one_to_one")
        if not x.FixtureId_x.eq(x.FixtureId_y).all():
            raise ValueError("Stable fixture ID mismatch")
    f=fixed.set_index(KEYS).loc[pd.MultiIndex.from_frame(pred[KEYS])].reset_index()
    res=results.set_index(KEYS).loc[pd.MultiIndex.from_frame(pred[KEYS])].reset_index()
    m=valid_probabilities(pred[PRED].to_numpy(dtype=float)/100,"Model2",gw,atol=.003)
    market=valid_probabilities(f[MARKET].to_numpy(dtype=float),"Market",gw)
    blend=valid_probabilities(f[FIXED].to_numpy(dtype=float),"Fixed",gw)
    if not np.allclose(.4*m+.6*market,blend,atol=1e-8):
        raise ValueError("Recorded blend differs from frozen inputs")
    probabilities={"Model 2":m,"Market-only":market,"Fixed 40/60":blend}
    if gw>=8:
        challenger=pd.read_csv(LIVE/"challenger_predictions"/f"{prefix}_adaptive_confidence_v1.csv")
        validate_keys(challenger,"Adaptive",gw)
        if not (challenger.ExperimentVersion.eq(VERSIONS["Adaptive"]).all()
                and challenger.ForecastRole.eq("ProspectiveChallenger").all()):
            raise ValueError("Adaptive version or release role mismatch")
        match=pred[KEYS].merge(challenger[KEYS],on=KEYS,how="outer",indicator=True,validate="one_to_one")
        if len(match)!=10 or not match["_merge"].eq("both").all():
            raise ValueError("Adaptive fixtures mismatch")
        a=challenger.set_index(KEYS).loc[pd.MultiIndex.from_frame(pred[KEYS])].reset_index()
        probabilities["Adaptive"]=valid_probabilities(a[ADAPTIVE].to_numpy(dtype=float),"Adaptive",gw)
    return pred,f,res,probabilities


def build_cumulative():
    scored=[]
    model_season=[]
    for gw in range(6,16):
        pred,f,res,probs=load_gameweek(gw)
        y=res.ActualResultCode.map(INDICES).to_numpy(dtype=int)
        if len(y)!=10 or pd.isna(y).any():
            raise ValueError("Missing actual result")
        target=np.eye(3)[y]
        for name,p in probs.items():
            pick=p.argmax(axis=1)
            for i in range(10):
                scored.append(dict(Gameweek=gw,FixtureDate=pred.FixtureDate.iloc[i],
                    HomeTeam=pred.HomeTeam.iloc[i],AwayTeam=pred.AwayTeam.iloc[i],
                    Approach=name,ActualResult=LABELS[y[i]],Prediction=LABELS[pick[i]],
                    Correct=int(pick[i]==y[i]),HomeProbability=p[i,0],
                    DrawProbability=p[i,1],AwayProbability=p[i,2],
                    LogLoss=-np.log(max(p[i,y[i]],1e-15)),
                    MulticlassBrier=float(np.square(p[i]-target[i]).sum()),
                    ColdStartUsed=str(pred.ColdStartUsed.iloc[i]).lower() in ("true","1","yes")))
        if gw in (15,):
            z=res.set_index(KEYS).loc[pd.MultiIndex.from_frame(pred[KEYS])].reset_index()
            m=probs["Model 2"]
            idx=m.argmax(axis=1)
            correct=int((idx==y).sum())
            exact=(pred.MostLikelyScore.astype(str).to_numpy()==z.ActualScore.astype(str).to_numpy())
            h_ae=np.abs(pred.ExpectedHomeGoals.to_numpy(dtype=float)-z.ActualHomeGoals.to_numpy(dtype=float))
            a_ae=np.abs(pred.ExpectedAwayGoals.to_numpy(dtype=float)-z.ActualAwayGoals.to_numpy(dtype=float))
            total_ae=np.abs((pred.ExpectedHomeGoals+pred.ExpectedAwayGoals).to_numpy(dtype=float)-
                            (z.ActualHomeGoals+z.ActualAwayGoals).to_numpy(dtype=float))
            cold=pred.ColdStartUsed.astype(str).str.lower().isin(["true","1","yes"]).to_numpy()
            model_season.append(dict(
                Season="2026/27",Gameweek=gw,Matches=10,ModelCorrect=correct,
                ModelAccuracyPct=correct*10,
                ModelLogLoss=float(np.mean(-np.log(m[np.arange(10),y]))),
                ModelBrier=float(np.mean(np.square(m-target).sum(axis=1))),
                ExactScores=int(exact.sum()),HomeGoalMAE=float(h_ae.mean()),
                AwayGoalMAE=float(a_ae.mean()),TotalGoalMAE=float(total_ae.mean()),
                AlwaysHomeAccuracyPct=float((y==0).mean()*100),
                HistoricalMajorityAccuracyPct=np.nan,HistoricalFrequencyAccuracyPct=np.nan,
                HistoricalFrequencyLogLoss=np.nan,HistoricalFrequencyBrier=np.nan,
                PredictedDraws=int((idx==1).sum()),ActualDraws=int((y==1).sum()),
                ModalOneOnePredictions=int(pred.MostLikelyScore.astype(str).eq("1-1").sum()),
                ActualOneOneResults=int(z.ActualScore.astype(str).eq("1-1").sum()),
                ColdStartMatches=int(cold.sum()),ColdStartCorrect=int((idx[cold]==y[cold]).sum()),
                ColdStartAccuracyPct=float(np.mean(idx[cold]==y[cold])*100) if cold.sum() else np.nan))
    fixture=pd.DataFrame(scored)
    if len(fixture)!=380 or fixture.duplicated(["Gameweek"]+KEYS+["Approach"]).any():
        raise ValueError("Cumulative expected 100*3 + 80 adaptive = 380 rows")
    rows=[]
    for name, window in (("GW6-GW15",fixture),
                         ("GW8-GW15",fixture[fixture.Gameweek>=8])):
        expected_games=100 if name=="GW6-GW15" else 80
        for approach,group in window.groupby("Approach",sort=False):
            if len(group)!=expected_games and name=="GW8-GW15":
                raise ValueError("Adaptive/four-way same window incomplete")
            if name=="GW6-GW15" and approach=="Adaptive":
                # Never give 80-match adaptive a false 100-match denominator.
                continue
            if len(group)!=expected_games:
                raise ValueError(f"Unexpected {approach} sample in {name}")
            rows.append(dict(Window=name,Approach=approach,Matches=len(group),
                Correct=int(group.Correct.sum()),Accuracy=float(group.Correct.mean()),
                LogLoss=float(group.LogLoss.mean()),
                MulticlassBrier=float(group.MulticlassBrier.mean()),
                ActualDraws=int(group.ActualResult.eq("D").sum()),
                SelectedDraws=int(group.Prediction.eq("D").sum()),
                ColdStartFixtures=int(group.ColdStartUsed.sum()),
                ColdStartCorrect=int(group.loc[group.ColdStartUsed,"Correct"].sum())))
    summary=pd.DataFrame(rows)
    orig=summary.loc[summary.Window.eq("GW6-GW15")]
    fm=orig.set_index("Approach")
    if (int(fm.loc["Model 2","Matches"]),int(fm.loc["Fixed 40/60","Matches"]))!=(100,100):
        raise ValueError("Cumulative 100-match Model2/fixed reconciliation failed")
    historical=fixture.loc[fixture.Gameweek<=14]
    hist=historical.groupby("Approach").Correct.sum()
    if (int(hist["Model 2"]),int(hist["Fixed 40/60"]))!=(38,42):
        raise ValueError("GW6–GW14 published results did not reconcile")
    return fixture,summary,pd.DataFrame(model_season)


def update_tracker(rows):
    path=LIVE/"evaluations/2026_27_season_performance.csv"
    existing=pd.read_csv(path)
    if existing.Gameweek.duplicated().any():
        raise ValueError("Existing season tracker has duplicate weeks")
    for gw in (15,):
        if gw in existing.Gameweek.values:
            raise ValueError(f"GW{gw} season tracker already recorded, refuse overwrite")
    newer=pd.concat([existing,rows[existing.columns]],ignore_index=True).sort_values("Gameweek")
    if len(newer)!=15 or list(newer.Gameweek)!=list(range(1,16)):
        raise ValueError("Season tracker continuity failed")
    newer.to_csv(path,index=False)
    return newer


def main():
    fixture,summary,missing=build_cumulative()
    root=LIVE/"evaluations"
    fixture_path=root/"2026_27_gw06_gw15_comparable_fixture_scores.csv"
    summary_path=root/"2026_27_gw06_gw15_comparable_summary.csv"
    for p in (fixture_path,summary_path):
        if p.exists():
            raise FileExistsError(f"Do not overwrite previously archived comparison {p}")
    # All in-memory source joins and tracker guards validated before publishing.
    tracker_path=LIVE/'evaluations/2026_27_season_performance.csv'
    existing=pd.read_csv(tracker_path)
    if 15 in existing.Gameweek.to_list() or len(existing)!=14:
        raise ValueError('Existing season tracker is not the frozen GW1-GW14 baseline')
    fixture.to_csv(fixture_path,index=False)
    summary.to_csv(summary_path,index=False)
    tracker=update_tracker(missing)
    print("GW15 FULL SEASON TRACKER",flush=True)
    print(tracker.tail(3).to_string(index=False),flush=True)
    print("GW6–GW15 EXACT SAME-FIXTURE CUMULATIVE METRICS",flush=True)
    print(summary.to_string(index=False),flush=True)
    mask=fixture.Gameweek.eq(15) & fixture.Approach.isin(["Model 2","Market-only","Fixed 40/60","Adaptive"])
    print("GW15 FIXTURE LEVEL PAIRED DECISIONS",flush=True)
    print(fixture.loc[mask,["HomeTeam","AwayTeam","Approach","Prediction","ActualResult","Correct"]].to_string(index=False),flush=True)
    print("SUCCESS. Historical original 1100 benchmark untouched; no model promoted.",flush=True)


if __name__=="__main__":
    main()
