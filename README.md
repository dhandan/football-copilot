# Football Copilot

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

## General AI Match Analyst — restoring the original objective (December 2026)

[Setup and architecture](docs/AI_GENERAL_MATCH_ANALYST.md) · [PR #49](https://github.com/dhandan/football-copilot/pull/49). When a local Qwen model or explicitly authorised private Groq is configured, the **main browser application** now exposes **AI general match analyst (experimental)**. Unlike the earlier keyword-matched facts-first route, the LLM **interprets** historical football questions into a constrained typed plan (ranking and grouping, season comparisons, records, goal/clean-sheet metrics, longest result streaks), and Python/DuckDB **executes** it against the loaded 2021/22–2025/26 match data. Verified source rows, season scope and query filters accompany every result; SQL code, unknown columns, unrecorded player/minute events and writes are rejected. The prior facts-first experience and prediction system remain available. **This is an experimental agent path, not a claim that an LLM has already passed arbitrary human questions.** A separately recorded actual local-Qwen shadow test will measure that; do not confuse mocked planner tests with real model understanding.


## V2 natural-language answer fidelity and offline timing — 15 December 2026

[Latest/most-recent last-N intent and metric-faithfulness regression](docs/v2/NATURAL_LANGUAGE_WINDOW_RELIABILITY_2026-12-15.md). Facts-first V2 now recognises “most recent ten” and “latest five” as explicit match windows without confusing an historical last-N question with a full 38-match season. Also protects defensive wording from a generic comparison-lead override. The original 40-case benchmark now records per-case **offline final-turn latency** (median/P95/max), explicitly **not** a hosted browser or Groq measurement. New factual and conversational regression cases cover year/team/window follow-ups and unsupported requests. Existing default Streamlit route, model roles, frozen gameweeks and free/local-first design are unchanged. V2 issue #11 remains open for real-user and hosted quality readiness.


## Adaptive v1.0 formally retired before GW16 — 15 December 2026

[Issue #41 decision and exact 80-fixture evidence](docs/model_governance/ADAPTIVE_V1_RETIREMENT_2026-12-15.md): retire the active weekly adaptive shadow from GW16. Across 80 same fixtures, adaptive and fixed 40/60 agreed on **80/80** 1X2 choices (both 36/80 correct), while adaptive's LL/Brier were marginally worse. The original GW8–GW15 80-match data remain immutable and the comparison stays available. **GW16+ runs three active forecast comparisons**: Model2 benchmark, fixed 40/60 provisional primary and market-only external comparator. No blend retuning, model promotion, or changed historical result. The original ≥56% OOT hurdle remains unmet.


## Unified gameweek release process — 15 December 2026

The [five-stage reusable official workflow](docs/gameweeks/UNIFIED_RELEASE.md) is implemented under [issue #8](https://github.com/dhandan/football-copilot/issues/8): source-safe freeze, complete FPL results, independent external verification, four-way scoring and immutable cumulative roll-forward. Each stage creates an audited GitHub PR and refuses incomplete or duplicate releases. This is **infrastructure**, not a completed GW16 official capture. The external provider check remains strictly fail-closed; ESPN was inaccessible and an alternative independent feed was 3/10 matches short for the archived GW15 live check. No new model promotion, tuning or past forecast updates. Original adaptive v1.0 remains unpromoted pending #41.


**New paired marginal-value evidence:** Over GW6–GW15, fixed 40/60 and market-only selected the **same 1X2 class in 94/100 games**; the six changed picks produced two additional correct decisions and two regressions (**zero net gain over market**). Fixed and Model2 agreed 91/100; fixed was right on five of nine disagreements vs Model2's one (**net +4 correct**). Adaptive v1.0 and fixed 40/60 agreed on **all 80/80** eligible 1X2 picks, and adaptive's cumulative LL/Brier were slightly worse. This motivates a [documented retain/retire adaptive decision before GW16](https://github.com/dhandan/football-copilot/issues/41), not retrospective tuning or promoting market-only. [Full exact paired analysis](docs/gameweeks/GW15.md#new-analysis--incremental-decision-value-not-another-accuracy-table).

## GW15 postmatch complete — 15 December 2026

[**GW15 complete independent postmatch report**](docs/gameweeks/GW15.md): ten genuinely finished FPL matches, independently corroborated 10/10 by two complete published matchweek scoreboards and 10/10 Football-Data E0 CSV fixtures. All four unchanged pre-match 1X2 methods scored **5/10 (50%)**; Model 2 best **weekly** probability quality (Log Loss **1.025711**, Brier **0.608470**). The market-only **external comparator** still leads GW6–GW15 cumulative probability quality at **47/100**, LL **1.037610**, Brier **0.623638**; fixed 40/60 provisional primary **47/100**, LL **1.061620**, Brier **0.639494**; Model 2 **43/100**. Adaptive is only eligible GW8–GW15: **36/80**, no incremental accuracy above fixed/market on the same 80. **29 draws in 100** comparable fixtures, zero argmax draw selections: old H03 limitation, not a licence to retune. No weights, frozen forecasts, market-only role or prior GW outcome evidence changed. [Successful postmatch audit](https://github.com/dhandan/football-copilot/actions/runs/49505618635), 380 cumulative fixture-by-approach rows, 15-gameweek tracker, dynamic GW data freshness in V2 headless UI and 40-question regression. **Next:** actual reusable parameterised pre/post GW pipeline to prevent stale-GW script/test failures, not another speculative model variant.


## GW15 pre-match frozen forecasts — 11 December 2026

[GW15 official four-model pre-match journal](docs/gameweeks/GW15.md): all ten fixtures independently checked and frozen at **09:46 GMT on Friday 11 December**, **29.23 hours before** Saturday's earliest **15:00 GMT** kick-off; all ten satisfy the T−24 target. Live UK h2h market prices from 20–21 bookmakers per match were captured at that time (not guaranteed opening odds). All ten 1X2 picks agree between Model 2, market-only comparison, fixed 40/60 provisional primary and adaptive shadow; eight separate Model 2 modal 1–1 scores should **not** be confused with draw picks (0/10 1X2 draws). Three fixtures involve documented promoted-team cold starts. [Successful immutable freeze run](https://github.com/dhandan/football-copilot/actions/runs/48756884887). Outcomes/evaluation remain pending and no prediction settings or old frozen files have changed.


## V2 real-world question acceptance — 7 December 2026

[40 realistic source-backed V2 questions evaluated](docs/v2/REALWORLD_ACCEPTANCE_2026-12-07.md): **40/40 expected behaviours observed**, comprising **34/40 fully answered** (85% of this specifically selected set) and **6/40 honestly unsupported** (15%). Test categories include 2026/27 recent form through GW14, trends and opponent context, historical seasons and H2H, multi-turn context switches and safety boundaries. A safe unsupported response is explicitly **not** credited as answered. The entire scored case list, expected routes, source-evidence checks and downloadable CI artifacts are linked in the retrospective. Existing headless production/private Streamlit tests and all frozen GW11/12/14/H03 safeguards passed. **Private/controlled V2 remains appropriate; hosted browser/Groq and unseen-user generalisation have not been measured.** The frozen prediction system, market-only external comparator and product default are unchanged. [PR #37](https://github.com/dhandan/football-copilot/pull/37).


## V2 current-season freshness and real Streamlit acceptance — 7 December 2026

The V2 facts-first football conversation route reads verified, complete 2026/27 gameweek result CSVs, **including archived GW14**, for last-N form, attacking/defensive comparisons, venue splits and trends. [End-to-end GW14 acceptance tests](tests/test_v2_gw14_freshness_e2e.py) independently calculate Chelsea, Liverpool and both Manchester clubs' last ten games from source fixture files, then submit actual questions to the production and private-preview Streamlit chats. Answers now identify the **latest archived completed gameweek, last match date and verified result-snapshot timestamp** directly in user-visible prose, and explicitly say **not a live feed**. If last-N requires 2025/26 matches, their count is stated instead of implying all matches came from 2026/27. Historical 2023/24 comparisons remain season-isolated.

A source audit found that GW10 has an incomplete `ResultTimestamp` cell despite finished valid football results. The update prevents this metadata gap from silently deleting verified matches from current form; missing timestamp values are not invented. A stale source remains stale until the next actual completed GW is ingested. No predictive model, market-only benchmark role, frozen forecast, historical DuckDB record or Streamlit default was changed. [PR #36](https://github.com/dhandan/football-copilot/pull/36).


## V2 full historical-season analysis — 7 December 2026

Football Insight Copilot V2 supports [fully reconciled historical Premier League comparisons](docs/V2_LANGGRAPH_STATUS.md): ask `Compare Arsenal and Liverpool across the whole 2023/24 season`, `How did they perform at home and away?`, or `What was their head-to-head in 2023/24?`. Deterministic, read-only DuckDB tools reconcile a 20-club/38-match completed league season, the individual teams' full-season records, both 19-match venue splits and two reciprocal H2H fixtures before showing exact point/goal/venue/meeting tables. Natural follow-ups retain the season and teams. Missing or incomplete evidence fails closed. Explicit last-N requests remain last-N; no silently mixed seasons, invented data, or new model calculations. [PR #35](https://github.com/dhandan/football-copilot/pull/35) · [V2 tracked delivery](https://github.com/dhandan/football-copilot/issues/11). Forecasts/model governance and app default unchanged.


## V2 historical-season comparisons — 7 December 2026

[Season-scoped V2 form comparisons](docs/V2_LANGGRAPH_STATUS.md) now use the existing read-only Premier League DuckDB statistics, not current-season snapshots, when a user explicitly asks, for example, `Compare Arsenal and Liverpool's goals scored over their last ten matches in 2023/24`. A short follow-up such as `What about Chelsea?` retains the **2023/24 season and ten-match window**; `in 2024/25` explicitly switches season and `in the current season` resets to the actual completed 2026/27 results. Historical source and season appear in the answer, with the existing independent verification guard. The bounded route intentionally leaves season-filtered H2H, historical home/away splits and full-season tables to existing legacy capabilities rather than inventing them. No changes to frozen forecasts, prediction modelling or product default. [PR #34](https://github.com/dhandan/football-copilot/pull/34).


## V2 conversational continuity fix — 7 December 2026

[Football Insight Copilot V2 now keeps genuine follow-up context](docs/V2_LANGGRAPH_STATUS.md): ask for Arsenal's last seven matches, then `What about Chelsea?` and the same seven-match window and attacking/defensive focus carry across **without carrying Arsenal's data into Chelsea's answer**. `And Liverpool?` works as an abbreviated team switch. Explicit new windows/focus override prior settings; new unrelated questions and other conversations cannot borrow the previous team's scope. Explicit prior-season and future-prediction requests use the existing legacy V2 route instead of being falsely answered with current-season form. Existing Python/DuckDB evidence and independent answer audit remain sources of football facts; no LLM is trusted to invent numbers. Eight scenario regressions accompany [PR #33](https://github.com/dhandan/football-copilot/pull/33) and the [successful V2 tests](https://github.com/dhandan/football-copilot/actions/runs/47886182171). No model or market benchmark changes; app default remains untouched.


## GW14 independently corroborated post-match evaluation — 7 December 2026

[Full GW14 retrospective and ten finished match-by-match comparisons](docs/gameweeks/GW14.md): all ten original FPL scores matched two independently published full-round scoreboards ([RTÉ](https://www.rte.ie/sport/results/soccer/premier-league/36781/results/?page=1) and [All Football](https://m.dongqiudi.com/en/round/27502-14)), with the [provenance and 10-score external manifest](reports/gw14_independent_results_manifest.json) archived. Football-Data.co.uk E0 **did not yet list any GW14 fixture** at verification and is **not** claimed as a verifier. Man United–Coventry **FPL match #137** was rescheduled from **Sat 5 Dec 15:00 GMT to 16:35 GMT**; the recorded immutable original forecast was captured on Fri 4 Dec 09:53 GMT and precedes both times. No pre-match file was rewritten.

GW14 same-ten-fixture results: **Model 2 1/10 (10%)**, **market-only 2/10 (20%)**, **fixed 40/60 2/10 (20%)**, **adaptive v1.0 2/10 (20%)**. **Five actual draws**; all four picked zero modal 1X2 draws. Model 2's two modal exact 1–1 hits (Brentford–Man City and Tottenham–Arsenal) were *not* successful 1X2 picks. Market-only led proper probability scores (Log Loss **1.25228**, Brier **0.76452**). [GW14 scored rows](data/live/evaluations/2026_27_gw14_four_way_summary.csv).

Exact GW6–GW14 prospective **90 fixtures**: Model 2 **38/90 (42.22%)**, market-only **42/90 (46.67%)**, fixed 40/60 **42/90 (46.67%)**; **26 actual draws, zero modal draw picks**. Adaptive is comparable on GW8–GW14 **70 fixtures only**, all four methods **31/70 (44.29%)** except Model 2 **30/70 (42.86%)**. [90/70 cumulative scores](data/live/evaluations/2026_27_gw06_gw14_comparable_summary.csv) · [14-week tracker](data/live/evaluations/2026_27_season_performance.csv). **Decision:** all our model roles and frozen settings unchanged, market-only remains **external comparison**, not a proposed replacement. No retrospective tuning or new independent-data speculation; emphasise deterministic V2 conversational insights and reliable follow-ups. [Successful source-verification and scoring workflow](https://github.com/dhandan/football-copilot/actions/runs/47884076463).


## GW14 official pre-match release — 4 December 2026

**All ten fixtures are prospectively frozen** at **09:53 GMT Friday 4 December**, with the first kickoff **Chelsea v Liverpool, Saturday 5 December 12:30 GMT**. Lead **26.61h**, so **10/10 meet T−24** with **no timing exception**. The live UK odds snapshot includes **19–20 bookmakers per fixture**, is genuinely captured before kickoff and is not guaranteed to represent opening prices. [GW14 full four-way picks and probability table](docs/gameweeks/GW14.md) · [successful immutable release workflow](https://github.com/dhandan/football-copilot/actions/runs/47310633162) · [GW14 lifecycle issue #30](https://github.com/dhandan/football-copilot/issues/30).

We continue **unchanged Model 2** as own statistical benchmark, **fixed 40% Model 2 / 60% UK market** as provisional primary, **adaptive v1.0** as unpromoted experiment and **market-only strictly as external comparator**, not a candidate replacement. No predictor enhancements or reweighting. H03 has completed its final draw discrimination investigation with a NO-GO for another same-input challenger. Active development emphasis returns to trustworthy V2 conversational analytics and the full Football Insight Copilot, while compulsory weekly frozen forecasting/retrospectives continue. **GW14 results not yet scored.**


## H03 final draw diagnostic (4 December 2026)

[Reproducible final H03 report](reports/h03_final_draw_diagnostic/REPORT.md) compares 1,100 previously reused historical fixtures with 80 independent prospective frozen fixtures, without pooling or altering forecasts. The fixed 40/60 assigned **254.3 expected draws versus 268 historical actuals**, and **19.2 expected versus 21 prospective actuals**, despite **zero draw top-class selections**. Draw AUC was **0.543 historical**, **0.591 prospective** (exploratory 95% CI 0.452–0.731): weak draw discrimination, not zero draw probability. Market-only remains the stronger probability comparator; **NO-GO for another same-input draw challenger**, pending genuinely independent point-in-time information. [Full details and guardrails](docs/experiments/H03_DRAW_DISCRIMINATION.md).


## Current release: GW13 independently verified and evaluated (4 December 2026)

All ten [GW13 results](data/live/results/2026_27_gw13_results.csv) were verified from FPL against the original locked fixtures; **nine** also matched Football-Data.co.uk and **Tottenham 1–1 Fulham** was independently cross-checked with [Sky Sports](https://www.skysports.com/football/tottenham-hotspur-vs-fulham/559573), as the independent CSV did not yet contain that fixture. [GW13 four-way scoring](data/live/evaluations/2026_27_gw13_four_way_summary.csv): **all four methods 6/10 (60%)**, market-only best Log Loss **0.92934** and Brier **0.54950**; four actual draws, none selected. [Full retrospective](docs/gameweeks/GW13.md) documents forecast integrity, source limitations, goal errors, cold starts and disagreement.

[Exact GW6–GW13 prospective comparison](data/live/evaluations/2026_27_gw06_gw13_comparable_summary.csv) on **80 identical fixtures**: market-only **40/80 (50%)**, unchanged fixed 40/60 **40/80 (50%)**, Model 2 **37/80 (46.25%)**. Market-only has better Log Loss and Brier than fixed 40/60 across the 80. Adaptive was eligible only GW8–GW13 (**29/60 = 48.33%**, tied with all methods on that window). **Decision:** do not promote or reweight retrospectively; fixed 40/60 remains *provisional* for continuity, with research priority on draw discrimination and preregistered evaluation of market-only leadership. The independent original 1,100-match historical reference remains **594/1,100 = 54.00%** versus target **616/1,100 = 56.00%**. [Verification and scoring workflow](https://github.com/dhandan/football-copilot/actions/runs/47303825495).


## Current pre-match release: GW13 frozen (1 December 2026)

The [GW13 official pre-match journal](docs/gameweeks/GW13.md) records all ten 2026/27 Matchweek 13 fixtures and four same-fixture H/D/A approaches, captured **1 December at 09:09 GMT before any kickoff**. The first fixture, Coventry City v Ipswich (20:00 GMT), had **10.85 hours** lead; **9/10** fixtures met T−24. This user-authorised exception applies only to the lead-time target, not to forecast integrity. The live UK Odds API capture used **18–19 bookmakers per fixture**; it is not necessarily an opening price. Immutable [Model 2](data/live/predictions/2026_27_gw13_predictions.csv), [fixed 40/60 provisional primary](data/live/challenger_predictions/2026_27_gw13_market_shadow_predictions.csv) and [adaptive shadow](data/live/challenger_predictions/2026_27_gw13_adaptive_confidence_v1.csv) remain unchanged. **Results/scoring are pending**. [Successful official workflow](https://github.com/dhandan/football-copilot/actions/runs/46613510466) · [GW13 lifecycle issue #26](https://github.com/dhandan/football-copilot/issues/26).


## Current release: GW12 independently verified and evaluated (30 November 2026)

All [ten GW12 final scores](data/live/results/2026_27_gw12_results.csv) were independently cross-checked between Fantasy Premier League and Football-Data.co.uk. [GW12 four-way scoring](data/live/evaluations/2026_27_gw12_four_way_summary.csv) used the **immutable** 27 November 10:29 GMT pre-kickoff forecasts: **Model 2 4/10, market-only 4/10, fixed 40/60 4/10, adaptive 4/10**. The fixed 40/60 had the best GW12 Log Loss (1.14364), while Model 2 had the best multiclass Brier (0.69678).

The [full GW12 retrospective](docs/gameweeks/GW12.md) covers the three missed draws, nine Model 2 modal 1–1 selections (one exact hit), promoted-team cold starts, two model/market disagreements and confidence diagnostics. The previously authorised **T−24 exception** remains explicit: 9/10 forecasts met the 24-hour target; all ten were frozen before kickoff.

The exact [GW6–GW12 cumulative scorecard](data/live/evaluations/2026_27_gw06_gw12_comparable_summary.csv) covers **70 identical prospective matches**: fixed 40/60 **34/70 (48.57%)**, market-only **34/70 (48.57%)**, Model 2 **31/70 (44.29%)**. Market-only leads both Log Loss and Brier over the 70. Adaptive has a distinct GW8–GW12 window of 50 fixtures. The unchanged 40/60 remains the **provisional operational primary**, not statistically confirmed or reweighted. The original 1,100-match historical target is still 54% → at least 56%.

The [season-performance tracker](data/live/evaluations/2026_27_season_performance.csv) now includes GW11 and GW12, and [GW12 lifecycle issue #24](https://github.com/dhandan/football-copilot/issues/24) records audit status. GitHub Projects board fields could not be updated with the current permissions; that limitation remains open.





![Football Copilot](docs/images/football-copilot-social-preview.jpg)

Football Copilot is a personal AI and analytics experiment I built to deepen my practical understanding of how modern agentic AI applications work end-to-end.

Rather than using an orchestration framework such as LangChain or LangGraph, I built the core components from first principles to understand what is happening underneath the abstraction layer.

The project combines:

- local LLM inference with Qwen and Ollama
- deterministic tool routing
- conversational football analytics
- DuckDB
- Streamlit
- predictive modelling
- walk-forward validation
- model challenger testing
- historical bookmaker market benchmarking

I chose Premier League football as the domain because it provides a practical environment for experimenting with both conversational analytics and probabilistic prediction.

The objective was not simply to build a chatbot.  It was to understand where an LLM adds value, where deterministic analytics should remain in control, and how statistical models can be exposed through a conversational interface.

## What it demonstrates

Football Copilot demonstrates an end-to-end AI and analytics workflow:

```text
Natural-language question
        ↓
Intent detection
        ↓
Deterministic router / LLM tool calling
        ↓
Trusted analytical or prediction tool
        ↓
Structured result
        ↓
LLM explanation
        ↓
Streamlit visualisation
```

## LangGraph V2 milestone — evaluated experimental mode (23 October 2026)

V2 is available as an **opt-in Streamlit sidebar mode**, not the default chatbot.  It uses local Qwen3 0.6B for planning, structured Pydantic tool contracts, bounded LangGraph tool execution, session-scoped memory, and grounded answer synthesis with factual fallback.  Qwen3 4B remains available for configuration, but automatic light/heavy switching is not implemented.

Local verification: **16/16 unit tests**, **7/7 offline** and **7/7 live** multi-turn acceptance scenarios passed.  Some live answers required a factual fallback, response times remain material on CPU, and V2 currently supports only three specialist tools.  Legacy chatbot parity is not yet achieved.

Full findings, repeatable commands, limitations and prioritised next steps: [V2 milestone report](docs/V2_LANGGRAPH_STATUS.md).  Preserved snapshot branch: `checkpoint/v2-langgraph-evaluated-2026-10-23`.  [V2 tracking issue #11](https://github.com/dhandan/football-copilot/issues/11) stays open.

## Current direction: AI engineering first (23 October 2026)

Football Copilot is primarily a **zero-cost, hands-on AI/LLM engineering side project**. The weekly match prediction process is a supporting product capability, not the main development backlog.

- **Primary focus, V2:** Extend the working Qwen/Ollama, Streamlit, DuckDB and deterministic-tool system with one genuinely multi-step agent workflow, local LangGraph only if it adds value, structured tool contracts and a small repeatable offline evaluation set. [V2 issue #11](https://github.com/dhandan/football-copilot/issues/11).
- **Next, V3:** Simple reproducible local runtime, replaceable LLM interface and targeted Dockerisation if beneficial; no paid hosting or LLM dependencies. [V3 issue #12](https://github.com/dhandan/football-copilot/issues/12). The separate [free public demo #9](https://github.com/dhandan/football-copilot/issues/9) remains lower priority.
- **Prediction modelling:** Keep the existing GW-by-GW release, prospective scoring and evidence-based challenger decisions as a bounded routine, not a full-time research programme. Do not rerun failed historical hypotheses.
- **V4 Fantasy Premier League Copilot:** Parked, not an active workstream.

**Cost ceiling: £0 ongoing additional cost.** Reuse local Ollama/Qwen and open-source software; do not introduce paid inference, hosted observability or subscription tooling. Only one active AI development change at a time. Keep the existing application and frozen forecasts working.

## Project Objective

The project had two main objectives.

### Part 1: Conversational football analytics

Allow a user to ask natural-language questions such as:

- How did Liverpool perform in 2025/26?
- Show Liverpool's last 10 matches.
- Compare Liverpool and Arsenal in 2025/26.
- Compare Liverpool's home and away performance.
- Show the Premier League table.

The LLM does not calculate these statistics itself.

Football Copilot routes the request to deterministic analytical tools that query the local football data and returns the result conversationally.

### Part 2: Predictive football analytics

Extend Football Copilot to estimate the probabilities of future match outcomes.

Example:

```text
Liverpool vs Arsenal

Liverpool win probability
Draw probability
Arsenal win probability

Expected goals
Most likely scorelines
```

## Football Copilot in Action

### Conversational analytics

![Football Copilot team comparison](docs/images/team-comparison.png)

### Statistical match prediction

![Football Copilot match prediction](docs/images/match-prediction.png)

## Architecture

Football Copilot separates conversational AI from the analytical and predictive calculations.  The LLM interprets and explains, while trusted Python tools and statistical models produce the underlying results.

```mermaid
flowchart TD
    A["User<br/>Natural Language Question"] --> B["Streamlit<br/>Conversational Interface"]

    B --> C{"Intent Router"}

    C -->|"Recognised analytical intent"| D["Deterministic Routing"]
    C -->|"Conversational / ambiguous intent"| E["Qwen LLM<br/>via Ollama"]

    E --> F["Tool Calling"]
    D --> G["Football Tools"]
    F --> G

    G --> H{"Request Type"}

    H -->|"Historical Analytics"| I["Analytics Engine<br/>Python"]
    H -->|"Match Prediction"| J["Production Model 2<br/>Enhanced Poisson"]

    I --> K["DuckDB<br/>Premier League Data"]
    J --> L["Historical Features<br/>Form, Venue & Team Strength"]

    K --> M["Structured Analytical Result"]
    L --> N["Probabilities, xG<br/>& Scorelines"]

    M --> O["Conversational Explanation<br/>& Visualisation"]
    N --> O

    O --> B
```

## Getting Started

Football Copilot can be run directly from a clean clone of the repository.  The runtime data and frozen production model required by the application are versioned with the project, so rebuilding the modelling pipeline is not required for normal use.

### Prerequisites

- Git
- Python 3.13
- Ollama
- Qwen3 4B (`qwen3:4b`) for conversational AI functionality

Install Ollama separately, then download the local language model:

```bash
ollama pull qwen3:4b
```

### Clone the project

```bash
git clone https://github.com/dhandan/football-copilot.git
cd football-copilot
```

### Create a virtual environment

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure live fixture, result and market ingestion

The core Football Copilot application can run from a clean clone without external football-data or market API keys.

The live 2026/27 prediction workflow uses the football-data.org API to retrieve current Premier League fixtures and completed results.  The prospective market-shadow workflow additionally uses The Odds API to capture bookmaker market probabilities.

To use the live ingestion workflows, create a local `.env` file in the project root containing:

```text
FOOTBALL_DATA_API_KEY=your_api_token_here
ODDS_API_KEY=your_odds_api_key_here
```

`FOOTBALL_DATA_API_KEY` is required by the live fixture and result ingestion scripts:

```text
scripts/fetch_live_fixtures.py
scripts/fetch_gameweek_results.py
```

`ODDS_API_KEY` is required by the prospective market snapshot script:

```text
scripts/fetch_opening_market_snapshot.py
```

The frozen market-shadow workflow additionally uses:

```text
scripts/generate_market_shadow_predictions.py
scripts/evaluate_market_shadow.py
```

The prospective market source is The Odds API using UK-region decimal 1X2 (`h2h`) bookmaker odds.  Complete Home / Draw / Away prices are averaged across the available bookmaker panel and converted to normalised no-vig probabilities.

The `.env` file is intentionally excluded by `.gitignore` and must remain local to each development environment.  When moving between machines, such as Windows and macOS, create the `.env` file separately on each machine.

The repository includes `.env.example` documenting the required environment-variable names without containing real credentials.

**Never commit an API token, `.env` file, or other secret to Git.**  Only the environment-variable names and setup instructions belong in the repository.

You can verify that both API keys have been loaded without displaying either secret:

```bash
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('Football-data API key loaded:', bool(os.getenv('FOOTBALL_DATA_API_KEY'))); print('Odds API key loaded:', bool(os.getenv('ODDS_API_KEY')))"
```

A correctly configured environment returns:

```text
Football-data API key loaded: True
Odds API key loaded: True
```

### Validate the installation

Football Copilot includes a validation gate that checks the required runtime artefacts, database integrity and core analytics functions:

```bash
python scripts/validate_project.py
```

A successful installation ends with:

```text
FOOTBALL COPILOT VALIDATION PASSED
```

### Run Football Copilot

Ensure Ollama is running, then start the Streamlit application:

```bash
streamlit run app/streamlit_app.py
```

Streamlit will provide the local URL for Football Copilot.

### Rebuilding the modelling pipeline

A normal installation does **not** require the historical data or production model to be rebuilt.

For development work that deliberately regenerates the data, features and frozen production model, use:

```bash
python scripts/build_project.py
```

This is the full regeneration pipeline and may retrieve source data from external providers.  Run it only when intentionally rebuilding the project artefacts rather than as part of normal setup.

### Design principle

The LLM is **not the source of truth for football statistics or predictions**.

Football Copilot uses the LLM for natural-language interpretation and explanation, while deterministic analytical tools and the statistical prediction model perform the calculations.

This architecture reduces the risk of hallucinated statistics while retaining a conversational user experience.
