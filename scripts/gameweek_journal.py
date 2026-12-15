"""Generate a complete source-led immutable pre-match journal for any GW.

Uses actual archived files only. No new forecast, market query, or invented values.
"""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np
from scripts.gameweek_release_gate import fixture_keys, timestamp
from scripts.gameweek_model_governance import adaptive_eligible, require_no_adaptive_release


def publish(root: Path, gameweek: int):
    root = Path(root)
    prefix = f"2026_27_gw{gameweek:02d}"
    live = root / "data/live"
    out = root / "docs/gameweeks" / f"GW{gameweek:02d}.md"
    if out.exists():
        raise FileExistsError("Gameweek journal already published; never rewrite")
    require_no_adaptive_release(root, gameweek)
    sources = {
        "Model2": live / "predictions" / f"{prefix}_predictions.csv",
        "Fixed": live / "challenger_predictions" / f"{prefix}_market_shadow_predictions.csv",
    }
    markets = list((live / "market").glob(f"{prefix}_opening_market_official_*.csv"))
    if len(markets) != 1:
        raise ValueError("Exactly one official market capture mandatory")
    sources["Market"] = markets[0]
    if adaptive_eligible(gameweek):
        sources["Adaptive"] = live / "challenger_predictions" / f"{prefix}_adaptive_confidence_v1.csv"
    data = {name: pd.read_csv(path) for name, path in sources.items()}
    keys = {name: fixture_keys(df.to_dict("records"), gameweek) for name, df in data.items()}
    if any(k != keys["Model2"] for k in keys.values()):
        raise ValueError("Four-way fixture join not identical")
    model, fixed, market = (data[n] for n in ("Model2","Fixed","Market"))
    adaptive = data.get("Adaptive")
    if set(model.ModelVersion) != {"Model2_v1.0"} or set(fixed.ChallengerVersion) != {"Model2_OpeningMarket_40_60_v1.0"}:
        raise ValueError("Frozen model versions changed")
    if not model.ForecastRole.eq("Benchmark").all() or not fixed.ForecastRole.eq("ProvisionalChampion").all():
        raise ValueError("Unexpected forecast governance roles")
    if adaptive is not None and (not adaptive.ForecastRole.eq("ProspectiveChallenger").all() or not adaptive.ExperimentVersion.eq("AdaptiveMarketConfidence_v1.0").all()):
        raise ValueError("Unapproved adaptive change")
    if not fixed.ModelWeight.eq(.4).all() or not fixed.MarketWeight.eq(.6).all():
        raise ValueError("Fixed 40/60 weights changed")
    if not fixed.SnapshotType.eq("OFFICIAL").all():
        raise ValueError("Unofficial fixed source")
    core = ["FixtureDate","HomeTeam","AwayTeam"]
    merged = model.merge(fixed[core + ["ShadowHomeProbability","ShadowDrawProbability","ShadowAwayProbability",
                                          "MarketHomeProbability","MarketDrawProbability","MarketAwayProbability","BookmakerCount"]],
                         on=core,validate="one_to_one")
    if adaptive is not None:
        merged = merged.merge(adaptive[core + ["HomeProbability","DrawProbability","AwayProbability"]],
                              on=core,validate="one_to_one")
    merged = merged.sort_values(["KickoffUTC","HomeTeam"])
    draw_column = "DrawProbability_x" if adaptive is not None else "DrawProbability"
    m = merged[["HomeWinProbability",draw_column,"AwayWinProbability"]].to_numpy(dtype=float)/100
    m = m/m.sum(axis=1,keepdims=True)
    k = merged[["MarketHomeProbability","MarketDrawProbability","MarketAwayProbability"]].to_numpy(dtype=float)
    z = merged[["ShadowHomeProbability","ShadowDrawProbability","ShadowAwayProbability"]].to_numpy(dtype=float)
    a = (merged[["HomeProbability","DrawProbability_y","AwayProbability"]].to_numpy(dtype=float)
         if adaptive is not None else None)
    if not (np.isfinite(z).all() and np.allclose(z,.4*m+.6*k,atol=1e-7) and np.allclose(z.sum(axis=1),1,atol=1e-8)):
        raise ValueError("Unreconciled frozen 40/60 probabilities")
    if a is not None and not (np.isfinite(a).all() and np.allclose(a.sum(axis=1),1,atol=1e-8)):
        raise ValueError("Unreconciled adaptive probabilities")
    lookup = {name:df.set_index(core) for name,df in data.items()}
    for row in merged.itertuples():
        key = (row.FixtureDate,row.HomeTeam,row.AwayTeam)
        actual_kickoff = timestamp(str(lookup["Model2"].loc[key,"KickoffUTC"]))
        if timestamp(str(lookup["Model2"].loc[key,"PredictionTimestamp"])) >= actual_kickoff or timestamp(str(lookup["Market"].loc[key,"SnapshotTimestamp"])) >= actual_kickoff:
            raise ValueError("Pre-match timestamps invalid")
    names = ("H","D","A")
    picks = lambda p: names[int(np.argmax(p))]
    rows=[]
    for i,row in enumerate(merged.itertuples()):
        extra = f" {picks(a[i])} |" if a is not None else ""
        rows.append(f"| {row.FixtureDate} {row.FixtureTime} | {row.HomeTeam} vs {row.AwayTeam} | {row.MostLikelyScore} | {picks(m[i])} | {picks(k[i])} | {picks(z[i])} |{extra} {z[i,0]*100:.2f}% / {z[i,1]*100:.2f}% / {z[i,2]*100:.2f}% |")
    t24 = int(model.T24Eligible.astype(str).str.lower().isin(("true","1")).sum())
    lead = float(pd.to_numeric(model.LeadHours).min())
    cold = int(model.ColdStartUsed.astype(str).str.lower().isin(("true","1")).sum())
    bks = f"{int(market.BookmakerCount.min())}–{int(market.BookmakerCount.max())}"
    text = f"""# 2026/27 GW{gameweek:02d} — official pre-match journal

**Pre-match frozen, post-match pending.** This journal was generated entirely from write-once source files and does not establish any final result.

- Model2 v1.0: **benchmark**; fixed 40/60: **provisional primary**.
- UK market-only: **external comparator, not a promotion candidate**.
- Adaptive v1.0: **retired after GW15; no GW16+ adaptive forecast**. GW8–GW15 remains immutable history.
- First fixture minimum lead: **{lead:.2f} hours**; T−24 eligibility: **{t24}/10**; cold starts: **{cold}/10**.
- UK market complete bookmaker counts: **{bks}** per fixture. Captured odds are *live UK market at snapshot time*, not necessarily opening odds.

## Frozen evidence
""" + "\n".join(f"- {name}: `{path.relative_to(root)}`" for name,path in sources.items()) + f"""

## Ten genuine pre-match fixtures and predictions

The modal exact score and highest-probability H/D/A are **different metrics**.
Fixed probabilities shown in order Home / Draw / Away.

| Date/time (UK) | Fixture | Model2 modal score | Model2 H/D/A | Market H/D/A | Fixed H/D/A |{(" Adaptive H/D/A |" if adaptive is not None else "")} Fixed probabilities |
|---|---|---|---|---|---|{("---|" if adaptive is not None else "")}---|
""" + "\n".join(rows) + f"""

## Mandatory post-match requirements

Independently verify all ten final FPL scores with at least two actual published
results sources and document each fixture in `reports/gw{gameweek:02d}_independent_results_manifest.json`.
Only then run the complete ten-match evaluation of the registered active approaches; update equal-sample
cumulative comparisons, the season tracker, V2 freshness acceptance, source index,
model card and sprint issue. Do **not** overwrite any frozen snapshot or re-tune
weights retrospectively. This journal records **pre-match only**.
"""
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x",encoding="utf-8") as handle:
        handle.write(text)
    return out
