# Football Copilot Model Card

<!-- GW19-FREEZE-RELEASE -->
## GW19 official pre-match release

[Frozen GW19 journal](docs/gameweeks/GW19.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

<!-- GW18-CUMULATIVE-RELEASE -->
## GW18 official post-match release

[Full source-audited GW18 retrospective](docs/gameweeks/GW18_POSTMATCH.md), [same-fixture cumulative scoring](data/live/evaluations/2026_27_gw06_gw18_comparable_summary.csv). Both independent sources matched all ten results. Fixed 40/60 and Model 2 scored 6/10 each, against 7/10 for market-only. Over 130 fixtures the blend scored 65, Model 2 scored 60 and the market scored 66. Keep the provisional blend unchanged and retain the market as the external comparator. The historical 1,100 OOT cohort is separate.

<!-- GW18-FREEZE-RELEASE -->
## GW18 official pre-match release

[Frozen GW18 journal](docs/gameweeks/GW18.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

<!-- GW17-CUMULATIVE-RELEASE -->
## GW17 official post-match release

[Full source-audited GW17 retrospective](docs/gameweeks/GW17_POSTMATCH.md), [same-fixture cumulative scoring](data/live/evaluations/2026_27_gw06_gw17_comparable_summary.csv). All ten results reconciled. Fixed 40/60 and market-only scored 6/10, Model 2 scored 5/10. Across 120 fixtures the blend and market both scored 59, with lower Log Loss and Brier for the market. Retain the provisional blend unchanged. The historical 1,100 OOT cohort is separate.

<!-- GW17-FREEZE-RELEASE -->
## GW17 official pre-match release

[Frozen GW17 journal](docs/gameweeks/GW17.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. Results are in the retrospective above.

<!-- GW16-CUMULATIVE-RELEASE -->
## GW16 official post-match release

[Full source-audited GW16 retrospective](docs/gameweeks/GW16_POSTMATCH.md), [same-fixture cumulative scoring](data/live/evaluations/2026_27_gw06_gw16_comparable_summary.csv). All ten results reconciled. All three methods scored 6/10. Model 2 led on weekly Log Loss and Brier. The market leads on both measures over 110 matches. The historical 1,100 OOT cohort is separate.

<!-- GW16-FREEZE-RELEASE -->
## GW16 official pre-match release

[Frozen GW16 journal](docs/gameweeks/GW16.md). Ten pre-match fixtures and genuine odds were frozen at their real timestamps; the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, adaptive v1.0 retired after GW15. **No actual results yet.**

## Registered model-governance decision — adaptive v1.0 retired from GW16

[Formal decision record, 15 December 2026](docs/model_governance/ADAPTIVE_V1_RETIREMENT_2026-12-15.md). GW8–GW15 registered adaptive v1.0: 36/80 correct (45%), exactly the same 1X2 selections as fixed 40/60 (36/80); adaptive LL 1.092897 vs fixed 1.090693; adaptive multiclass Brier 0.660396 vs fixed 0.659001. No positive incremental decision or proper-scoring evidence. **Retired for new GW16+ freeze and scoring**, old immutable files and original algorithm retained for audit. Model2 benchmark, fixed 40/60 provisional primary and market-only external comparator unchanged; H03 NO-GO and prospective promotion governance remain in force. Three current methods are scored on common fixtures; adaptive's old 80-match cohort must never be presented as if it has received later-gameweek results. Existing sections below preserve historical point-in-time status.


## Operational source and release governance (15 December 2026)

The [five-stage gameweek release system](docs/gameweeks/UNIFIED_RELEASE.md) keeps Model2 v1.0 as benchmark, fixed 40/60 as provisional primary, adaptive v1.0 as unpromoted shadow, and market-only as external reference. Real source timestamps, immutable fixture IDs and strictly pre-kickoff forecasts are mandatory. Its independent external result comparison requires all ten fixtures; a recent ESPN API HTTP failure and three missing alternative-source GW15 records correctly blocked the read-only verification diagnostic. The original 594/1,100 historical OOT sample remains separate from prospective GW6+ results. **No new model has been authorised or promoted; no GW16 official predictions have been frozen.**


**GW15 newly measured marginal decision value:** Fixed 40/60 differs from the UK market-only external comparator on **6 of 100** GW6–15 prospective 1X2 decisions (2 extra right / 2 missed, **0 net**); differs from Model2 on **9/100** (5 right fixed versus 1 right Model2, **+4 net**); adaptive differs from fixed on **0/80** current prospective outcomes. Adaptive's proper scores are also slightly worse than fixed on that same 80-match window, so its next release requires a documented [retain/retire governance decision](https://github.com/dhandan/football-copilot/issues/41) rather than an unbounded weekly trial. This is a *new result of paired exact frozen forecasts*, **not** a causal explanation of match performance nor justification for retroactive model changes.

## GW15 retrospective and prospective audit — 15 December 2026

[GW15 full audited report](docs/gameweeks/GW15.md) / [official successful postmatch run](https://github.com/dhandan/football-copilot/actions/runs/49505618635) / [immutable GW15 FPL results](data/live/results/2026_27_gw15_results.csv). All ten correct original FPL fixture IDs, final status, kickoff and scores reconciled; **10/10 Football-Data E0** third-source results matched two independent published scoreboards. **GW15 Model2/market/fixed/adaptive 1X2 each 5/10**, and **Model 2** best *weekly* probability quality at Log Loss **1.025711**, Brier **0.608470**. **GW6–GW15 100-game cumulative:** Model2 **43%**, fixed 40/60 **47%**, market-only **47%** with best 100-match LL **1.037610** and Brier **0.623638**. Adaptive has different 80-match cohort: **36/80 (45%)**, equal to fixed and market over GW8–GW15, slightly worse than fixed probability quality; not independently promoted. **29/100** actual draws, **0** argmax draw picks; long-known H03 issue, evidence does not authorise a new draw model. **GW15** 8 modal 1–1 scores from Model 2 yet **0/10 exact scores**, 3 cold starts **2/3** correct. Version strings, pre-match inputs and retrospective forecasts are **unchanged**. Market-only is **external comparator only**. Original historical 594/1100 OOT result and goal 616/1100 must not be blended with different prospective samples.


## GW15 prospective prediction status — Friday 11 December 2026

[Official FPL/UK odds, Model2/fixed/adaptive immutable pre-match freeze](docs/gameweeks/GW15.md) succeeded before the first **Saturday 12 Dec 15:00 GMT** kickoff: **Fri 11 Dec 09:45:59–09:46:00 GMT**, at least **29.23h ahead**, with **10/10** T−24 eligible fixtures and **20–21** UK bookmaker H/D/A quotes per game. The live market capture is **not guaranteed to be bookmakers' original opening odds**. All four approaches agree on argmax direction in GW15; **zero draws** selected, even though Model2 has **eight modal 1–1 exact scores**. Three cold-start promoted-team fixtures. This is a frozen **prediction**, not validation or evidence of higher accuracy.

Model 2 v1.0 remains in-house benchmark; fixed 40/60 remains provisional primary; adaptive confidence v1.0 stays separately registered shadow; market-only remains **external comparator only, never product candidate**. The audited run [#48756884887](https://github.com/dhandan/football-copilot/actions/runs/48756884887) verified unchanged 40/60 weights and complete fixture/time/odds joins. [GW15 review](docs/gameweeks/GW15.md) awaits all ten final results and separate GW6–GW15 100-match / adaptive GW8–GW15 80-match scoring. No retrospective tuning and no claim of +2pp improvement.


## GW14 complete retrospective — 7 December 2026

[Independent published-result and FPL-audited 10-match GW14 retrospective](docs/gameweeks/GW14.md) is saved with [full provenance](reports/gw14_independent_results_manifest.json), explicit **0/10 Football-Data external CSV coverage**, and immutable original/actual kickoff timestamps including Man United–Coventry rescheduled **15:00 → 16:35 GMT** on Saturday 5 December. Both actual and original kickoffs follow original 4 Dec 09:53 GMT freeze.

**GW14:** Model 2 **1/10 (10%)**, market-only **2/10 (20%)**, fixed 40/60 **2/10 (20%)**, adaptive **2/10 (20%)**. Market-only best GW14 Log Loss **1.25228** / Brier **0.76452**. Five actual draws and no model selected a modal 1X2 draw. Model 2 achieved two modal **1–1 exact scores** but **neither was a correct 1X2 selection**. The three pre-registered Model 2 versus market outcome disagreements scored Model 2 **0/3**, market **1/3**.

**Prospective GW6–GW14 (90 identical fixtures):** Model 2 **38/90 = 42.22%**, market-only **42/90 = 46.67%**, fixed 40/60 **42/90 = 46.67%**; 26 actual draws, zero argmax predicted draws. Adaptive-only GW8–GW14 (70 fixtures): adaptive **31/70 = 44.29%**, market-only **31/70**, fixed **31/70**, Model 2 **30/70**. [Full comparable Log Loss/Brier](data/live/evaluations/2026_27_gw06_gw14_comparable_summary.csv) · [GW14 metrics](data/live/evaluations/2026_27_gw14_four_way_summary.csv). Original historical benchmark **594/1,100 (54%)** and stretch hurdle **616/1,100 (56%)** remain separate.

**Governance:** Model 2 original in-house benchmark, fixed 40/60 provisional primary, adaptive shadow challenger; **market-only external comparator only** per programme decision. Do not promote market-only, modify weights, force draws or retrain after this ten-match result. H03 final NO-GO and 2026/27 pre-match freeze immutability stand. Prioritise V2 conversational analytics product reliability and mandatory weekly retrospective. [Successful scoring run](https://github.com/dhandan/football-copilot/actions/runs/47884076463).


## GW14 unchanged model roles and official pre-match capture — 4 December 2026

[GW14 release journal](docs/gameweeks/GW14.md) records the official frozen ten-match 2026/27 pre-match release at **Friday 4 December 09:53 GMT**, with **26.61h** to the first kickoff Saturday 5 December 12:30 GMT and **all 10/10 meeting T−24**; UK live h2h odds covered **19–20 bookmakers/fixture**. This is one timestamped live sample, not necessarily market opening prices. Forecasts were frozen before any kickoff, remain immutable, and are **not yet scored**. [Official successful workflow](https://github.com/dhandan/football-copilot/actions/runs/47310633162).

**Do not change model roles:** Model 2 original in-house benchmark; fixed **40% Model 2 / 60% market** provisional operational primary; adaptive v1.0 in-house experimental challenger, **not promoted**; market-only **external comparison only**, not a primary-replacement candidate. No new algorithm, weights, data enrichment or draw tuning introduced. The H03 draw diagnostic is completed NO-GO for another same-information adjustment. Original historical benchmark and target remain **594/1,100 (54.00%)** and **616/1,100 (56.00%)**, separate from live GW6+ cohorts. Preserve source identity, model versions, current-season result-only history, authentic market timestamps and all probabilities for post-GW14 scoring.


## H03 final diagnostic: draw probability versus draw picks — 4 December 2026

The [read-only diagnostic](reports/h03_final_draw_diagnostic/REPORT.md) found no evidence to promote a draw-specific challenger. Across **80 prospectively frozen GW6–GW13 games**, fixed 40/60 assigned an aggregate **19.17 expected draws** versus **21 observed**, but selected **0 draws** as its most probable 1X2 class. Draw AUC **0.591** with 8-week cluster-bootstrap 95% interval **0.452–0.731**: draw ranking remains weak and uncertain. Historical data (previously reused in development) yielded **254.33 expected draws** versus **268 actual**, AUC **0.543**, 0 draw argmax picks. Distinguish marginal draw calibration from conditional discrimination and decision ranking. The prospective fixed blend is worse than market-only in Log Loss and multiclass Brier. **NO-GO** for same-feature draw reweighting; fixed primary unchanged pending preregistered market-only governance (#2) and independent point-in-time signal feasibility (#15).


## GW13 verified retrospective — 4 December 2026

The [GW13 full retrospective](docs/gameweeks/GW13.md) scores all four immutable 1 December forecasts on ten finished fixtures independently verified against FPL and external evidence (nine Football-Data exact matches; Tottenham–Fulham via published Sky Sports final report because the CSV lagged). **GW13: all four methods 6/10**, market-only leads on Log Loss **0.929342** and Brier **0.549496**. Four actual draws, none selected. Model 2 hit **2/10** exact scores.

**GW6–GW13 80-fixture prospective evidence:** Model 2 **37/80 (46.25%)**; unchanged fixed 40/60 **40/80 (50%)**; market-only **40/80 (50%)**. Market-only scores better probabilities by both Log Loss (**1.010500** vs fixed **1.037053**) and multiclass Brier (**0.605532** vs fixed **0.623720**). Adaptive v1.0 has only **GW8–GW13 60-fixture** eligibility (29/60 on the identical sample), remains unpromoted. The operational fixed 40/60 remains provisional without post-result tuning; any future switch to market-only requires prospective, preregistered governance. Historical **594/1,100 54%** benchmark and **616/1,100 56%** target unchanged. [Scored artefacts](data/live/evaluations/2026_27_gw13_four_way_summary.csv) · [Cumulative comparison](data/live/evaluations/2026_27_gw06_gw13_comparable_summary.csv).


## GW13 prospective pre-match release — 1 December 2026

All ten GW13 forecasts were frozen at **09:09 GMT before kickoff**; [GW13 evidence](docs/gameweeks/GW13.md). The established Model 2 benchmark, fixed **40% Model 2 / 60% UK live no-vig market provisional primary**, market-only comparator and unpromoted preregistered adaptive v1.0 continue without retuning. Market sample: **18–19 UK bookmakers per fixture**, Tuesday capture, not guaranteed opening odds. Earliest fixture **20:00 GMT on 1 December** (lead **10.85 hours**); user-authorised T−24 exception, other 9/10 met T−24. All ten captures were prior to kickoff, and market/forecast identity and probability integrity gates passed. **Not yet scored**. Historical 594/1,100 (54%) and target 616/1,100 (56%) remain distinct. The older historic descriptions below remain historical; active GW13 Streamlit primary is the fixed blend.



## Current operational release roles — updated 30 November 2026

The sections below describing Model 2 as *production champion* and the fixed blend as *shadow challenger* are the **original historical governance descriptions**, preserved to avoid rewriting the experiment's origin. For the active Streamlit **GW8–GW12** live 1X2 display, the [verified operational switch in `app/live_predictions.py`](app/live_predictions.py) uses **the unchanged fixed 40% Model 2 / 60% frozen UK market blend as the provisional operational primary**; the original **Model2_v1.0 remains the frozen benchmark** for probability, expected goals and modal scorelines. The adaptive challenger remains separate and unpromoted. Provisional does **not** mean statistically confirmed as the best model.

- [GW12 verified four-way retrospective](docs/gameweeks/GW12.md): all four methods scored **4/10**; fixed blend lowest GW12 Log Loss (1.14364), Model 2 lowest GW12 Brier (0.69678).
- [Exact GW6–GW12 identical 70-match comparison](data/live/evaluations/2026_27_gw06_gw12_comparable_summary.csv): Model 2 **31/70 (44.29%)**; fixed blend **34/70 (48.57%)**; market-only **34/70 (48.57%)**. Market-only is **better on both Log Loss and Brier** than fixed blend. Thus current evidence does not justify a claim that 40/60 is definitively optimal.
- Adaptive v1.0 is comparable only from **GW8–GW12 (50 fixtures)**: all four 23/50 on the same window. No adaptive promotion.
- Historical 1,100-match **54.00% = 594** fixed-blend reference is developmental, with **≥56.00% = 616** target still unachieved. This benchmark is distinct from the 70 new prospective fixtures.
- All GW12 forecasts captured **before kickoff**, but the user explicitly waived the 24-hour target for the first fixture (9.51 hours early). The UK live odds panel is not automatically comparable to historical opening bookmaker prices. No previous frozen output may be revised after scoring.


## Production Model

**Model:** Model 2
**Version:** `Model2_v1.0`
**Method:** Enhanced Poisson regression
**Status:** Frozen production model / champion

Model 2 remains the production champion for Football Copilot.  The production model is frozen and must not be retrained or modified as part of the live 2026/27 gameweek evaluation process.

## Purpose

The model estimates Premier League match outcomes including:

* home win probability
* draw probability
* away win probability
* expected home goals
* expected away goals
* most likely scorelines

## Model Inputs

Model 2 uses pre-match historical football features.

These include:

### Five-match form

* home recent goals scored
* home recent goals conceded
* home recent points per game
* away recent goals scored
* away recent goals conceded
* away recent points per game

### Ten-match form

* home ten-match goals scored
* home ten-match goals conceded
* home ten-match points per game
* away ten-match goals scored
* away ten-match goals conceded
* away ten-match points per game

### Venue performance

* home-team home points per game
* home-team home scoring
* away-team away points per game
* away-team away scoring

### Season-to-date strength

* home season points per game
* home season goal difference per game
* away season points per game
* away season goal difference per game

### Relative strength

* recent PPG difference
* ten-match PPG difference
* season PPG difference
* home attack versus away defence
* away attack versus home defence

## Modelling Approach

Two Poisson regression models estimate expected goals for the home and away teams:

```text
Football features
      |
      +-- Home-goals Poisson model
      |
      +-- Away-goals Poisson model
```

The expected-goal estimates are converted into a score probability matrix.  This provides:

* expected home goals
* expected away goals
* home win probability
* draw probability
* away win probability
* most likely scoreline

The production workflow remains deterministic once the frozen model and pre-match features have been supplied.

## Production Governance

`Model2_v1.0` is the frozen champion model.

The live gameweek workflow must not:

* retrain Model 2 using current-season outcomes
* change the frozen model specification during prospective evaluation
* regenerate historical GW1-GW5 predictions using information that became available later
* overwrite an existing official gameweek prediction snapshot
* incorporate bookmaker probabilities directly into the champion model

Official Model 2 predictions are generated by:

```text
scripts/generate_live_gameweek_predictions.py
```

The official prediction files remain the source of truth for evaluating the champion.

## 2026/27 Live Evaluation

The 2026/27 season is being used for live out-of-sample monitoring of the frozen production model.

GW1-GW5 predictions and outcomes were used for post-launch diagnostics and challenger development.

Across the first 50 Premier League matches:

| Model              | Accuracy | Log Loss | Multiclass Brier |
| ------------------ | -------: | -------: | ---------------: |
| Model 2            |    42.0% |   1.0598 |           0.6371 |
| Opening market     |    44.0% |   1.0522 |           0.6340 |
| Frozen 40/60 blend |    46.0% |   1.0478 |           0.6294 |

These 50 matches form the **development and challenger-selection period**.  They must not be described as prospective validation of the selected challenger.

## Opening Market Benchmark

Historical bookmaker opening prices were compared with Model 2 using the frozen Football-Data 2026/27 GW1-GW5 dataset.

The market benchmark uses:

```text
AvgH
AvgD
AvgA
```

These represent average opening decimal prices for:

```text
Home
Draw
Away
```

Raw implied probabilities are calculated as the inverse of the decimal odds and then normalised to remove the bookmaker overround:

```text
raw_home = 1 / AvgH
raw_draw = 1 / AvgD
raw_away = 1 / AvgA

total = raw_home + raw_draw + raw_away

market_home = raw_home / total
market_draw = raw_draw / total
market_away = raw_away / total
```

Closing-market fields `AvgCH`, `AvgCD` and `AvgCA` are not used for the opening-market challenger.

## Shadow Challenger

**Challenger:** `Model2_OpeningMarket_40_60_v1.0`
**Status:** Frozen shadow challenger
**Champion:** `Model2_v1.0`

The challenger combines the independent probability estimates from Model 2 and the opening bookmaker market.

The frozen blend is:

```text
40% Model 2
60% opening market
```

For each outcome:

```text
Blended probability =
    (0.40 x Model 2 probability)
    +
    (0.60 x market probability)
```

The challenger does not retrain or modify Model 2.  It operates as a separate shadow layer using the already-frozen Model 2 probabilities and an independently captured market snapshot.

## Challenger Selection

A development sweep was performed across Model 2 / market weights using GW1-GW5.

The strongest region was broad rather than a single sharp optimum, with approximately:

```text
35%-45% Model 2
55%-65% opening market
```

The 40% Model 2 / 60% market specification was selected and frozen within this region before prospective GW6 evaluation.

Development performance for the selected blend was:

| Gameweek    | Model 2 Accuracy | Market Accuracy | 40/60 Blend Accuracy |
| ----------- | ---------------: | --------------: | -------------------: |
| GW1         |              50% |             60% |                  60% |
| GW2         |              50% |             50% |                  50% |
| GW3         |              30% |             30% |                  30% |
| GW4         |              30% |             40% |                  40% |
| GW5         |              50% |             40% |                  50% |
| **Overall** |          **42%** |         **44%** |              **46%** |

The development sample contains only 50 matches.  The observed improvement is therefore treated as challenger evidence rather than proof that the blend is superior to the production champion.

## Prospective Market Source

From GW6 onward, the shadow challenger uses prospective bookmaker data captured through The Odds API.

Configuration:

```text
Sport: soccer_epl
Region: uk
Market: h2h
Odds format: decimal
```

For each fixture, only bookmakers supplying a complete Home / Draw / Away market are included.

Decimal prices are averaged separately across the available UK bookmaker panel:

```text
Average Home odds
Average Draw odds
Average Away odds
```

The three average prices are then converted into inverse-odds probabilities and normalised to remove the overround.

This mirrors the concept of the historical Football-Data `AvgH`, `AvgD` and `AvgA` benchmark, although the prospective bookmaker panel is not assumed to be identical to the historical Football-Data panel.

## Prospective Validation Protocol

Prospective validation begins with **GW6 of the 2026/27 Premier League season**.

The challenger weight is frozen at:

```text
Model 2 = 40%
Opening market = 60%
```

The weight must **not be retuned using GW6 or later results**.

A single official decision-point snapshot is taken for each gameweek approximately **24 hours before the first Premier League fixture of that gameweek**.

At the official T-24h snapshot:

1. refresh the gameweek fixture data
2. generate and freeze the official `Model2_v1.0` predictions
3. capture and freeze the UK bookmaker market snapshot
4. generate and freeze the `Model2_OpeningMarket_40_60_v1.0` shadow predictions

The market snapshot must not be refreshed after the official decision point for the purpose of that gameweek's prospective evaluation.

Both champion and challenger are therefore evaluated from information frozen at the same pre-match decision point.

## Shadow Challenger Pipeline

The prospective shadow workflow is intentionally separate from the production Model 2 workflow.

Market snapshot:

```text
scripts/fetch_opening_market_snapshot.py
```

Shadow prediction generation:

```text
scripts/generate_market_shadow_predictions.py
```

Shadow evaluation:

```text
scripts/evaluate_market_shadow.py
```

The shadow prediction generator consumes:

```text
Frozen official Model 2 probabilities
                +
Frozen official market probabilities
                |
                v
        40/60 probability blend
                |
                v
Frozen shadow prediction
```

It does not call or retrain Model 2.

## Snapshot Safeguards

The prospective pipeline includes controls intended to prevent accidental contamination of the live evaluation.

These include:

* official Model 2 predictions must already exist before an official shadow prediction can be generated
* the expected `Model2_v1.0` model version is validated
* the expected `Model2_OpeningMarket_40_60_v1.0` challenger version is validated
* exactly ten Premier League fixtures are expected for a standard gameweek
* fixture and team joins are validated
* probability totals are validated
* official prediction snapshots cannot be silently overwritten
* test market snapshots are kept separate from official snapshots
* test snapshots must not be used for prospective performance evaluation

## GW6 Infrastructure Test

A GW6 market-data test was performed on 24 September 2026 to validate the new pipeline before prospective evaluation begins.

The test successfully retrieved all ten GW6 fixtures and returned complete UK bookmaker coverage for the test snapshot.

The test snapshot is **infrastructure validation only**.

It is not the official GW6 market snapshot and must never be used to calculate prospective GW6 challenger performance.

The official GW6 decision-point snapshot is scheduled for approximately **12:30 UK time on Friday 9 October 2026**, 24 hours before the first GW6 fixture.

## Evaluation Metrics

Champion and challenger outcome probabilities are evaluated using:

### Outcome accuracy

Whether the highest-probability Home / Draw / Away outcome matched the actual result.

### Log loss

Measures the probability assigned to the outcome that actually occurred.

Lower is better.

### Multiclass Brier score

Measures the squared error across the full Home / Draw / Away probability distribution.

Lower is better.

Model 2 additionally produces expected goals and scoreline predictions.  Those outputs remain champion-specific and are not attributed to the market blend.

## Interpretation

The opening market is treated as an external benchmark and complementary probability signal rather than as a replacement for the football model.

GW1-GW5 showed that:

* the market was narrowly stronger than Model 2 on aggregate outcome probability metrics
* Model 2 remained stronger than the market in some individual gameweeks
* the two signals disagreed on a meaningful subset of fixtures
* a simple frozen blend produced better aggregate development-period metrics than either signal independently

Because the evidence is based on only 50 development matches, the 40/60 blend remains a **shadow challenger**.

`Model2_v1.0` remains the production champion unless future prospective evidence supports a formally governed model change.

## Model Limitations

Important limitations include:

* football outcomes contain substantial randomness
* draws remain difficult to predict
* promoted or newly observed teams can require cold-start handling
* injuries, suspensions and expected line-ups are not directly modelled
* tactical changes are not explicitly represented
* historical form can lag sudden changes in team strength
* bookmaker markets contain information not represented in the football model
* the prospective market bookmaker panel may differ from the historical Football-Data panel
* GW1-GW5 challenger evidence is based on a small 50-match development sample

Probabilities should therefore be interpreted as estimates rather than certainties.

## Model Governance Status

As of 24 September 2026:

```text
Production champion:
Model2_v1.0
Status: FROZEN

Shadow challenger:
Model2_OpeningMarket_40_60_v1.0
Status: FROZEN FOR PROSPECTIVE VALIDATION

Development period:
GW1-GW5

Prospective validation:
GW6 onward

Retuning using prospective results:
NOT PERMITTED
```

## GW6 Official Prospective Freeze — 9 October 2026

The previously scheduled GW6 freeze has **now been completed**, and the original scheduling statement above is retained as the pre-execution plan. The first fixture was due on 10 October 2026 at 12:30 UK; the T-24h target was **9 October at 12:30 UK**. Actual capture took place **later**, prior to kickoff:

- Fixture snapshot: `data/live/fixtures/fixtures_2026-10-10_2026-10-12_20261009_132546.csv` (13:25:46 UK filename timestamp; 10 fixtures).
- Champion: `Model2_v1.0`, `data/live/predictions/2026_27_gw06_predictions.csv` (13:28:29 UK; 10/10 predicted; 0 failures; 3 promoted-team cold-starts).
- Official The Odds API UK `h2h` market: `data/live/market/2026_27_gw06_opening_market_official_20261009_133237.csv` (13:32:37 UK; 20–21 bookmakers per fixture).
- Shadow: `Model2_OpeningMarket_40_60_v1.0`, `data/live/challenger_predictions/2026_27_gw06_market_shadow_predictions.csv` (13:38:21 UK; 10 matched fixtures, frozen 40/60 weighting, official snapshot).

The champion and shadow agreed on the 1X2 winner in 9/10 fixtures; the only switch was Chelsea vs Bournemouth (Model 2: away; shadow: home). **No GW6 results have been evaluated at this checkpoint.** These prospective predictions are not a reason to change the existing model or challenger parameters.

The initial official market request failed at TLS handshake with VPN disabled; enabling VPN allowed the capture to complete. For future captures, **turn on the VPN before fetching market odds**. This is an operational workaround, not a verified diagnosis of the connection failure.

The four official, immutable artefacts are in [Git commit `4efe874`](https://github.com/dhandan/football-copilot/commit/4efe87484d1f1c1e0d4789f55d58cd26870e3589). The late-versus-planned snapshot timing is explicitly acknowledged. **Production champion remains `Model2_v1.0`; shadow remains `Model2_OpeningMarket_40_60_v1.0`. No retuning from GW6+ evidence.**

