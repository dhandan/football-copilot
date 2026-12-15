"""Advance cumulative prospective scoring by exactly ONE complete gameweek.

Uses the previous immutable cumulative archive plus the newly verified frozen
fixture-level four-way scores. No recomputation of prior gameweeks, no retroactive
weights/odds. Original 1,100 OOT baseline is a separate experiment.
"""
from __future__ import annotations

import csv
import io
from pathlib import Path
from scripts.gameweek_model_governance import ACTIVE_APPROACHES, ADAPTIVE_LABEL, require_no_adaptive_release

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LABELS = {
    "Model2_v1.0": "Model 2",
    "Market_only_GW15": "Market-only",
    "Model2_OpeningMarket_40_60_v1.0": "Fixed 40/60",
    "AdaptiveMarketConfidence_v1.0": "Adaptive",
}
COHORTS = ("Model 2","Market-only","Fixed 40/60","Adaptive")


def calculate(root: Path, gameweek: int):
    root = Path(root)
    require_no_adaptive_release(root, gameweek)
    if not 16 <= gameweek <= 38:
        raise ValueError("First increment starts after immutable GW15 archive")
    live = root / "data/live"
    stem = f"2026_27_gw{gameweek:02d}"
    previous = f"2026_27_gw06_gw{gameweek-1:02d}"
    current = f"2026_27_gw06_gw{gameweek:02d}"
    folder = live / "evaluations"
    old = pd.read_csv(folder / f"{previous}_comparable_fixture_scores.csv")
    new = pd.read_csv(folder / f"{stem}_four_way_fixture_scores.csv")
    summary = pd.read_csv(folder / f"{stem}_four_way_summary.csv")
    pred = pd.read_csv(live / "predictions" / f"{stem}_predictions.csv")
    result = pd.read_csv(live / "results" / f"{stem}_results.csv")
    if not (len(old) == 380 + 30 * (gameweek - 16)
            and len(new) == 30 and len(summary) == 3):
        raise ValueError("Historical and new sample sizes incomplete")
    if set(old.Gameweek) != set(range(6,gameweek)) or set(new.Gameweek) != {gameweek}:
        raise ValueError("Missing or extraneous gameweeks")
    if set(new.Approach) != set(ACTIVE_APPROACHES):
        raise ValueError("Unregistered approach in four-way scores")
    if not summary.Matches.eq(10).all() or not set(summary.Approach) == set(ACTIVE_APPROACHES):
        raise ValueError("Four-way summary incomplete")
    keys = ["FixtureDate","HomeTeam","AwayTeam"]
    for frame in (new,pred,result):
        if len(frame) != 10 and frame is not new:
            raise ValueError("Missing actual or prediction fixture")
        if frame.duplicated(keys).any():
            if frame is not new:
                raise ValueError("Duplicate gameweek identity")
    if new.duplicated(keys+["Approach"]).any():
        raise ValueError("Duplicate four-way gameweek fixture score")
    if new.groupby("Approach").size().to_dict() != {x:10 for x in ACTIVE_APPROACHES}:
        raise ValueError("Unbalanced four-way score cohorts")
    incoming = new.rename(columns={"ActualResultCode":"ActualResult",
                                    "PredictedResultCode":"Prediction"}).copy()
    incoming["Approach"] = incoming.Approach.map(LABELS)
    new_fields = list(old.columns)
    if not set(new_fields).issubset(incoming.columns):
        raise ValueError("Incompatible historical scoring schema")
    incoming = incoming[new_fields]
    all_rows = pd.concat([old,incoming],ignore_index=True)
    if all_rows.duplicated(["Gameweek"]+keys+["Approach"]).any():
        raise ValueError("Cumulative duplicate fixture/method")
    if len(all_rows) != 380+30*(gameweek-15):
        raise ValueError("Cumulative count wrong")
    rows=[]
    for window,lo in ((f"GW6-GW{gameweek}",6),(f"GW8-GW{gameweek}",8)):
        subset=all_rows.loc[all_rows.Gameweek.ge(lo)]
        approaches=COHORTS[:3] if lo==6 else COHORTS
        for approach in approaches:
            expected = 80 if approach == "Adaptive" else 10*(gameweek-lo+1)
            part=subset.loc[subset.Approach.eq(approach)]
            if len(part)!=expected:
                raise ValueError("Incompatible same-fixture denominators")
            report_window = "GW8-GW15 (retired)" if approach == "Adaptive" else window
            rows.append(dict(Window=report_window,Approach=approach,Matches=expected,
                Correct=int(part.Correct.sum()),Accuracy=float(part.Correct.mean()),
                LogLoss=float(part.LogLoss.mean()),
                MulticlassBrier=float(part.MulticlassBrier.mean()),
                ActualDraws=int(part.ActualResult.eq("D").sum()),
                SelectedDraws=int(part.Prediction.eq("D").sum()),
                ColdStartFixtures=int(part.ColdStartUsed.sum()),
                ColdStartCorrect=int(part.loc[part.ColdStartUsed,"Correct"].sum())))
    cumulative_summary=pd.DataFrame(rows)
    current_model = new.loc[new.Approach.eq("Model2_v1.0")]
    pred_for_join = pred.drop(columns=["ActualHomeGoals","ActualAwayGoals","ActualResult","ActualScore","ActualResultCode","Evaluated"],errors="ignore")
    pred_result = pred_for_join.merge(result,on=keys,how="inner",validate="one_to_one")
    if len(pred_result)!=10 or not result.Status.eq("FINISHED").all():
        raise ValueError("Incomplete actual full-time evidence")
    if result.ActualResultCode.isna().any():
        raise ValueError("Unverified actual outcomes")
    # Numerical rows are reused from immutable new four-way scorer.
    cold = current_model.ColdStartUsed.astype(str).str.lower().isin(("true","1","yes"))
    exact = pred_result.MostLikelyScore.astype(str).eq(pred_result.ActualScore.astype(str))
    actual_code = pred_result.ActualResultCode
    h_error = abs(pred_result.ExpectedHomeGoals.to_numpy(float)-pred_result.ActualHomeGoals.to_numpy(float))
    a_error = abs(pred_result.ExpectedAwayGoals.to_numpy(float)-pred_result.ActualAwayGoals.to_numpy(float))
    total_error=abs((pred_result.ExpectedHomeGoals+pred_result.ExpectedAwayGoals).to_numpy(float)
                    -(pred_result.ActualHomeGoals+pred_result.ActualAwayGoals).to_numpy(float))
    selected = current_model.PredictedResultCode
    season_row=dict(Season="2026/27",Gameweek=gameweek,Matches=10,
        ModelCorrect=int(current_model.Correct.sum()),
        ModelAccuracyPct=float(current_model.Correct.mean()*100),
        ModelLogLoss=float(current_model.LogLoss.mean()),
        ModelBrier=float(current_model.MulticlassBrier.mean()),
        ExactScores=int(exact.sum()),HomeGoalMAE=float(h_error.mean()),
        AwayGoalMAE=float(a_error.mean()),TotalGoalMAE=float(total_error.mean()),
        AlwaysHomeAccuracyPct=float(actual_code.eq("H").mean()*100),
        HistoricalMajorityAccuracyPct="",HistoricalFrequencyAccuracyPct="",
        HistoricalFrequencyLogLoss="",HistoricalFrequencyBrier="",
        PredictedDraws=int(selected.eq("D").sum()),
        ActualDraws=int(actual_code.eq("D").sum()),
        ModalOneOnePredictions=int(pred.MostLikelyScore.astype(str).eq("1-1").sum()),
        ActualOneOneResults=int(result.ActualScore.astype(str).eq("1-1").sum()),
        ColdStartMatches=int(cold.sum()),
        ColdStartCorrect=int(current_model.loc[cold,"Correct"].sum()),
        ColdStartAccuracyPct=float(current_model.loc[cold,"Correct"].mean()*100) if cold.any() else "")
    tracker_path=folder/"2026_27_season_performance.csv"
    tracker=pd.read_csv(tracker_path)
    if list(tracker.Gameweek)!=list(range(1,gameweek)):
        raise ValueError("Canonical tracker not contiguous through previous gameweek")
    fieldnames=list(tracker.columns)
    if set(season_row)!=set(fieldnames):
        raise ValueError("Tracker schema has changed")
    return all_rows[new_fields], cumulative_summary, season_row, current, tracker_path, fieldnames


def publish(root: Path, gameweek: int):
    root=Path(root)
    folder=root / "data/live/evaluations"
    prefix=f"2026_27_gw06_gw{gameweek:02d}"
    output1=folder/f"{prefix}_comparable_fixture_scores.csv"
    output2=folder/f"{prefix}_comparable_summary.csv"
    if output1.exists() or output2.exists():
        raise FileExistsError("Cumulative archive already published; no overwrite")
    rows, summary, season, _, tracker, fields = calculate(root,gameweek)
    original=tracker.read_text(encoding="utf-8")
    if not original.endswith("\n"):
        raise ValueError("Existing tracker must end with newline to append without rewriting history")
    buffer=io.StringIO(newline="")
    writer=csv.DictWriter(buffer,fieldnames=fields,lineterminator="\n")
    writer.writerow(season)
    appended=original+buffer.getvalue()
    # All complete in-memory integrity checks precede publication.
    with output1.open("x",encoding="utf-8",newline="") as f:
        rows.to_csv(f,index=False)
    with output2.open("x",encoding="utf-8",newline="") as f:
        summary.to_csv(f,index=False)
    # Atomic rename of the mutable season tracker; its old text is unchanged.
    temp=tracker.with_name(tracker.name+f".gw{gameweek:02d}.tmp")
    with temp.open("x",encoding="utf-8",newline="") as f:
        f.write(appended)
    temp.replace(tracker)
    return output1, output2, tracker
