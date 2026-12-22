# 2026/27 GW16 — official post-match retrospective

All ten final scores matched FPL, Football-Data and open-matchday (fixturedl). ESPN returned HTTP 400. The release scripts ran locally with downloaded source responses.
This document is separate from the immutable [pre-match journal](GW16.md).

## Three active prospective methods, same ten matches

| Method / governance role | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---:|---:|---:|---:|
| Model 2 benchmark | 6/10 | 60.0% | 0.848003 | 0.488540 |
| Market-only external | 6/10 | 60.0% | 0.863859 | 0.508527 |
| Fixed 40/60 provisional primary | 6/10 | 60.0% | 0.855243 | 0.498440 |

- Actual draws: **2/10**; Model2 argmax draw selections: **0/10**.
- Model2 modal exact-score hits: **1/10**; cold-start correctness: **2/3**.
- Market-only serves as the external comparator.
- Fixed 40/60 is the **unchanged provisional primary**; adaptive v1.0 was **retired after GW15** and its 80-match evaluation remains historical evidence only.
- The historical accuracy target uses a separate 1,100-match sample.

## Prospective equal-fixture cumulative performance

| Window | Method | Correct | Accuracy | Log Loss | Multiclass Brier |
|---|---|---:|---:|---:|---:|
| GW6-GW16 | Model 2 | 49/110 | 44.5% | 1.090694 | 0.658307 |
| GW6-GW16 | Market-only | 53/110 | 48.2% | 1.021814 | 0.613173 |
| GW6-GW16 | Fixed 40/60 | 53/110 | 48.2% | 1.042858 | 0.626671 |
| GW8-GW16 | Model 2 | 41/90 | 45.6% | 1.097078 | 0.660380 |
| GW8-GW16 | Market-only | 42/90 | 46.7% | 1.052319 | 0.634939 |
| GW8-GW16 | Fixed 40/60 | 42/90 | 46.7% | 1.064531 | 0.641161 |
| GW8-GW15 (retired) | Adaptive | 36/80 | 45.0% | 1.092897 | 0.660396 |

## Audit links and governance

- [Ten verified GW16 results](../../data/live/results/2026_27_gw16_results.csv)
- [Source-by-source independent check](../../reports/gw16_independent_results_manifest.json)
- [Three-method fixture-level scoring](../../data/live/evaluations/2026_27_gw16_four_way_fixture_scores.csv)
- [Three-method gameweek summary](../../data/live/evaluations/2026_27_gw16_four_way_summary.csv)
- [Cumulative same-fixture scoring](../../data/live/evaluations/2026_27_gw06_gw16_comparable_fixture_scores.csv)
- [Season performance tracker](../../data/live/evaluations/2026_27_season_performance.csv)

## Fixture review

All three approaches selected the home side. The probabilities below refer to the outcome that actually happened. Higher probabilities give lower Log Loss.

| Fixture | Score | Pick correct | Model 2 | Fixed 40/60 | Market |
|---|---|---|---:|---:|---:|
| Brentford vs Newcastle | 1-4 | No | 23.9% | 25.3% | 26.3% |
| Bournemouth vs Coventry City | 1-1 | No | 22.7% | 20.5% | 19.1% |
| Leeds vs Fulham | 3-0 | Yes | 55.3% | 53.7% | 52.6% |
| Man City vs Hull City | 2-1 | Yes | 70.1% | 73.7% | 76.1% |
| Liverpool vs Tottenham | 2-1 | Yes | 48.3% | 50.0% | 51.2% |
| Brighton vs Ipswich | 4-0 | Yes | 70.9% | 71.7% | 72.2% |
| Nott'm Forest vs Everton | 2-1 | Yes | 40.8% | 42.8% | 44.1% |
| Sunderland vs Crystal Palace | 2-2 | No | 24.3% | 26.8% | 28.4% |
| Arsenal vs Man United | 3-2 | Yes | 78.4% | 72.9% | 69.2% |
| Chelsea vs Aston Villa | 0-2 | No | 37.1% | 31.4% | 27.5% |

## What changed and the GW17 decision

The market gave the eventual outcome more probability than Model 2 on six fixtures. Model 2's gains on the other four outweighed those losses, especially Villa's win at Chelsea. Excluding that match as a sensitivity check reverses the Log Loss ranking (market 0.8165, fixed 0.8215, Model 2 0.8322). The official scores include all ten.

Model 2 won all three selections at 60% confidence or higher. The other approaches got three of four, adding Bournemouth, who drew 1–1 with Coventry. This was the only correct exact score among six modal 1–1 forecasts. All methods got two of three promoted-team fixtures right.

Across GW6–16 the blend and market agreed on 104 of 110 picks. On the six disagreements each got two right. The blend improved on market Log Loss in four of eleven weeks. It assigned 26.22 expected draws across 110 matches against 31 observed, including 2.22 versus two this week. Draws never ranked first.

Retain the provisional 40/60 primary, Model 2 benchmark and external market comparator for GW17. Keep adaptive retired, H03 closed and H07 observational. Record paired probability losses and the largest single-fixture contribution each week, alongside the full sample. Track draw probability separately from top picks. Avoid tuning weights on these results.
