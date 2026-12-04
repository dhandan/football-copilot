"""H03 final, read-only draw-probability diagnostic.

Inputs: original, repeatedly used historical 1,100-match prediction ledger,
and the 80 genuinely time-frozen GW6–GW13 fixtures. They are NEVER pooled.
All checks use original 1X2 vectors; this script does not fit, tune, predict,
or write a modified forecast. Bootstrap intervals are exploratory, not a claim
of model superiority or independent holdout validation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "reports/model6/model6_walk_forward_predictions.csv"
LIVE = ROOT / "data/live/evaluations/2026_27_gw06_gw13_comparable_fixture_scores.csv"
METHODS = ("Model 2", "Market-only", "Fixed 40/60")
LABELS = np.array(["H", "D", "A"])
CODE = {"H": 0, "D": 1, "A": 2}
BINS = [-0.000001, 0.15, 0.20, 0.25, 0.30, 1.000001]
BIN_LABELS = ["<=15%", "15-20%", "20-25%", "25-30%", ">30%"]


def verify_vectors(p):
    p = np.asarray(p, dtype=float)
    if p.ndim != 2 or p.shape[1] != 3 or not len(p):
        raise ValueError("Invalid probability matrix shape")
    if not np.isfinite(p).all() or (p < 0).any() or (p > 1).any():
        raise ValueError("Invalid probability value")
    if not np.allclose(p.sum(axis=1), 1, rtol=0, atol=1e-6):
        raise ValueError("Non-normalised source probabilities")
    return p


def draw_auc(draw_probability, is_draw):
    """Mann–Whitney AUC: chance of a draw getting higher p(D) than a non-draw."""
    d = np.asarray(draw_probability, dtype=float)
    y = np.asarray(is_draw, dtype=bool)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if not n0 or not n1:
        return float("nan")
    ranks = pd.Series(d).rank(method="average").to_numpy()
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def diagnostics(p, actual):
    p = verify_vectors(p)
    actual = np.asarray(actual, dtype=str)
    if len(actual) != len(p) or not np.isin(actual, LABELS).all():
        raise ValueError("Invalid outcome truth")
    y = actual == "D"
    d = p[:, 1]
    n = len(d)
    selected = LABELS[p.argmax(axis=1)]
    win_max = np.maximum(p[:, 0], p[:, 2])
    # P(D)'s share must exceed the largest win class to become argmax,
    # not merely exceed historical draw frequency.
    draw_rank_second = (d > np.minimum(p[:, 0], p[:, 2])) & (d < win_max)
    flip_threshold = win_max / (1 - d + win_max)
    flip_additional = np.maximum(0, flip_threshold - d)
    expected = float(d.sum())
    observed = int(y.sum())
    sigma = float(np.sqrt(np.sum(d * (1-d))))
    actual_index = np.fromiter((CODE[v] for v in actual), dtype=int)
    ll = -np.log(np.maximum(p[np.arange(n), actual_index], 1e-15))
    brier = np.square(p - np.eye(3)[actual_index]).sum(axis=1)
    return {
        "matches": n,
        "actual_draws": observed,
        "actual_draw_rate": observed/n,
        "expected_draws": expected,
        "mean_p_draw": expected/n,
        "observed_minus_expected_draws": observed-expected,
        "draw_count_z": float((observed-expected)/sigma) if sigma else float("nan"),
        "draw_count_95pct_approx": [expected-1.96*sigma, expected+1.96*sigma],
        "selected_draws": int((selected=="D").sum()),
        "draw_second_rank": int(draw_rank_second.sum()),
        "draw_third_rank": int((d <= np.minimum(p[:,0],p[:,2])).sum()),
        "max_draw_probability": float(d.max()),
        "mean_winner_vs_draw_margin": float((win_max-d).mean()),
        "min_winner_vs_draw_margin": float((win_max-d).min()),
        "minimum_draw_boost_to_flip_class": float(flip_additional.min()),
        "median_draw_boost_to_flip_class": float(np.median(flip_additional)),
        "mean_p_draw_actual_draw": float(d[y].mean()) if observed else float("nan"),
        "mean_p_draw_not_draw": float(d[~y].mean()) if observed<n else float("nan"),
        "draw_discrimination_auc": draw_auc(d,y),
        "binary_draw_brier": float(np.mean((d-y)**2)),
        "binary_draw_logloss": float(np.mean(-y.astype(float)*np.log(np.maximum(d,1e-15))
                  -(~y)*np.log(np.maximum(1-d,1e-15)))),
        "overall_correct": int(np.sum(selected==actual)),
        "overall_accuracy": float(np.mean(selected==actual)),
        "overall_logloss": float(ll.mean()),
        "overall_multiclass_brier": float(brier.mean()),
    }


def calibration_bins(p, actual, split, method):
    d=verify_vectors(p)[:,1]
    y=(np.asarray(actual)=="D").astype(int)
    group=pd.DataFrame({"p":d,"actual":y})
    group["band"]=pd.cut(group.p,bins=BINS,labels=BIN_LABELS,include_lowest=True)
    out=group.groupby("band",observed=False).agg(
        n=("actual","size"),draws=("actual","sum"),
        expected_draws=("p","sum"),mean_p_draw=("p","mean"),
        actual_rate=("actual","mean")).reset_index()
    out.insert(0,"Method",method)
    out.insert(0,"Split",split)
    return out


def history():
    x=pd.read_csv(HIST)
    keys=["Date","HomeTeam","AwayTeam"]
    if len(x)!=1100 or x.duplicated(keys).any() or x[keys].isna().any().any():
        raise ValueError("Historical 1,100-match fixture identity fails")
    if int(x.ActualResult.eq("D").sum())!=268:
        raise ValueError("Historical draw count changed")
    model=verify_vectors(x[["Model2HomeProb","Model2DrawProb","Model2AwayProb"]])
    market=verify_vectors(x[["MarketOpenHomeProb","MarketOpenDrawProb","MarketOpenAwayProb"]])
    fixed=verify_vectors(.4*model+.6*market)
    y=x.ActualResult.to_numpy()
    if int((LABELS[fixed.argmax(axis=1)]==y).sum())!=594:
        raise ValueError("Immutable 594/1100 historical reference not reproduced")
    return y, {"Model 2":model,"Market-only":market,"Fixed 40/60":fixed}


def prospective():
    x=pd.read_csv(LIVE)
    keys=["Gameweek","FixtureDate","HomeTeam","AwayTeam"]
    if len(x)!=300 or x.duplicated(keys+["Approach"]).any():
        raise ValueError("Expected 300 unique GW6-13 fixture/method audit rows")
    out={}
    canonical=None
    for method in METHODS:
        d=x[x.Approach.eq(method)].sort_values(keys).reset_index(drop=True)
        if len(d)!=80 or not set(d.Gameweek)==set(range(6,14)):
            raise ValueError("Expected 80 same-fixture prospective snapshots")
        if not d.groupby("Gameweek").size().eq(10).all():
            raise ValueError("A gameweek does not have 10 matches")
        if canonical is None:
            canonical=d[keys+["ActualResult"]].copy()
        elif not d[keys+["ActualResult"]].equals(canonical):
            raise ValueError("Prospective outcomes or fixtures mismatch across methods")
        p=verify_vectors(d[["HomeProbability","DrawProbability","AwayProbability"]])
        if not np.array_equal(LABELS[p.argmax(axis=1)],d.Prediction.to_numpy()):
            raise ValueError("Archived selections do not agree with archived vectors")
        if not np.array_equal((LABELS[p.argmax(axis=1)]==d.ActualResult.to_numpy()).astype(int),
                              d.Correct.to_numpy(dtype=int)):
            raise ValueError("Archived outcomes and scores disagree")
        out[method]=p
    assert canonical is not None
    if int(canonical.ActualResult.eq("D").sum())!=21:
        raise ValueError("GW6-13 original draw count drift")
    expected={"Model 2":37,"Market-only":40,"Fixed 40/60":40}
    for method,p in out.items():
        if int((LABELS[p.argmax(axis=1)]==canonical.ActualResult.to_numpy()).sum())!=expected[method]:
            raise ValueError("Published cumulative accuracy drift")
    return canonical.ActualResult.to_numpy(),out,canonical.Gameweek.to_numpy()


def bootstrap_auc(p,actual,blocks=None,n_resamples=3000):
    rng=np.random.default_rng(13032026)
    y=np.asarray(actual)=="D"
    draw=verify_vectors(p)[:,1]
    if blocks is None:
        draw_groups=[np.array([k]) for k in range(len(y))]
    else:
        b=np.asarray(blocks)
        draw_groups=[np.where(b==v)[0] for v in np.unique(b)]
    estimates=[]
    for _ in range(n_resamples):
        idx=np.concatenate([draw_groups[k] for k in rng.integers(0,len(draw_groups),len(draw_groups))])
        z=draw_auc(draw[idx],y[idx])
        if np.isfinite(z):
            estimates.append(z)
    if len(estimates)<n_resamples//2:
        raise ValueError("Too few valid bootstrap samples")
    return np.quantile(estimates,[.025,.975]).tolist()


def paired_market_difference(model,market,actual,blocks=None,n_resamples=3000):
    """Positive delta means model has worse scores than market-only."""
    y=np.array([CODE[v] for v in actual],dtype=int)
    t=np.eye(3)[y]
    def losses(p):
        return (-np.log(np.maximum(p[np.arange(len(y)),y],1e-15)),
                np.square(p-t).sum(axis=1))
    a,b=losses(model)
    c,d=losses(market)
    rng=np.random.default_rng(13032027)
    if blocks is None:
        groups=[np.array([i]) for i in range(len(y))]
    else:
        x=np.asarray(blocks)
        groups=[np.flatnonzero(x==i) for i in np.unique(x)]
    diffs=np.empty((n_resamples,2))
    for i in range(n_resamples):
        idx=np.concatenate([groups[k] for k in rng.integers(len(groups),size=len(groups))])
        diffs[i]=[(a[idx]-c[idx]).mean(),(b[idx]-d[idx]).mean()]
    return {"delta_logloss":float((a-c).mean()),
            "delta_logloss_bootstrap_95pct":np.quantile(diffs[:,0],[.025,.975]).tolist(),
            "delta_multiclass_brier":float((b-d).mean()),
            "delta_brier_bootstrap_95pct":np.quantile(diffs[:,1],[.025,.975]).tolist(),
            "bootstrap_unit":"fixture" if blocks is None else "gameweek (8 small clusters)"}


def fmt(x):
    return f"{x:.3f}"


def run(out_dir):
    hy,hp=history()
    ly,lp,gw=prospective()
    info={}
    bands=[]
    for name,y,methods,blocks in (
            ("Historical (development/reused)",hy,hp,None),
            ("GW6-GW13 (prospective frozen)",ly,lp,gw)):
        obj={}
        for method in METHODS:
            p=methods[method]
            d=diagnostics(p,y)
            d["draw_auc_bootstrap_95pct"]=bootstrap_auc(p,y,blocks)
            obj[method]=d
            bands.append(calibration_bins(p,y,name,method))
        obj["paired_versus_market"]={
            "Model 2":paired_market_difference(methods["Model 2"],methods["Market-only"],y,blocks),
            "Fixed 40/60":paired_market_difference(methods["Fixed 40/60"],methods["Market-only"],y,blocks)
        }
        info[name]=obj
    out_dir.mkdir(parents=True,exist_ok=True)
    (out_dir/"summary.json").write_text(json.dumps(info,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    pd.concat(bands,ignore_index=True).to_csv(out_dir/"calibration_bands.csv",index=False)
    rows=[
        "# H03 final draw discrimination diagnostic — 4 December 2026",
        "",
        "**Type:** read-only, descriptive, preregistered source inputs. No new draw challenger, tuning, or production modification.",
        "",
        "**Evidence:** 1,100 historical previously reused/development fixtures (2023/24–2025/26) versus 80 independently frozen GW6–GW13 fixtures (2026/27). **Never pool their accuracy or claim the historical evidence is fresh validation.**",
        "",
        "| Dataset | Model | Draws observed | Expected draws (sum P(D)) | Mean P(D) | Selected draws | Draw AUC (95% exploratory bootstrap CI) | Full 1X2 accuracy |",
        "|---|---|---:|---:|---:|---:|---|---:|",
    ]
    for split,obj in info.items():
        for method in METHODS:
            v=obj[method]
            a,b=v["draw_auc_bootstrap_95pct"]
            rows.append(f'| {split} | {method} | {v["actual_draws"]}/{v["matches"]} | {fmt(v["expected_draws"])} | {v["mean_p_draw"]:.2%} | {v["selected_draws"]} | {fmt(v["draw_discrimination_auc"])} [{fmt(a)}, {fmt(b)}] | {v["overall_accuracy"]:.2%} |')
    rows.extend(["","## The three questions",""])
    for split,obj in info.items():
        v=obj["Fixed 40/60"]
        p=obj["paired_versus_market"]["Fixed 40/60"]
        a,b=p["delta_logloss_bootstrap_95pct"]
        c,e=p["delta_brier_bootstrap_95pct"]
        rows.extend([
            f"### {split}",
            f'**Draw selection versus prediction:** {v["actual_draws"]} actual draws, yet {v["selected_draws"]} argmax draws. The fixed blend assigns **{v["mean_p_draw"]:.2%}** probability to draws (expected **{v["expected_draws"]:.1f}** draws versus observed **{v["actual_draws"]}**). The approximate independent-Bernoulli draw-count 95% prediction range is **{v["draw_count_95pct_approx"][0]:.1f}–{v["draw_count_95pct_approx"][1]:.1f}**; it is a diagnostic, not a significance test for dependent football outcomes.',
            f'**Ranking geometry:** draw is second-ranked on **{v["draw_second_rank"]}/{v["matches"]}** and third-ranked on **{v["draw_third_rank"]}/{v["matches"]}** fixtures; maximum P(draw) **{v["max_draw_probability"]:.2%}**, mean winning-class-minus-draw margin **{v["mean_winner_vs_draw_margin"]:.2%}**. The median *mechanical* draw-probability increase that would flip argmax, while reducing win mass proportionally, is **{v["median_draw_boost_to_flip_class"]:.2%}**. This is **not** a suggested adjustment or model fit.',
            f'**Discrimination:** actual draws averaged P(draw) **{v["mean_p_draw_actual_draw"]:.2%}**, non-draws **{v["mean_p_draw_not_draw"]:.2%}**. Draw AUC **{v["draw_discrimination_auc"]:.3f}** (0.5 means no ranking signal; 1.0 perfect). AUC intervals are exploratory.',
            f'**Market incremental value:** fixed blend minus market-only paired mean Log Loss **{p["delta_logloss"]:+.5f}** (bootstrap 95% [{a:+.5f}, {b:+.5f}]); Brier **{p["delta_multiclass_brier"]:+.5f}** ([{c:+.5f}, {e:+.5f}]). Positive values favour market-only. Bootstrap intervals reflect {"only 8 week clusters" if "GW6-" in split else "reused historical fixtures"} and do not establish causal or deployable superiority.',
            ""
        ])
    rows.extend([
        "## Decision — NO-GO for another same-information draw challenger",
        "",
        "Draws are **not** assigned zero probability; selection under argmax is a different property from marginal calibration. Do not fit draw multipliers, reweight home/draw/away, force a 1X2 draw pick, or recycle Dixon–Coles/Model 4/H03 v1 using these evaluated fixtures.",
        "",
        "The first diagnostic is whether predicted marginal draw counts and draw AUC explain the apparent zero-draw anomaly; the second is the paired market-only comparison. Small prospective samples, sample-dependent calibration and historical reuse preclude any deployment claims. Evidence can justify a *new* hypothesis only if a legally accessible, point-in-time independent pre-match signal has demonstrated incremental information beyond prices. Research H03 on this evidence is closed; continue **unmodified official forecasts**, and prioritise market-only prospective governance (H01) plus independent event-data feasibility (#15).",
        "",
        "Inputs: `reports/model6/model6_walk_forward_predictions.csv` and `data/live/evaluations/2026_27_gw06_gw13_comparable_fixture_scores.csv`. Derived results: `summary.json` and `calibration_bands.csv`. Reproducible with `python -m scripts.h03_final_diagnostic`. No old predictions, odds or outcomes overwritten.",
        ""
    ])
    (out_dir/"REPORT.md").write_text("\n".join(rows),encoding="utf-8")
    for split,obj in info.items():
        print(split)
        for method in METHODS:
            x=obj[method]
            print(f'  {method}: selected_draws={x["selected_draws"]}, actual={x["actual_draws"]}, expected={x["expected_draws"]:.2f}, auc={x["draw_discrimination_auc"]:.3f}, correct={x["overall_correct"]}/{x["matches"]}')
    print("H03 FINAL DIAGNOSTIC PASSED: no new forecasts or training")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,
                        default=ROOT/"reports/h03_final_draw_diagnostic")
    args=parser.parse_args()
    run(args.output_dir)
