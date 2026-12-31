# 2026/27 GW18 — official post-match retrospective

Football-Data and open-matchday (non-Football-Data sources) matched all ten FPL scores, teams and dates.
This document is separate from the immutable [pre-match journal](GW18.md).

## Three active prospective methods, same ten matches

| Method / governance role | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---:|---:|---:|---:|
| Model 2 benchmark | 6/10 | 60.0% | 0.934919 | 0.543985 |
| Market-only external | 7/10 | 70.0% | 0.854515 | 0.493606 |
| Fixed 40/60 provisional primary | 6/10 | 60.0% | 0.882601 | 0.510254 |

- Actual draws: **3/10**; Model2 argmax draw selections: **0/10**.
- Model2 modal exact-score hits: **1/10**; cold-start correctness: **3/3**.
- Market-only is an **external reference**, not an automatic promotion candidate.
- Fixed 40/60 is the **unchanged provisional primary**; adaptive v1.0 was **retired after GW15** and its 80-match evaluation remains historical evidence only.
- Never treat this small gameweek as proof of ≥56% accuracy or a causal effect.

## Prospective equal-fixture cumulative performance

| Window | Method | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---|---:|---:|---:|---:|
| GW6-GW18 | Model 2 | 60/130 | 46.2% | 1.078332 | 0.650410 |
| GW6-GW18 | Market-only | 66/130 | 50.8% | 1.011369 | 0.606311 |
| GW6-GW18 | Fixed 40/60 | 65/130 | 50.0% | 1.031970 | 0.619591 |
| GW8-GW18 | Model 2 | 52/110 | 47.3% | 1.081308 | 0.650669 |
| GW8-GW18 | Market-only | 55/110 | 50.0% | 1.034429 | 0.622872 |
| GW8-GW18 | Fixed 40/60 | 54/110 | 49.1% | 1.047723 | 0.630159 |
| GW8-GW15 (retired) | Adaptive | 36/80 | 45.0% | 1.092897 | 0.660396 |

## Audit links and governance

- [Original frozen 10-gameweek results](../../data/live/results/2026_27_gw18_results.csv)
- [Source-by-source independent check](../../reports/gw18_independent_results_manifest.json)
- [Three-method fixture-level scoring](../../data/live/evaluations/2026_27_gw18_four_way_fixture_scores.csv)
- [Three-method gameweek summary](../../data/live/evaluations/2026_27_gw18_four_way_summary.csv)
- [Cumulative same-fixture scoring](../../data/live/evaluations/2026_27_gw06_gw18_comparable_fixture_scores.csv)
- [Season performance tracker](../../data/live/evaluations/2026_27_season_performance.csv)

## Fixture review

Each percentage is the probability assigned to the actual outcome.

| Fixture | Score | Model 2 | Market | Fixed 40/60 |
|---|---|---:|---:|---:|
| Hull City v Leeds | 0-5 | 61.1% | 52.8% | 56.1% |
| Tottenham v Brighton | 1-1 | 25.3% | 27.7% | 26.8% |
| Everton v Man City | 0-0 | 23.2% | 22.1% | 22.6% |
| Coventry City v Brentford | 1-3 | 54.6% | 54.1% | 54.3% |
| Crystal Palace v Bournemouth | 0-2 | 50.8% | 47.4% | 48.8% |
| Fulham v Arsenal | 1-2 | 62.7% | 63.9% | 63.4% |
| Man United v Sunderland | 2-0 | 38.5% | 60.5% | 51.7% |
| Newcastle v Nott'm Forest | 2-2 | 25.0% | 27.0% | 26.2% |
| Aston Villa v Liverpool | 2-5 | 28.9% | 38.2% | 34.5% |
| Ipswich v Chelsea | 0-4 | 50.2% | 58.8% | 55.4% |

## Decision

Liverpool’s 5–2 win at Aston Villa accounted for the market’s extra correct pick. The market narrowly favoured Liverpool at 38.2% against Villa at 37.2%. The blend favoured Villa at 40.9%. All three methods missed all three draws.

Keep fixed 40/60 as provisional primary. It leads Model 2 by five correct calls across 130 fixtures and improves both probability scores. Market-only leads the blend by one and has lower log loss and Brier scores. The blend remains below the 56% target. Keep Model 2 as benchmark and market-only as external comparator without changing weights.

## H10 coverage

The [evidence archive](https://github.com/dhandan/football-copilot/tree/cee53111460901c330b02b0ed1a7cf10c5cf7daf/reports/h10/gw18) contains the claim and ten opening records. Four fixtures qualified (172, 173, 176 and 179). No closing captures were archived, so there are zero matched pairs and no H10 effect estimate. No backfill.
