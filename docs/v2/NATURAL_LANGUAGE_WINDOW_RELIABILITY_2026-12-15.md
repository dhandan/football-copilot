# V2 conversational analytics — natural-window reliability increment

**Date:** 15 December 2026  
**Tracking:** [Issue #11](https://github.com/dhandan/football-copilot/issues/11) / [PR #46](https://github.com/dhandan/football-copilot/pull/46)  
**Status:** Targeted deterministic route and real-source regression suite; NOT general V2 promotion.

## Avoided duplication

Already shipped before this PR: two-team current-season recent form and trends,
properly labelled freshness from complete gameweeks, explicit last-N historical
comparison, 38-match full-season comparisons, 19/19 venue splits, reciprocal
historical H2H, team/year/window follow-ups, 40-question source-led benchmark
(34 genuine supported answers and six honest limitations), production Streamlit
headless acceptance and model/source integrity regression. These are **not**
reimplemented here.

## Newly identified routing gap

A fan naturally asks *"Compare Arsenal and Liverpool over their most recent
10 matches"* or *"Show Chelsea's latest five games"*. The deterministic
window parser previously recognised **last**, **past**, **previous**, **those**
and **these**, but not **latest** or **most recent**. Consequently even when
the correct ten-match records existed, the V2 form-only route could decline
the answer. More seriously, for a question such as *"Compare Arsenal and
Liverpool's most recent ten games in 2023/24"*, a separate historical
whole-season router did not recognise an explicit last-N window and could
produce a **38-match full-season comparison** that was correct in isolation
but **not what the user asked for**.

The fix changes the existing two deterministic routing checks together.
It does **not** fabricate a default window for open-ended requests or add
any LLM interpretation. The original season/match-count and source checks
still apply. Only the lexical window aliases change; all numeric work remains
in the original typed read-only football tools.

## Metric-intent defect found by the new test suite

A request **"Compare Man City and Man United defensively in their latest six
matches"** correctly retrieved audited six-match goals-conceded evidence, but
the answer's first paragraph was overwritten by a generic combined
points/attack/defence summary. The reason was a word-boundary check in the
existing `general_comparison_lead` that matched "defensive" but not
"defensively". The regression forced the first paragraph to honour the
specified defensive intent. This is an **answer usefulness and fidelity**
correction, with **no numeric or model changes**.

## New source-backed acceptance bank

`tests/test_v2_natural_window_paraphrases.py` adds 17 named cases not present
in the originally preregistered 40-question benchmark. The bank covers:

- One-/two-team queries with **latest**/**most recent**, numeric and spelled
  out windows, defence, attack and promoted/current team names.
- Exact 2023/24 and 2024/25 last-N records, rejecting the incorrect
  full-season route or current 2026/27 scope.
- Changing the window, season and team in a multi-turn thread without
  changing unrelated properties or carrying prior team names into answers.
- Other-thread isolation, unsupported open requests, out-of-bound 31-match
  requests and non-verified future predictions.
- Actual archived source evidence for **Played**, `W+D+L=Played`,
  `3W+D=Points`, exact named teams, selected window and historical season.
- Zero online inference requests for recognised deterministic intents.

These are *developer-selected previously untested paraphrases*, not a random
user study. Passing 17/17 means those exact behaviours are covered in CI;
it does not establish generalisation to unseen football language, quality
of live Groq synthesis, low latency in a hosted browser or deployment readiness.

## Reproducible offline latency measurement

The unchanged 40-question factual acceptance bank now records **final-turn
wall-clock duration in milliseconds for each case** and total thread duration
where a context seed is required. The JSON/Markdown report includes
**median, nearest-rank P95 and maximum** of valid final turns (excluding
cases that failed before a final question). The measurements run on a GitHub
runner and **are not a real-user/browser latency benchmark**; they deliberately
exclude Groq/Qwen inference, network variability and UI rendering.
No unsupported model quality or cloud-performance claim follows from these
timings. A three-case test guards the median/P95 arithmetic and missing
data handling. This is a measurement foundation for later hosted use,
not an artificial performance pass threshold.

## Verification and remaining acceptance

Run `python -m unittest tests.test_v2_natural_window_paraphrases -v` and
`python -m unittest discover -s tests -v`; the existing production smoke
workflow now includes the former explicitly and the unchanged 40-question
benchmark separately. No current or historical match, prediction, odds,
adaptive or market comparison files are changed. No paid model or service is
introduced. Keep Streamlit's default route unchanged.

For actual V2 general-production readiness, collect real human-originated
questions from the hosted experience, test source fidelity and follow-up
state across them, record P50/P95 latency and failed generated synthesis,
and review user-visible clarity/completeness independently of these frozen
developer-created cases. The existing #11 issue remains In Progress.
