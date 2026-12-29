# 2026/27 GW17 — official post-match retrospective

Football-Data and open-matchday (fixturedl) matched all ten FPL scores, dates and teams.
This document is separate from the immutable [pre-match journal](GW17.md).

## Three active prospective methods, same ten matches

| Method / governance role | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---:|---:|---:|---:|
| Model 2 benchmark | 5/10 | 50.0% | 1.085767 | 0.669957 |
| Market-only external | 6/10 | 60.0% | 1.053326 | 0.643539 |
| Fixed 40/60 provisional primary | 6/10 | 60.0% | 1.061568 | 0.651045 |

- Actual draws: **3/10**; Model2 argmax draw selections: **0/10**.
- Model2 modal exact-score hits: **1/10**; cold-start correctness: **1/3**.
- Market-only is an **external reference**, not an automatic promotion candidate.
- Fixed 40/60 is the **unchanged provisional primary**; adaptive v1.0 was **retired after GW15** and its 80-match evaluation remains historical evidence only.
- Never treat this small gameweek as proof of ≥56% accuracy or a causal effect.

## Prospective equal-fixture cumulative performance

| Window | Method | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---|---:|---:|---:|---:|
| GW6-GW17 | Model 2 | 54/120 | 45.0% | 1.090283 | 0.659278 |
| GW6-GW17 | Market-only | 59/120 | 49.2% | 1.024440 | 0.615703 |
| GW6-GW17 | Fixed 40/60 | 59/120 | 49.2% | 1.044417 | 0.628702 |
| GW8-GW17 | Model 2 | 46/100 | 46.0% | 1.095946 | 0.661338 |
| GW8-GW17 | Market-only | 48/100 | 48.0% | 1.052420 | 0.635799 |
| GW8-GW17 | Fixed 40/60 | 48/100 | 48.0% | 1.064235 | 0.642149 |
| GW8-GW15 (retired) | Adaptive | 36/80 | 45.0% | 1.092897 | 0.660396 |

## Audit links and governance

- [Ten verified GW17 results](../../data/live/results/2026_27_gw17_results.csv)
- [Source-by-source independent check](../../reports/gw17_independent_results_manifest.json)
- [Three-method fixture-level scoring](../../data/live/evaluations/2026_27_gw17_four_way_fixture_scores.csv)
- [Three-method gameweek summary](../../data/live/evaluations/2026_27_gw17_four_way_summary.csv)
- [Cumulative same-fixture scoring](../../data/live/evaluations/2026_27_gw06_gw17_comparable_fixture_scores.csv)
- [Season performance tracker](../../data/live/evaluations/2026_27_season_performance.csv)

## Fixture review

The percentages show the probability each method assigned to the outcome that happened.

| Fixture | Score | Model 2 | Market | Fixed |
|---|---|---:|---:|---:|
| Aston Villa v Leeds | 2-0 | 44.7% | 43.6% | 44.1% |
| Everton v Sunderland | 0-2 | 29.4% | 21.6% | 24.7% |
| Fulham v Brighton | 0-4 | 58.7% | 50.3% | 53.6% |
| Ipswich v Brentford | 0-0 | 21.8% | 22.9% | 22.5% |
| Tottenham v Bournemouth | 1-0 | 44.7% | 42.5% | 43.4% |
| Hull City v Liverpool | 1-1 | 20.5% | 21.2% | 20.9% |
| Newcastle v Man City | 1-2 | 39.1% | 51.2% | 46.4% |
| Coventry City v Chelsea | 1-3 | 46.0% | 57.7% | 53.0% |
| Man United v Nott'm Forest | 2-0 | 32.1% | 46.8% | 40.9% |
| Crystal Palace v Arsenal | 1-1 | 21.6% | 19.8% | 20.5% |

Manchester United was the only split. Model 2 backed Forest, the other two backed United. Excluding that game reverses the weekly Log Loss ranking (Model 2 1.08015, fixed 1.08017, market 1.08590). All ten count. Everton was the largest individual Log Loss gain for fixed over market. United was its largest loss.

All three missed Sunderland and the three draws. Both fixed favourites above 60% drew (Liverpool and Arsenal). Model 2 offered 1–1 nine times and hit only Palace v Arsenal. Each method scored 1/3 on promoted-team fixtures.

## H10 shadow monitoring

[Archived shadow scores](https://github.com/dhandan/football-copilot/blob/cee53111460901c330b02b0ed1a7cf10c5cf7daf/reports/h10/gw17/score.json) matched the official outcomes and fixed losses on all ten. Only Newcastle v Man City yielded late odds and line-ups together. City won 2–1. Its market probability fell by 1.89 points, below the three-point flag.

| Same match | Correct | Log Loss | Brier |
|---|---:|---:|---:|
| Fixed | 1/1 | 0.768742 | 0.433151 |
| H10A refreshed odds | 1/1 | 0.793460 | 0.451194 |
| H10B plus line-ups | 1/1 | 0.770509 | 0.433736 |

Coverage was 1/4 eligible. Everton and Fulham had neither capture, United had line-ups only. No late odds record exists for those three. Exclude them without backfilling. Investigate scheduler timing and provider availability before the GW20 coverage review. One match cannot establish an effect.

## GW18 decision

Keep fixed 40/60 provisional, Model 2 as benchmark and market-only as the external reference. Across GW6–17 fixed won six of ten disagreements against Model 2, lost one and both missed three (exploratory two-sided exact paired p = 0.125). Fixed improved weekly Log Loss nine times against Model 2 and four times against market. It matched 114 market picks and each won two of the six disagreements. No demonstrated incremental accuracy over market.

Fixed expected 28.61 draws against 34 observed. None ranked first. Continue tracking calibration separately from selection. Keep H03 closed, H07 observational and adaptive retired. Preserve all forecasts and weights. Track H10 coverage and paired performance separately.
