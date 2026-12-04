# H03 final draw discrimination diagnostic — 4 December 2026

**Type:** read-only, descriptive, preregistered source inputs. No new draw challenger, tuning, or production modification.

**Evidence:** 1,100 historical previously reused/development fixtures (2023/24–2025/26) versus 80 independently frozen GW6–GW13 fixtures (2026/27). **Never pool their accuracy or claim the historical evidence is fresh validation.**

| Dataset | Model | Draws observed | Expected draws (sum P(D)) | Mean P(D) | Selected draws | Draw AUC (95% exploratory bootstrap CI) | Full 1X2 accuracy |
|---|---|---:|---:|---:|---:|---|---:|
| Historical (development/reused) | Model 2 | 268/1100 | 250.859 | 22.81% | 0 | 0.527 [0.488, 0.569] | 52.18% |
| Historical (development/reused) | Market-only | 268/1100 | 256.645 | 23.33% | 0 | 0.549 [0.509, 0.587] | 54.09% |
| Historical (development/reused) | Fixed 40/60 | 268/1100 | 254.331 | 23.12% | 0 | 0.543 [0.502, 0.582] | 54.00% |
| GW6-GW13 (prospective frozen) | Model 2 | 21/80 | 18.389 | 22.99% | 0 | 0.571 [0.404, 0.730] | 46.25% |
| GW6-GW13 (prospective frozen) | Market-only | 21/80 | 19.693 | 24.62% | 0 | 0.592 [0.456, 0.718] | 50.00% |
| GW6-GW13 (prospective frozen) | Fixed 40/60 | 21/80 | 19.171 | 23.96% | 0 | 0.591 [0.452, 0.731] | 50.00% |

## The three questions

### Historical (development/reused)
**Draw selection versus prediction:** 268 actual draws, yet 0 argmax draws. The fixed blend assigns **23.12%** probability to draws (expected **254.3** draws versus observed **268**). The approximate independent-Bernoulli draw-count 95% prediction range is **227.0–281.6**; it is a diagnostic, not a significance test for dependent football outcomes.
**Ranking geometry:** draw is second-ranked on **523/1100** and third-ranked on **577/1100** fixtures; maximum P(draw) **28.99%**, mean winning-class-minus-draw margin **29.67%**. The median *mechanical* draw-probability increase that would flip argmax, while reducing win mass proportionally, is **15.87%**. This is **not** a suggested adjustment or model fit.
**Discrimination:** actual draws averaged P(draw) **23.67%**, non-draws **22.94%**. Draw AUC **0.543** (0.5 means no ranking signal; 1.0 perfect). AUC intervals are exploratory.
**Market incremental value:** fixed blend minus market-only paired mean Log Loss **+0.00792** (bootstrap 95% [+0.00268, +0.01310]); Brier **+0.00473** ([+0.00109, +0.00837]). Positive values favour market-only. Bootstrap intervals reflect reused historical fixtures and do not establish causal or deployable superiority.

### GW6-GW13 (prospective frozen)
**Draw selection versus prediction:** 21 actual draws, yet 0 argmax draws. The fixed blend assigns **23.96%** probability to draws (expected **19.2** draws versus observed **21**). The approximate independent-Bernoulli draw-count 95% prediction range is **11.7–26.6**; it is a diagnostic, not a significance test for dependent football outcomes.
**Ranking geometry:** draw is second-ranked on **32/80** and third-ranked on **48/80** fixtures; maximum P(draw) **27.21%**, mean winning-class-minus-draw margin **26.32%**. The median *mechanical* draw-probability increase that would flip argmax, while reducing win mass proportionally, is **14.09%**. This is **not** a suggested adjustment or model fit.
**Discrimination:** actual draws averaged P(draw) **24.76%**, non-draws **23.68%**. Draw AUC **0.591** (0.5 means no ranking signal; 1.0 perfect). AUC intervals are exploratory.
**Market incremental value:** fixed blend minus market-only paired mean Log Loss **+0.02655** (bootstrap 95% [+0.00568, +0.04936]); Brier **+0.01819** ([+0.00240, +0.03568]). Positive values favour market-only. Bootstrap intervals reflect only 8 week clusters and do not establish causal or deployable superiority.

## Decision — NO-GO for another same-information draw challenger

Draws are **not** assigned zero probability; selection under argmax is a different property from marginal calibration. Do not fit draw multipliers, reweight home/draw/away, force a 1X2 draw pick, or recycle Dixon–Coles/Model 4/H03 v1 using these evaluated fixtures.

The first diagnostic is whether predicted marginal draw counts and draw AUC explain the apparent zero-draw anomaly; the second is the paired market-only comparison. Small prospective samples, sample-dependent calibration and historical reuse preclude any deployment claims. Evidence can justify a *new* hypothesis only if a legally accessible, point-in-time independent pre-match signal has demonstrated incremental information beyond prices. Research H03 on this evidence is closed; continue **unmodified official forecasts**, and prioritise market-only prospective governance (H01) plus independent event-data feasibility (#15).

Inputs: `reports/model6/model6_walk_forward_predictions.csv` and `data/live/evaluations/2026_27_gw06_gw13_comparable_fixture_scores.csv`. Derived results: `summary.json` and `calibration_bands.csv`. Reproducible with `python -m scripts.h03_final_diagnostic`. No old predictions, odds or outcomes overwritten.
