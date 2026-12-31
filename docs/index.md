# Football Copilot

<!-- GW19-FREEZE-RELEASE -->
## GW19 official pre-match release

[Frozen GW19 journal](gameweeks/GW19.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

<!-- GW18-CUMULATIVE-RELEASE -->
## GW18 official post-match release

[Full source-audited GW18 retrospective](gameweeks/GW18_POSTMATCH.md), [same-fixture cumulative scoring](../data/live/evaluations/2026_27_gw06_gw18_comparable_summary.csv). Both independent sources matched all ten results. Fixed 40/60 and Model 2 scored 6/10 each, against 7/10 for market-only. Over 130 fixtures the blend scored 65, Model 2 scored 60 and the market scored 66. Keep the provisional blend unchanged and retain the market as the external comparator. The historical 1,100 OOT cohort is separate.

<!-- GW18-FREEZE-RELEASE -->
## GW18 official pre-match release

[Frozen GW18 journal](gameweeks/GW18.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

<!-- GW17-CUMULATIVE-RELEASE -->
## GW17 official post-match release

[Full source-audited GW17 retrospective](gameweeks/GW17_POSTMATCH.md), [same-fixture cumulative scoring](../data/live/evaluations/2026_27_gw06_gw17_comparable_summary.csv). All ten results reconciled. Fixed 40/60 and market-only scored 6/10, Model 2 scored 5/10. Across 120 fixtures the blend and market both scored 59, with lower Log Loss and Brier for the market. Retain the provisional blend unchanged. The historical 1,100 OOT cohort is separate.

<!-- GW17-FREEZE-RELEASE -->
## GW17 official pre-match release

[Frozen GW17 journal](gameweeks/GW17.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. Results are in the retrospective above.

<!-- GW16-CUMULATIVE-RELEASE -->
## GW16 official post-match release

[Full source-audited GW16 retrospective](gameweeks/GW16_POSTMATCH.md), [same-fixture cumulative scoring](../data/live/evaluations/2026_27_gw06_gw16_comparable_summary.csv). All ten results reconciled. All three methods scored 6/10. Model 2 led on weekly Log Loss and Brier. The market leads on both measures over 110 matches. The historical 1,100 OOT cohort is separate.

<!-- GW16-FREEZE-RELEASE -->
## GW16 official pre-match release

[Frozen GW16 journal](gameweeks/GW16.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

## GW16 model governance: retire adaptive v1.0

[Registered decision and full paired GW8–GW15 evidence](model_governance/ADAPTIVE_V1_RETIREMENT_2026-12-15.md). Adaptive made no different argmax 1X2 selection on 80/80 fixtures and scored slightly worse LL/Brier than fixed 40/60; it is retired from new releases, without modifying the archived 80-match experiment. The three remaining GW16+ approaches are Model2 benchmark, fixed 40/60 provisional primary and market-only external reference. The original frozen outcomes and weights remain intact.


## Reusable official five-stage gameweek release

[Single parameterised lifecycle and failure/retry rules](gameweeks/UNIFIED_RELEASE.md) · [controlled GitHub release workflow](../.github/workflows/gameweek-official-release.yml). Implemented source capture, ten-result FPL audit, independent two-publisher check, four-model scoring and append-only cumulative cohort. **Operational verification remains outstanding:** the live GW15 second-source check did not have all 10 confirmations; no independent verification was fabricated, and no GW16 official freeze has yet run. [Issue #8](https://github.com/dhandan/football-copilot/issues/8) stays open.


**New decision-level diagnostic:** The [GW15 paired decision-value analysis](gameweeks/GW15.md#new-analysis--incremental-decision-value-not-another-accuracy-table) shows that fixed 40/60 only changes the market's highest-probability outcome **6/100** times (net **zero** extra correct outcomes), changes Model2 **9/100** times (net **+4** correct), and adaptive changes fixed **0/80** times (zero added 1X2 discrimination). [Adaptive v1.0 formal retain/retire review](https://github.com/dhandan/football-copilot/issues/41) is recommended before another shadow release; do not start new tuning. [Automated paired evidence regression](../tests/test_gw15_incremental_value.py).

## GW15 independently verified retrospective — Tuesday 15 December 2026

[**GW15 full ten-result, ten-fixture four-way retrospective and exact frozen model picks**](gameweeks/GW15.md), backed by original [FPL official full-time results](../data/live/results/2026_27_gw15_results.csv), [two published scoreboards plus Football-Data](../reports/gw15_independent_results_manifest.json) and [successful immutable postmatch run](https://github.com/dhandan/football-copilot/actions/runs/49505618635). All ten fixtures, original frozen FPL IDs, dates/times, home/away scores and independent sources reconcile; **0/10 fixture kickoff changes**. All approaches **5/10** GW15 accuracy, **3 actual draws, zero predicted draw classes**, **0/10** Model2 exact scores, **2/3** cold-start 1X2 correct. Model2 best weekly probability quality (LL **1.025711**, Brier **0.608470**), market-only still best **cumulative** Log Loss/Brier.

**GW6–GW15 100 comparable fixtures:** Model2 **43/100 (43%)**, fixed 40/60 provisional primary **47/100 (47%)**, market-only **47/100 (47%)** solely external comparator; cumulative LL/Brier **1.114963/0.675284** vs **1.061620/0.639494** vs **1.037610/0.623638**. Adaptive v1.0 only **GW8–GW15 36/80 (45%)**, LL **1.092897**, Brier **0.660396**; other 80-match approaches market and fixed also **36/80**, no incremental adaptive gain. Source-verified [GW15 four-way summary](../data/live/evaluations/2026_27_gw15_four_way_summary.csv) · [380 cumulative audit rows and 100/80 matched summary](../data/live/evaluations/2026_27_gw06_gw15_comparable_summary.csv) · [15-week season tracker](../data/live/evaluations/2026_27_season_performance.csv). **No model promotion, tuning or market-only candidate suggestion.** V2 source freshness advances to GW15, and hardcoded GW14 UI/benchmark tests were corrected. Next operational milestone is a reusable parameterised pre/post gameweek pipeline.


## GW15 official pre-match predictions frozen — Friday 11 December 2026

[**Full GW15 journal, all ten four-model picks and probabilities**](gameweeks/GW15.md): model and UK bookmaker snapshot captured **Fri 11 Dec 09:45:59–09:46:00 GMT**, **29.23 hours before first kick-off** on **Sat 12 Dec 15:00 GMT**, **10/10 T−24 eligible**. The FPL source lists exactly ten same-round fixtures, independently crosschecked against [the GW15 fixture calendar](https://www.premierleaguefixtures.net/seasons/2026-27/matchweek/15). **20–21 UK bookmakers per match** supplied one live pre-match market snapshot; not guaranteed opening prices.

Versions unchanged: Model 2 benchmark, fixed **40% Model 2 + 60% market** provisional primary, adaptive v1.0 shadow challenger and market-only **external comparator only**. The models agree 10/10 on directional 1X2 picks; none chooses a draw. Model 2 modal exact score is 1–1 on 8/10 (not 1X2 picks), with three cold-start fixtures. [Official immutable GW15 release workflow](https://github.com/dhandan/football-copilot/actions/runs/48756884887) passed and committed all 10 forecast rows, live odds, FPL source snapshot and journal, without any GW15 outcome access. The first attempt's old dry-run reference failed **before official writes**, logged in the journal. **Post-GW15 scoring pending** final ten results; no retrospective claims yet.


## GW14 independently corroborated post-match completion — 7 December 2026

- [Full GW14 retrospective and every frozen model pick against all ten final results](gameweeks/GW14.md). FPL completed **10/10** matches; final scores match two separately published full-round scoreboards ([RTÉ](https://www.rte.ie/sport/results/soccer/premier-league/36781/results/?page=1), [All Football](https://m.dongqiudi.com/en/round/27502-14)), archived with [external verification provenance](../reports/gw14_independent_results_manifest.json). **0/10** of the fixtures were available from the Football-Data E0 CSV at validation. GW14 original kickoff rescheduling: Man United–Coventry, **15:00 → 16:35 GMT**, original immutable forecast still genuinely pre-match.
- **GW14 accuracy (ten same fixtures):** Model 2 **1/10**, market-only **2/10**, fixed 40/60 **2/10**, adaptive v1.0 **2/10**. Market-only best probability quality, Log Loss **1.25228**, Brier **0.76452**. Five actual draws, no modal 1X2 draw selections. Two correct Model 2 modal exact 1–1 scorelines do not count as 1X2 success.
- **GW6–GW14 (90 comparable fixtures):** Model 2 **38/90 (42.22%)**, market-only **42/90 (46.67%)**, fixed **42/90 (46.67%)**; all **26/90 actual draws** missed as argmax selections. Adaptive GW8–GW14 **31/70 (44.29%)** with a *different eligible denominator*. [GW14 scorecard](../data/live/evaluations/2026_27_gw14_four_way_summary.csv) · [90/70 cumulative evidence](../data/live/evaluations/2026_27_gw06_gw14_comparable_summary.csv) · [14-week season performance](../data/live/evaluations/2026_27_season_performance.csv).
- [Successful source-verified GW14 scoring, 340-row cumulative audit, and GW11–GW14 tests](https://github.com/dhandan/football-copilot/actions/runs/47884076463). Unchanged Model 2 and 40/60, adaptive shadow only. Market-only stays **external benchmark**; no promotion or new challenger. V2 conversational reliability remains discretionary development priority.


## GW14 official pre-match freeze — 4 December 2026

- [GW14 full model-by-model predictions, complete fixed 40/60 H/D/A vectors and source integrity](gameweeks/GW14.md): **10/10 genuine pre-kickoff fixtures**, capture **4 Dec 09:53 GMT**, first kickoff **Chelsea–Liverpool 5 Dec 12:30 GMT** (minimum lead **26.61h**), **10/10 at T−24**, live UK odds **19–20 bookmakers per game**. [Successful official GitHub Actions release](https://github.com/dhandan/football-copilot/actions/runs/47310633162).
- [Official Model 2 freeze](../data/live/predictions/2026_27_gw14_predictions.csv) · [fixed 40/60 provisional primary freeze](../data/live/challenger_predictions/2026_27_gw14_market_shadow_predictions.csv) · [adaptive v1.0 shadow-only freeze](../data/live/challenger_predictions/2026_27_gw14_adaptive_confidence_v1.csv). **Market-only is strictly an external comparison benchmark.** No model or weight changes.
- The H03 [final diagnostic](../reports/h03_final_draw_diagnostic/REPORT.md) ruled out further same-information draw tuning. Focus product development on deterministic factual V2 analytics, conversation routing, comparisons, follow-ups and presentation rather than further speculative enrichment; continue mandatory weekly forecast evaluation.
- **GW14 results are pending;** after all ten games, verify independent sources and score all four unchanged forecasts on the same fixtures; extend primary GW6–GW14 to 90 fixtures and adaptive GW8–GW14 to 70. [Lifecycle checklist issue #30](https://github.com/dhandan/football-copilot/issues/30).


## H03 draw investigation — final evidence checkpoint (4 December 2026)

The [final read-only H03 source-led report](../reports/h03_final_draw_diagnostic/REPORT.md) analysed the original **1,100-match historical development** dataset separately from **80 genuinely frozen GW6–GW13 fixtures**. Fixed 40/60 expected **254.3 versus 268 historical draws**, and **19.2 versus 21 prospective draws**: probability estimates are not zero despite **zero top-class draw selections**. Draw discrimination is weak: fixed draw AUC **0.543 historical** and **0.591 prospective** (exploratory CI **0.452–0.731**). Prospective market-only leads fixed 40/60 on both Log Loss and Brier; no evidence justifies another draw multiplier or same-feature challenger. **NO-GO for H03 v2 with existing inputs; proceed only on new point-in-time information**. [Machine-readable metrics](../reports/h03_final_draw_diagnostic/summary.json) · [calibration bands](../reports/h03_final_draw_diagnostic/calibration_bands.csv) · [unchanged baseline rules](experiments/H03_DRAW_DISCRIMINATION.md).


## Latest checkpoint: GW13 scored and independently verified (4 December 2026)

- [GW13 full post-match evaluation](gameweeks/GW13.md): FPL 10/10 final results, **9/10 exact Football-Data matches**, and **one separately sourced Tottenham–Fulham 1–1** from the published Sky Sports report (the external CSV lagged). **All four original frozen approaches 6/10 (60%)**; market-only led GW13 Log Loss **0.92934** and Brier **0.54950**, with **four actual draws, zero predicted draws**.
- [GW13 results](../data/live/results/2026_27_gw13_results.csv) · [four-way scored fixtures](../data/live/evaluations/2026_27_gw13_four_way_fixture_scores.csv) · [GW13 metrics](../data/live/evaluations/2026_27_gw13_four_way_summary.csv) · [successful independent verification/evaluation workflow](https://github.com/dhandan/football-copilot/actions/runs/47303825495).
- **Exact GW6–GW13 80-fixture prospective comparison:** market-only **40/80 (50.00%)**, fixed 40/60 **40/80 (50.00%)**, Model 2 **37/80 (46.25%)**. Market-only leads both proper scoring metrics, so no evidence fixed 40/60 adds value over market-only. [Cumulative report](../data/live/evaluations/2026_27_gw06_gw13_comparable_summary.csv); adaptive eligible only GW8–GW13 (**29/60 = 48.33%**).
- **Decision:** no post-hoc model or weights changes; fixed 40/60 stays provisional for continuity pending preregistered governance. [Season tracker](../data/live/evaluations/2026_27_season_performance.csv) includes GW13, and the completed app evaluation is archived. Continue draw discrimination, independent event data feasibility and V2 conversational reliability.


## Latest checkpoint: GW13 official pre-match freeze (1 December 2026)

- [GW13 frozen four-way pre-match predictions and full 40/60 probabilities](gameweeks/GW13.md): 10/10 fixtures, archived at **09:09 GMT Tuesday 1 December** with **10.85 hours' lead** before the opening Coventry City–Ipswich fixture at 20:00. **9/10** met T−24; user explicitly waived that *timing target only*. All forecast/odds data were captured ahead of kickoff; no results used.
- [Model 2 benchmark](../data/live/predictions/2026_27_gw13_predictions.csv) · [fixed 40/60 provisional primary](../data/live/challenger_predictions/2026_27_gw13_market_shadow_predictions.csv) · [adaptive unpromoted challenger](../data/live/challenger_predictions/2026_27_gw13_adaptive_confidence_v1.csv) · [original live UK market source](../data/live/market/2026_27_gw13_opening_market_official_20261201_090905.csv). All 10 matching fixtures, **18–19 bookmakers**, authentic timestamps and preregistered vectors validated through [successful GW13 freeze](https://github.com/dhandan/football-copilot/actions/runs/46613510466).
- **New diagnostics:** 0/10 selected draws despite 8/10 Model 2 modal scorelines being 1–1; two promoted-team cold starts. These are descriptive and require prospective scoring, not a fresh draw multiplier. No model versions or 40/60 weights changed.
- **Post-match pending:** 10/10 independently verified outcomes, GW13 four-way Log Loss/Brier, draw/goal/cold-start/confidence analysis and an 80-fixture cumulative GW6–GW13 comparison; do not call the week completed before these exist. [GW13 issue #26](https://github.com/dhandan/football-copilot/issues/26). GitHub Projects v2 card field access remains unverified.


## Latest checkpoint: GW12 fully evaluated (30 November 2026)

- [GW12 full post-match retrospective](gameweeks/GW12.md): all 10 final scores independently matched FPL to Football-Data, four immutable approaches scored, and the original 27 November 10:29 GMT pre-kickoff forecasts retained unchanged. **GW12 1X2: all four 4/10 (40%)**. Fixed 40/60 led GW12 Log Loss (1.14364), Model 2 led Brier (0.69678). All missed three draws; one correct Model 2 modal exact score out of ten.
- [GW12 results](../data/live/results/2026_27_gw12_results.csv) · [40 four-way fixture scores](../data/live/evaluations/2026_27_gw12_four_way_fixture_scores.csv) · [four-way summary](../data/live/evaluations/2026_27_gw12_four_way_summary.csv) · [independent verification run](https://github.com/dhandan/football-copilot/actions/runs/46518372775).
- **Exact GW6–GW12 same-fixture prospective comparison (70 games):** fixed 40/60 **34/70 (48.57%)**, market-only **34/70 (48.57%)**, Model 2 **31/70 (44.29%)**. Market-only has **better Log Loss and multiclass Brier** than fixed 40/60; the blend's operational status remains **provisional**, not statistically promoted. [Rebuilt exact cumulative scorecard](../data/live/evaluations/2026_27_gw06_gw12_comparable_summary.csv); adaptive comparison is **GW8–GW12 only (50 fixtures)**, where all four got 23/50.
- [Season performance tracker](../data/live/evaluations/2026_27_season_performance.csv) now covers GW1–GW12, repairing the omitted GW11 and GW12 model rows without inventing missing historical baseline metrics.
- **Sprint decision:** Keep frozen fixed 40/60 provisional primary, maintain market-only comparator, do not promote adaptive or repeat failed H03 draw adjustments. Historical 1,100-match target still 594 → 616. [GW12 tracker issue #24](https://github.com/dhandan/football-copilot/issues/24). Actual GitHub Projects v2 field movement remains permission-blocked and unverified.
- **Pre-match exception retained:** GW12 was frozen before kickoff but the first fixture had only 9.51 hours' lead, waived by the user; 9/10 met T−24. This late Friday Odds API snapshot is not assumed identical to historical opening odds.


## Product roadmap rebalanced (23 October 2026)

**Original purpose:** Build real AI and analytics engineering capability through a working Football Copilot application. The prediction model remains valuable but is no longer the sole focus. All new work must meet a **£0 ongoing cost** constraint, reusing local Qwen/Ollama, Streamlit, DuckDB and open-source code.

1. **V2 [AI agent orchestration and offline evaluation, #11](https://github.com/dhandan/football-copilot/issues/11): primary near-term development.** Start from existing deterministic routing and tools. Deliver a meaningful multi-tool question, bounded orchestration, grounded responses and lightweight tests. Do not introduce LangGraph merely for appearances.
2. **V3 [Portable local runtime and interchangeable LLM configuration, #12](https://github.com/dhandan/football-copilot/issues/12): next, after V2 MVP.** Lightweight reproducibility and Docker where useful. Existing [private £0 on-demand cloud plan, #9](https://github.com/dhandan/football-copilot/issues/9) now supersedes the former public-live-demo scope; private authentication and quota gates are required before cloud inference.
3. **Weekly model optimisation:** GW freeze, compare champion/challenger against identical final results, make a weekly keep/improve/release decision. No repeated rejected experiments, no forced releases or extended hold. GW8 40/60 and adaptive forecasts remain immutable.
4. **V4 FPL Copilot: parked.** No active development or new ticket.

**P0 ongoing model accuracy research (from 9 November 2026):** Independently research credible, zero-cost, point-in-time-safe ways to improve full-coverage Premier League 1X2 accuracy by at least **+2.00 percentage points** versus the fixed 40/60 historical baseline (**594/1,100 = 54.00%; require ≥616/1,100 = 56.00%**). This is a high-priority parallel research track, **not permission to repeat failed model sweeps**. Bring forward an approach only after independent source validation, a bounded empirical screen, a documented **GO/NO-GO assessment**, calibration and season-level evidence. No selected-fixture thresholds, changing denominators, data leakage, unverified uplift or unqualified promise of success. The repeatedly studied historical cohort is not untouched validation; retain production and 2026/27 frozen forecasts. See [P0 research objective #15](https://github.com/dhandan/football-copilot/issues/15).  An independent weekly research watch has been scheduled.

**Side-project operating principle:** One AI engineering build task at a time; weekly prediction evaluation alongside it. Prefer short practical increments, no admin-heavy ceremonies, no paid APIs or hosting.

## Earlier checkpoint: GW10 evaluated, four-way prospective review (9 November 2026)

- [GW10 full retrospective](gameweeks/GW10.md): independently cross-verified 10/10 final scores after FPL provider-status failure; original frozen predictions and market snapshots remain unchanged.
- **GW10 four-way matched 10 fixtures:** Model 2 **6/10** (Log Loss **0.9732**, Brier **0.5702**); market-only **5/10** (**0.9389**, **0.5508**); fixed 40/60 **6/10** (**0.9488**, **0.5566**); adaptive **6/10** (**0.9520**, **0.5591**). Market-only led probability metrics, not 1X2 accuracy. [Four-way scorecard](../data/live/evaluations/2026_27_gw10_four_way_summary.csv) · [fixture scores](../data/live/evaluations/2026_27_gw10_four_way_fixture_scores.csv).
- **Prospective GW6–GW10, 50 same fixtures:** fixed 40/60 **25/50**, LL **1.00892**, Brier **0.60468**; Model 2 **22/50**, LL **1.08684**, Brier **0.66017**. Evidence remains provisional, not formal model promotion; adaptive has a shorter series.
- **Remaining exceptions:** GW10 externally verified result CSV is expressly **not FPL API ingestion**; historical-frequency baseline source not tracked, so GW10 baseline fields left blank; local Python test/evaluator runtime parity, actual project-board statuses and Streamlit role switching remain unverified. See GW10 journal and [operating audit #8](https://github.com/dhandan/football-copilot/issues/8).

## 2026/27 Premier League Live Prediction Experiment

Football Copilot is an AI-powered football analytics and prediction project built to explore how historical match data, statistical modelling and conversational AI can be combined into an interactive football analytics application.

For the 2026/27 Premier League season, Football Copilot is being run as a **prospective live modelling experiment**.

Predictions are generated and frozen before each Gameweek. Once the matches have been completed, the predictions are evaluated against the actual results and performance is tracked throughout the season.

The purpose is not simply to publish predictions. It is to understand where the model performs well, where it fails, and how the modelling approach can be improved using evidence from genuinely unseen matches.

---

### GW7 retrospective and GW8 direction (20 October 2026)

[GW07 completed retrospective](gameweeks/GW07.md): Across 20 prospective GW6–GW7 fixtures, frozen Model 2 recorded **8/20 (40%) accuracy, 1.0621 Log Loss and 0.6490 multiclass Brier**. The unchanged 40% Model 2 / 60% market challenger recorded **11/20 (55%), 0.9453 and 0.5615**, respectively. It performed better on all three measures in both gameweeks. This is promising but exploratory evidence with a small sample.

**GW8 decision (updated 23 October):** Use the unchanged 40/60 blend as the **provisional primary-release candidate and optimisation baseline**, retaining frozen Model 2 as the benchmark. **Operational promotion remains pending** the explicit governance exception and validated configuration/fallback, not a mandatory three-Gameweek hold. Every week: **diagnose → experiment → validate → release or reject → measure**. Start with existing H07 player intelligence; pursue H03/H04 diagnostics and H05/H06 tracking without new issues. A new version may ship for the next Gameweek only when its pre-scored historical and technical checks pass; otherwise retain the verified baseline. No retrospective changes. [Weekly rapid optimisation policy](accelerated-experimentation.md).

### H07 closure and existing backlog focus (23 October 2026)

[H07 research](experiments/H07_PLAYER_INTELLIGENCE.md) is **closed/parked**: tested player-feature variants did not establish deployable improvement; historical lagged-absence coverage does not on its own establish predictive benefit or point-in-time safety. Do not rerun failed variants. Next, use existing [H05 issue #6](https://github.com/dhandan/football-copilot/issues/6) for a bounded diagnostic of where the provisional 40/60 champion is weak, without repeating the rejected Model 6D override. H01/H02 are recurring validation/integrity controls, while H03/H04/H06 remain low-effort monitoring only. The objective is to improve the deployed champion, not expand the experiment backlog.

### GW8 adaptive market-confidence challenger (23 October 2026)

**Official GW8 freeze:** All ten forecasts captured on 23 October 2026 before kickoff. [Model 2 benchmark](../data/live/predictions/2026_27_gw08_predictions.csv), [40/60 provisional champion](../data/live/challenger_predictions/2026_27_gw08_market_shadow_predictions.csv) and [official bookmaker market](../data/live/market/2026_27_gw08_opening_market_official_20261023_090651.csv) remain immutable. Ipswich vs Nottingham Forest was captured ~9.89 hours before kickoff, short of the preferred T-24h target.

**New registered challenger:** [AdaptiveMarketConfidence_v1.0](../data/live/challenger_predictions/2026_27_gw08_adaptive_confidence_v1.json), with [10/10 pre-match predictions](../data/live/challenger_predictions/2026_27_gw08_adaptive_confidence_v1.csv), committed in [`1bdf191`](https://github.com/dhandan/football-copilot/commit/1bdf191). Market weight = clip(0.60 − 0.60 × (largest market H/D/A probability − 0.50), 0.20, 0.90). GW1–GW5 selected the −0.6 slope. On GW6–GW7 (20 already observed matches), accuracy tied at 55%; adaptive Log Loss 0.9436 versus 40/60's 0.9453, Brier 0.5604 versus 0.5615. These are **very small exploratory improvements** with a short post-selection sample, not confirmatory superiority. All ten adaptive GW8 winning picks match the 40/60 picks. After GW8, compare paired Log Loss, multiclass Brier and accuracy on identical fixtures, with probability-level diagnostics and uncertainty. Do not overwrite or retrospectively change any forecast, nor automatically promote the challenger.

### GW6 first prospective challenger result (13 October 2026)

[GW06 full retrospective](gameweeks/GW06.md): **Model 2 3/10, Log Loss 1.1747, Brier 0.7308** versus frozen **40/60 shadow 4/10, Log Loss 1.0745, Brier 0.6552** on the same ten completed fixtures. The blend improved both probability metrics on 8/10 fixtures; only 1X2 classification switch was Chelsea vs Bournemouth. Both picked zero draws (three actual). Model 2 remains champion; shadow validation continues under the [accelerated experimentation policy](accelerated-experimentation.md). [Results/evaluation evidence commit](https://github.com/dhandan/football-copilot/commit/dfcc5197a7b890f56a63abc99b568c0b11279698). GW1–GW5 results were blend-selection data, not independent prospective evidence.

## Gameweek journal and operating checklist

- [GW11: official 20 November pre-match freeze, all four model predictions and comparisons; results pending](gameweeks/GW11.md)
- [GW10: completed four-way evaluation and retrospective](gameweeks/GW10.md)
- [Mandatory Gameweek release and sprint checklist](gameweeks/OPERATING_CHECKLIST.md)
- [GW09: official pre-match freeze and evaluation pending](gameweeks/GW09.md)
- [GW08: completed post-match evaluation and GW9 decision](gameweeks/GW08.md)
- [GW07: completed post-match evaluation and GW8 decisions](gameweeks/GW07.md)
- [GW06: completed first prospective challenger evaluation](gameweeks/GW06.md)
- [GW05: completed five-Gameweek checkpoint](gameweeks/GW05.md)
- [GW04](gameweeks/GW04.md)
- [GW03](gameweeks/GW03.md)
- [GW02](gameweeks/GW02.md)
- [GW01](gameweeks/GW01.md)

GW6 and GW7 results have been evaluated and their retrospectives recorded. GW1–GW5 model/market blend comparisons were development evidence; GW6 onward is prospective shadow validation. The agreed GW8 direction is to advance the unchanged 40/60 blend as a provisional champion candidate, subject to the existing promotion-governance check before any operational switch.

---

## 2026/27 Live Prediction Journal

### Gameweek 2

**Status: Complete**

The second prospective test of Football Copilot Model 2 produced the same 1X2 accuracy as GW1.

**GW2 performance**

| Metric | Result |
|---|---:|
| Matches | 10 |
| Correct 1X2 outcomes | 5 |
| 1X2 accuracy | 50.0% |
| Exact scores | 2 |
| Log Loss | 1.0615 |
| Brier Score | 0.6378 |
| Home goals MAE | 1.213 |
| Away goals MAE | 0.817 |
| Total goals MAE | 1.876 |

Model 2 outperformed all three simple baselines during GW2.

| Approach | Accuracy | Log Loss | Brier Score |
|---|---:|---:|---:|
| Model 2 | **50.0%** | **1.0615** | **0.6378** |
| Always Home | 30.0% | — | — |
| Historical Majority Class | 30.0% | — | — |
| Historical Outcome Frequency | 30.0% | 1.1311 | 0.6903 |

The scoreline diagnostic remained notable. Eight of the ten fixtures again had 1-1 as their most likely individual scoreline. Two actually finished 1-1.

Model 2 made no 1X2 draw predictions, while three GW2 matches finished as draws.

**[View the completed Gameweek 2 analysis](gameweeks/GW02.md)**

---

### Gameweek 1

**Status: Complete**

Gameweek 1 was the first prospective test of Football Copilot Model 2.

| Metric | Result |
|---|---:|
| Matches | 10 |
| Correct 1X2 outcomes | 5 |
| 1X2 accuracy | 50.0% |
| Exact scores | 0 |
| Log Loss | 1.0212 |
| Brier Score | 0.6109 |

GW1 contained seven home victories, resulting in the simple home-based baselines outperforming Model 2 during that Gameweek.

| Approach | Accuracy | Log Loss | Brier Score |
|---|---:|---:|---:|
| Model 2 | 50.0% | 1.0212 | 0.6109 |
| Always Home | 70.0% | — | — |
| Historical Majority Class | 70.0% | — | — |
| Historical Outcome Frequency | 70.0% | 0.9435 | 0.5604 |

**[View the completed Gameweek 1 analysis](gameweeks/GW01.md)**

---

## Season performance

After two completed Gameweeks, Football Copilot has now been tested prospectively against 20 previously unseen Premier League fixtures.

| Metric | GW1 | GW2 | Cumulative |
|---|---:|---:|---:|
| Matches | 10 | 10 | **20** |
| Correct outcomes | 5 | 5 | **10** |
| 1X2 accuracy | 50.0% | 50.0% | **50.0%** |
| Log Loss | 1.0212 | 1.0615 | **1.0414** |
| Brier Score | 0.6109 | 0.6378 | **0.6243** |
| Exact scores | 0 | 2 | **2** |
| Predicted draws | 0 | 0 | **0** |
| Actual draws | 1 | 3 | **4** |
| Modal 1-1 predictions | 8 | 8 | **16** |
| Actual 1-1 results | 0 | 2 | **2** |

Twenty matches remain a small sample, so these results should not be treated as a definitive assessment of the model.

The purpose of the live experiment is to build this evidence base progressively across the season.

---

## What the live experiment is monitoring

Five hypotheses are currently being tracked.

### 1. xG compression

The model may be producing expected-goal estimates that are too tightly concentrated around similar values.

This could reduce its ability to represent the difference between closely matched fixtures and games where one team should have a substantial advantage.

### 2. 1-1 scoreline concentration

This is currently the strongest live diagnostic.

Across GW1 and GW2:

- **16 of 20 predictions (80%)** had 1-1 as the most likely individual scoreline.
- **2 of 20 actual matches (10%)** finished 1-1.

Importantly, the most likely individual scoreline and the predicted 1X2 outcome are different calculations.

The 1X2 probabilities aggregate all possible home-win, draw and away-win scorelines. Therefore, 1-1 can be the highest-probability individual score while a home or away victory has the greatest combined probability.

Nevertheless, the concentration is sufficiently pronounced to warrant specific investigation.

### 3. Draw behaviour

Across the first 20 fixtures:

- Model 2 predicted **0 draws** as the most likely 1X2 outcome.
- **4 matches** actually finished as draws.

This creates an interesting modelling diagnostic alongside the 1-1 concentration.

The model frequently identifies 1-1 as the most probable individual score but has not yet made Draw its highest aggregate 1X2 probability.

### 4. Promoted-team cold starts

Five fixtures across GW1 and GW2 have involved promoted-team cold-start handling.

Model 2 has correctly predicted two of those five outcomes, giving an early cold-start accuracy of **40%**.

The sample remains too small for conclusions, but performance will continue to be tracked as Premier League evidence accumulates for the promoted teams.

### 5. Incremental predictive value

Model 2 is being compared prospectively with:

- Always Home
- Historical Majority Class
- Historical Premier League Outcome Frequency

GW1 favoured the simple historical baselines.

GW2 favoured Model 2.

This illustrates why multiple Gameweeks are required before determining whether Model 2 consistently adds predictive value.

Accuracy alone will not determine model quality. Log Loss and Brier Score are also tracked to evaluate the quality and calibration of the probabilities.

---

## Model development approach

The official Model 2 remains frozen during the initial live monitoring period.

This preserves the integrity of the prospective 2026/27 experiment: official predictions are generated using the same model rather than retrospectively benefiting from information learned after the season began.

Model development continues separately through controlled historical experiments and out-of-time validation.

Following the draw and scoreline behaviour observed during GW1 and GW2, four challenger experiments have now been completed:

- **Model 3A — Dixon-Coles:** tested low-score dependence.
- **Model 3B — Draw calibration:** tested whether Model 2's draw probabilities required systematic adjustment.
- **Model 4 — Direct 1X2 Gradient Boosting:** tested a structurally different direct outcome model incorporating Elo and additional relative-strength features.
- **Model 5 — Observed xG Enrichment:** tested whether genuinely new chance-quality information improved the existing Model 2 Poisson architecture.

Models 3A, 3B and 4 were rejected during historical testing.

Model 5 was different.

It passed its pre-registered historical promotion hurdle, improving Accuracy, Log Loss and Brier Score across the controlled 730-fixture historical test.

It was therefore promoted to a stronger out-of-time validation against the untouched 2025/26 Premier League season.

On those 370 common evaluation fixtures, Model 5 again improved Log Loss and Brier Score, providing evidence that observed xG contained incremental predictive information.

However, its Accuracy deteriorated by 1.62 percentage points relative to Model 2, exceeding the pre-agreed one percentage point tolerance.

Model 5 therefore failed its out-of-time promotion gate and was not promoted over Model 2.

This result is an important part of the development process. Historical improvement alone was not treated as sufficient evidence for model replacement, and the failed future-season result will not be used to retrospectively tune Model 5.

The 2025/26 season has now been consumed as a holdout for this experiment.

Model 2 will continue generating the official live 2026/27 predictions through the initial five-Gameweek monitoring period.

### GW3 prospective milestone

Following completion of the challenger experiments, the project returned to the prospective 2026/27 experiment with Model 2 remaining unchanged.

The official Gameweek 3 predictions were generated and frozen on **3 September 2026**, before the first GW3 fixture.

The process identified and corrected a stale GW2 fixture snapshot before any official GW3 predictions were saved. The correct GW3 fixture window was then retrieved, validated and passed through a dry run before the official prediction snapshot was created.

The frozen GW3 snapshot contains:

- 10 fixtures
- 10 successful predictions
- 0 prediction failures
- 3 fixtures using promoted-team cold-start priors
- 0 Draw selections as the highest-probability 1X2 outcome
- 7 fixtures with 1-1 as the individual modal scoreline

The official snapshot is stored at:

`data/live/predictions/2026_27_gw03_predictions.csv`

and was committed before the Gameweek began, preserving an auditable prospective record.

### What the challenger experiments have taught us

Models 3A through 5 tested increasingly different explanations for Model 2's limitations.

Model 3A showed that correcting low-score dependence did not materially improve the probabilities.

Model 3B showed that simply recalibrating Draw probability was not supported by the historical evidence.

Model 4 showed that replacing the Poisson architecture with a direct 1X2 gradient-boosting model did not improve performance using essentially the same underlying information.

Model 5 provided the strongest evidence of a potential improvement. Adding genuinely new observed xG information improved historical Accuracy, Log Loss and Brier Score and continued to improve probability quality on the untouched 2025/26 season. However, the improvement did not generalise to 1X2 accuracy strongly enough to pass the pre-registered promotion gate.

The collective conclusion was therefore **not to continue creating new model architectures simply to search for a higher backtest score**.

The next decision point was deliberately deferred until after Gameweek 5, when Football Copilot had accumulated 50 genuinely prospective Premier League predictions from the frozen Model 2.

### Post-GW5 review

Following completion of GW5, the planned structured review was performed across the first 50 live predictions.

The review examined Model 2's performance by Gameweek and investigated prediction confidence, close Home/Away probabilities, Draw behaviour, promoted-team cold starts, home and away effects, scoreline behaviour and disagreement with the bookmaker market.

Model 2's aggregate GW1-GW5 performance was:

| Metric | Result |
| --- | ---: |
| Matches | 50 |
| 1X2 accuracy | 42.0% |
| Log Loss | 1.0598 |
| Multiclass Brier Score | 0.6371 |

The post-GW5 analysis reinforced the decision not to alter or retrain the frozen production model using the live results.

Instead, the bookmaker opening market was investigated as an independent external probability signal.

### Opening market comparison

The frozen GW1-GW5 Model 2 predictions were compared fixture-by-fixture with opening bookmaker consensus probabilities derived from the frozen Football-Data `AvgH`, `AvgD` and `AvgA` prices.

Bookmaker overround was removed by converting the average decimal prices to inverse probabilities and normalising the resulting Home / Draw / Away probabilities to sum to one.

Across the same 50-match development period:

| Signal | Accuracy | Log Loss | Brier Score |
| --- | ---: | ---: | ---: |
| Model 2 | 42.0% | 1.0598 | 0.6371 |
| Opening market | 44.0% | 1.0522 | 0.6340 |

The market was narrowly stronger on the aggregate metrics, but the difference was small and performance varied by Gameweek.

The disagreement analysis also showed that the two signals were not simply making identical predictions. This provided a clear hypothesis for testing whether Model 2 and the opening market contained complementary information.

### Frozen 40/60 market shadow challenger

A controlled blend sweep was performed using only the GW1-GW5 development period.

The strongest results formed a broad, shallow region around approximately 35%-45% Model 2 and 55%-65% opening market rather than a single sharply defined optimum.

A specification of **40% Model 2 / 60% opening market** was selected within that region and frozen as:

`Model2_OpeningMarket_40_60_v1.0`

Its GW1-GW5 development-period performance was:

| Signal | Accuracy | Log Loss | Brier Score |
| --- | ---: | ---: | ---: |
| Model 2 | 42.0% | 1.0598 | 0.6371 |
| Opening market | 44.0% | 1.0522 | 0.6340 |
| 40/60 blend | **46.0%** | **1.0478** | **0.6294** |

These 50 matches were used to develop and select the challenger. They are therefore **not prospective validation evidence for the selected 40/60 specification**.

Model 2 remains the frozen production champion.

The 40/60 blend is a separate **shadow challenger** and does not replace or modify the production model.

### GW6 prospective validation

Prospective validation of `Model2_OpeningMarket_40_60_v1.0` begins with Gameweek 6.

The 40/60 weight is frozen before GW6 and must not be retuned using GW6 or later results.

For prospective Gameweeks, the opening-market signal will be captured through The Odds API using UK-region decimal 1X2 (`h2h`) prices.

Only bookmakers providing a complete Home / Draw / Away market are included. Available bookmaker prices are averaged separately for each outcome and converted to no-vig probabilities using the same inverse-odds normalisation principle used for the historical opening-market comparison.

The prospective bookmaker panel is not assumed to be identical to the historical Football-Data panel, so the source change is explicitly recorded as part of the experiment.

A single official snapshot will be taken approximately **24 hours before the first Premier League fixture of each Gameweek**.

At that decision point:

1. the latest Gameweek fixtures are refreshed
2. the official `Model2_v1.0` predictions are generated and frozen
3. the official opening-market snapshot is captured and frozen
4. the `Model2_OpeningMarket_40_60_v1.0` shadow predictions are generated and frozen

Neither the champion predictions nor the market snapshot will then be refreshed for that Gameweek's prospective evaluation.

This ensures that Model 2 and the shadow challenger are compared using information available at the same pre-match decision point.

A GW6 infrastructure test was completed on **24 September 2026**. It successfully retrieved all ten GW6 fixtures with complete market coverage from 18 UK bookmakers per fixture.

That snapshot is explicitly a **test artefact only** and will not be used as prospective GW6 evidence.

The official GW6 decision-point snapshot is scheduled for approximately **12:30 UK time on Friday 9 October 2026**, 24 hours before the first GW6 fixture.

The next modelling decision will therefore be based on genuinely prospective evidence from GW6 onward rather than further tuning against the GW1-GW5 development sample.

This preserves a core Football Copilot design principle: model improvement should come from a clear hypothesis, genuinely useful information and out-of-sample evidence rather than repeated algorithm tuning.

---

## Experimental methodology

Each Gameweek follows the same process:

1. Retrieve upcoming Premier League fixtures.
2. Validate teams against the Football Copilot data model.
3. Generate Model 2 predictions.
4. Freeze the official prediction snapshot before matches are played.
5. Publish the predictions.
6. Retrieve actual results after the Gameweek.
7. Evaluate the frozen predictions.
8. Calculate Accuracy, Log Loss, Brier Score and goal prediction errors.
9. Compare Model 2 against simple baselines.
10. Update cumulative season performance.
11. Record diagnostics and modelling hypotheses.

This maintains an auditable separation between **prediction** and **evaluation**.

---

## Roadmap

### V1 — Football Copilot

Build the football analytics copilot from first principles, including historical analytics, conversational queries, match prediction, probabilistic score modelling, validation and prospective live monitoring.

### V1.5 — Model improvement and data enrichment

Use evidence from historical testing, out-of-time validation and the prospective live experiment to improve the prediction capability without retrospectively changing the frozen live baseline.

Completed challenger experiments:

- Model 3A — Dixon-Coles low-score correction: **rejected**
- Model 3B — training-fitted draw calibration: **rejected**
- Model 4 — direct 1X2 gradient boosting with Elo: **rejected**
- Model 5 — observed xG enrichment: **passed historical promotion hurdle, failed out-of-time promotion gate**

Models 3A, 3B and 4 tested whether changes to the modelling architecture could extract materially better predictions from essentially the same underlying match-history information.

None produced sufficient improvement.

Model 5 therefore moved the project into **data enrichment** by introducing genuinely new observed expected-goals information while retaining the Model 2 Poisson architecture.

Historically, Model 5 improved all three primary metrics:

| Metric | Model 2 | Model 5 |
| --- | ---: | ---: |
| Accuracy | 53.5616% | **54.5205%** |
| Log Loss | 0.9867 | **0.9731** |
| Brier Score | 0.5881 | **0.5786** |

This passed the pre-registered historical promotion hurdle and advanced Model 5 to an untouched 2025/26 out-of-time test.

On the 370-fixture future-season cohort, Model 5 again improved probability quality but failed to reproduce the historical accuracy uplift:

| Metric | Model 2 | Model 5 |
| --- | ---: | ---: |
| Accuracy | **49.4595%** | 47.8378% |
| Log Loss | 1.0375 | **1.0323** |
| Brier Score | 0.6233 | **0.6196** |

The result provides evidence that observed xG adds useful information to the probability estimates, but not enough evidence to promote Model 5 as the new 1X2 prediction model.

The 2025/26 holdout will not now be used to tune Model 5 and then reused as untouched validation.

The immediate V1.5 priority returns to the **prospective 2026/27 experiment**.

Model 2 remains frozen as the official production champion. The post-GW5 review has now been completed, and `Model2_OpeningMarket_40_60_v1.0` has been frozen as a separate shadow challenger for prospective validation from GW6 onward. The challenger will not be retuned using GW6 or later results.

Potential future enrichment remains available, including:

- shots and shots on target
- richer chance-quality information
- player availability and line-ups
- player-level data
- additional team-strength signals

These are research directions rather than committed Model 6 features. A further challenger should only be created where there is a clear hypothesis and genuinely new predictive information rather than continuing model iteration for its own sake.

### V2 — Agent orchestration

Refactor Football Copilot using LangChain and LangGraph to explore stateful workflows, tool orchestration, persistent analytical state and specialised football analytics agents.

### V3 — Cloud deployment

Containerise Football Copilot and deploy the application and supporting services to a cloud platform while keeping the LLM inference layer replaceable.

### Future — Fantasy Football Copilot

Extend the platform using player-level data to support expected points, transfer recommendations, captain selection, fixture difficulty, squad optimisation and differential identification.

---

## Why this project exists

Football Copilot is both a working football analytics application and a practical AI/ML learning project.

The aim is to explore the complete lifecycle:

**data → modelling → validation → application → prospective monitoring → model improvement → agent orchestration → cloud deployment**

Successful predictions are recorded.

Failed predictions are recorded.

Predictions are frozen before results are known.

And the model is evaluated against simple benchmarks rather than accuracy being viewed in isolation.

---

## Follow the experiment

**[Gameweek 2: Completed analysis](gameweeks/GW02.md)**

**[Gameweek 1: Completed analysis](gameweeks/GW01.md)**

---

## Model Development

The live 2026/27 experiment is also being used to identify modelling questions that can be tested rigorously against historical data.

### Model 3A: Dixon-Coles Challenger

After GW2, Model 2 had produced 1-1 as the modal scoreline in 16 of 20 live predictions while selecting Draw as the most likely 1X2 outcome in none of them.

This led to a controlled Dixon-Coles experiment across 1,100 historical walk-forward predictions.

Dixon-Coles reduced the historical modal 1-1 rate from 71.18% to 64.55%, but did not improve the zero-draw behaviour. Accuracy remained 52.18%, while Log Loss and Brier Score deteriorated marginally.

**Decision: Model 3A rejected for shadow promotion.**

The result has redirected the next investigation towards xG separation and draw probability calibration.

[Read the Model 3A experiment](model3-dixon-coles.md)

### Model 3B: Draw Calibration

The Model 3A results suggested that low-score dependence alone did not explain Model 2's draw behaviour.

A second controlled experiment therefore tested whether Model 2 contained useful information about draw likelihood but systematically positioned Draw too low relative to Home and Away.

Model 3B applied a training-fitted multiplier to Model 2's draw probability before renormalising the Home / Draw / Away probabilities.

The multiplier was learned only from historical training data within the walk-forward process.

Across the three historical test periods, the fitted multipliers were:

- 2023/24: 0.9824
- 2024/25: 0.9820
- 2025/26: 1.0117

The mean multiplier was approximately **0.992**, effectively indicating that the optimiser did not support materially increasing Model 2's draw probabilities.

Across 1,100 historical test fixtures:

| Metric | Model 2 | Model 3B |
| --- | ---: | ---: |
| Accuracy | 52.18% | 52.18% |
| Log Loss | 1.0037 | 1.0037 |
| Brier Score | 0.5999 | 0.5999 |
| Predicted draws | 0 | 0 |

**Decision: Model 3B rejected.**

The experiment provided useful evidence that simply increasing Draw probability globally would not solve the underlying problem.

This led to Model 4, which tested a much larger structural change by predicting Home / Draw / Away directly.

## Model 4: Direct 1X2 Gradient Boosting

Following the results from Model 3A and Model 3B, Model 4 deliberately tested a much larger structural change.

Instead of estimating home and away goals and deriving match probabilities through a Poisson score matrix, Model 4 predicted **Home / Draw / Away directly** using gradient boosting.

The challenger retained the existing Model 2 feature base and added:

- leakage-safe pre-match Elo
- relative-strength features
- form-acceleration features
- attack and defence trend features
- nonlinear interactions through gradient boosting

### Pre-agreed success threshold

The performance hurdle was defined before running the experiment.

| Metric | Model 2 reference | Model 4 target |
| --- | ---: | ---: |
| Accuracy | 52.18% | >= 54.00% |
| Log Loss | 1.0037 | <= 0.980 |
| Brier Score | 0.5999 | <= 0.585 |

### Result

The controlled walk-forward backtest covered 1,100 test fixtures.

| Metric | Model 2 | Model 4 | Change |
| --- | ---: | ---: | ---: |
| Accuracy | 52.18% | 51.27% | -0.91pp |
| Log Loss | 1.0037 | 1.0319 | worse by 0.0281 |
| Brier Score | 0.5999 | 0.6158 | worse by 0.0159 |
| Predicted draws | 0 | 24 | behavioural change |
| Draw recall | 0.00% | 2.61% | |

Model 4 failed all three pre-agreed success thresholds and was worse than Model 2 on Accuracy, Log Loss and Brier Score in every historical test season.

Although the direct classifier began predicting some draws, this did not translate into improved overall performance.

**Decision: REJECT Model 4.**

Model 2 remains the frozen production baseline.

The combined evidence from Models 3A, 3B and 4 suggested that the next meaningful improvement was more likely to come from **genuinely new predictive information** than another algorithm operating on the existing match-history feature set.

This directly led to Model 5, which moved the project from algorithm iteration into **data enrichment** by introducing observed expected-goals information.

[Read the full Model 4 experiment](model4-direct-1x2.md)

## Model 5: Observed xG Enrichment

The results from Models 3A, 3B and 4 suggested that further changes to modelling architecture using essentially the same match-history information were unlikely to produce the material improvement being sought.

Model 5 therefore moved the research from **algorithm iteration to data enrichment**.

Rather than replacing Model 2's Poisson architecture, Model 5 retained the existing 25 Model 2 features and added 14 leakage-safe observed expected-goals features covering:

- rolling xG for and against
- five and ten-match xG form
- xG difference
- attacking xG trend
- defensive xG trend

This created a controlled test of whether genuinely new information about chance quality could improve the existing model.

### Historical validation

Model 5 was initially evaluated across a common 730-fixture historical cohort covering 2023/24 and 2024/25.

Promotion thresholds were defined before viewing the results:

| Metric | Promotion requirement |
| --- | ---: |
| Accuracy | >= 54.5% |
| Log Loss | <= 0.975 |
| Brier Score | <= 0.580 |
| Probability quality | Improve both Log Loss and Brier vs Model 2 |

Model 5 passed every threshold.

| Metric | Model 2 | Model 5 | Change |
| --- | ---: | ---: | ---: |
| Accuracy | 53.5616% | **54.5205%** | **+0.9589pp** |
| Log Loss | 0.9867 | **0.9731** | **+0.0136 improvement** |
| Brier Score | 0.5881 | **0.5786** | **+0.0095 improvement** |
| Predicted draws | 0 | 0 | No change |

**Historical decision: PROMOTE Model 5 to out-of-time validation.**

Importantly, this did not replace the frozen Model 2 used for the live 2026/27 experiment.

### Untouched 2025/26 validation

The historical result was then tested against the completely untouched 2025/26 Premier League season.

Because the historical xG source did not contain 2025/26, Understat fixture-level xG was acquired and transformed onto the historical FBref-derived xG scale using a provider bridge fitted exclusively on 2024/25 data.

The bridge and Model 5 feature set were frozen before performance was revealed.

After applying the existing Model 2 history requirements, the final common evaluation cohort contained:

**370 fixtures**

with zero missing values across the locked Model 5 features.

The out-of-time promotion criterion was also defined before viewing performance:

- Model 5 must improve Log Loss
- Model 5 must improve Brier Score
- Accuracy must not deteriorate by more than one percentage point

### Out-of-time result

| Metric | Model 2 | Model 5 | Change |
| --- | ---: | ---: | ---: |
| Accuracy | **49.4595%** | 47.8378% | **-1.6216pp** |
| Log Loss | 1.0375 | **1.0323** | **+0.0051 improvement** |
| Brier Score | 0.6233 | **0.6196** | **+0.0037 improvement** |
| Predicted draws | 0 | 0 | No change |

Model 5 reproduced its improvement in probability quality on genuinely future data.

However, the historical accuracy uplift did not generalise.

Accuracy deteriorated by **1.62 percentage points**, exceeding the pre-agreed one percentage point tolerance.

**Out-of-time decision: FAIL. Model 5 is not promoted over Model 2.**

### Why the result changed

Diagnostics showed that Model 5 changed Model 2's predicted 1X2 outcome on only:

**38 / 370 fixtures (10.27%)**

Those switches produced:

- 13 improved predictions
- 19 worsened predictions
- 6 predictions that changed but remained incorrect

The net effect was exactly:

**-6 correct fixtures**

All 38 classification switches occurred where Model 2 confidence was below 50%, and 34 occurred below 45%.

Observed xG therefore did not destabilise high-confidence predictions. Its classification impact was concentrated around uncertain fixtures.

Every classification change was also between Home and Away:

- Home → Away: 20
- Away → Home: 18
- switches into Draw: 0

### Probability quality still improved

Despite the lower classification accuracy, Model 5 produced better match-level:

- Log Loss on **196 / 370 fixtures (52.97%)**
- Brier Score on **194 / 370 fixtures (52.43%)**

The improvement was strongest for actual draws.

Across the 101 drawn fixtures, mean improvement was:

- Log Loss: **+0.012584**
- Brier Score: **+0.010503**

Yet Model 5 still selected Draw as the highest-probability outcome zero times.

This reinforces an important distinction between improving the probability assigned to an outcome and changing the final argmax classification.

### Model 5 conclusion

Model 5 demonstrated that observed xG contains incremental predictive information.

Its probability improvements replicated from historical testing into an untouched future season.

Its classification accuracy improvement did not.

The pre-registered promotion criterion was therefore correctly failed, and the 2025/26 holdout will not now be used to tune Model 5 and subsequently presented as untouched validation.

**Model 2 remains the frozen official model for the initial 2026/27 live experiment.**

[Read the full Model 5 experiment](model5-observed-xg.md)

## Football Copilot repository

The full source code, modelling pipeline and development history are available in the GitHub repository.

**[View the Football Copilot repository](https://github.com/dhandan/football-copilot)**

---

## GW6 Prospective Freeze Completed — 9 October 2026

**Status: Official pre-match snapshots frozen and committed. Results not yet evaluated.**

The GW6 champion/challenger procedure was executed before the first GW6 match, Arsenal vs Leeds (10 October 2026, 12:30 UK). The target snapshot point was 9 October at approximately 12:30 UK. Execution ran **later than planned**; this timing deviation is retained transparently rather than backdating any evidence.

| Artefact | Actual UK time (9 Oct 2026) | Filename |
| --- | --- | --- |
| Refreshed GW6 fixtures | 13:25:46 (filename timestamp) | `data/live/fixtures/fixtures_2026-10-10_2026-10-12_20261009_132546.csv` |
| Frozen production champion, `Model2_v1.0` | 13:28:29 | `data/live/predictions/2026_27_gw06_predictions.csv` |
| Official The Odds API market snapshot | 13:32:37 | `data/live/market/2026_27_gw06_opening_market_official_20261009_133237.csv` |
| Frozen shadow challenger, `Model2_OpeningMarket_40_60_v1.0` | 13:38:21 | `data/live/challenger_predictions/2026_27_gw06_market_shadow_predictions.csv` |

The official fixture snapshot contained **10 GW6 fixtures**. The champion generated **10 predictions with zero failures**, including **three cold-start fixtures** (Ipswich, Hull City, Coventry City). The official UK `h2h` decimal-odds snapshot covered **20–21 complete bookmakers per fixture** (mean 20.9), with normalised no-vig H/D/A probabilities. The shadow generator joined all ten fixtures and applied the **unchanged frozen 40% Model 2 / 60% market weights**. It used the official, not test-only, market snapshot.

Champion and shadow chose the same highest-probability outcome in **9 of 10** fixtures. The exception was **Chelsea vs Bournemouth**: Model 2 selected Bournemouth, the 40/60 shadow selected Chelsea. This is a *pre-result observation*, not an evaluation finding. Probability differences on the other nine matches remain relevant for future Log Loss and Brier comparison.

**Operational issue and resolution:** The first live market fetch failed during TLS/SSL handshake. Repeating the fetch with the user's **VPN enabled** succeeded. For subsequent weekly freeze checklists, **turn VPN on before calling The Odds API**. This is an observed workaround, not a confirmed root-cause diagnosis. Avoid exposing API keys in output or issue comments.

**Immutable evidence:** [Commit `4efe874`](https://github.com/dhandan/football-copilot/commit/4efe87484d1f1c1e0d4789f55d58cd26870e3589) on `main` contains exactly the four official GW6 artefacts. [Issue #2](https://github.com/dhandan/football-copilot/issues/2) tracks prospective challenger validation; [Issue #3](https://github.com/dhandan/football-copilot/issues/3) tracks source and snapshot quality. The [experimentation Kanban project](https://github.com/users/dhandan/projects/2/views/1) tracks the weekly test-and-learn work.

**Next:** After *all* GW6 fixtures have finished, evaluate champion and shadow on the same ten results using Accuracy, Log Loss, and multiclass Brier, with diagnostics for scoreline concentration, draw behaviour, cold starts and model/market disagreements. GW6 is the **first prospective** evidence for the 40/60 blend; the GW1–GW5 50-match comparison was development/selection evidence. Do not retune the blend from GW6+ results or promote it on the basis of a single Gameweek.

