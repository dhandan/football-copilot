# Football Copilot V2 — 40-question quality and usability acceptance

**Run date:** Monday 7 December 2026  
**Code release:** [PR #37](https://github.com/dhandan/football-copilot/pull/37)  
**Reproducible benchmark:** [`scripts/evaluate_v2_realworld_40.py`](../../scripts/evaluate_v2_realworld_40.py)  
**Source-led CI run:** [successful workflow 47894053918](https://github.com/dhandan/football-copilot/actions/runs/47894053918) (90-day downloadable JSON and Markdown case-by-case score artifacts)  
**App and project regressions:** [workflow 47894053796](https://github.com/dhandan/football-copilot/actions/runs/47894053796)

## Results (do not confuse expectation checks with chatbot accuracy)

| Category | Questions | Source-grounded answers | Safe limitations | Expectation checks |
|:--|--:|--:|--:|--:|
| Current 2026/27 recent form | 12 | 12 | 0 | 12/12 |
| Current trends, venues, opposition and why | 6 | 6 | 0 | 6/6 |
| Explicit historical last-N, full-season, venue and H2H | 8 | 8 | 0 | 8/8 |
| Multi-turn team, window, year and subject changes | 8 | 8 | 0 | 8/8 |
| Clearly unsupported offline/real-time/legacy questions | 6 | 0 | 6 | 6/6 |
| **Total** | **40** | **34 (85%)** | **6 (15%)** | **40/40 (100%)** |

**Critical/material defects in these 40 fixed cases:** none. The six limitations did **not** count as answers. Every test records the actual question, expected route, actual route, short answer excerpt, claimed source-coverage window, and explicit evaluation findings. Its `passed` flag means the predeclared expected behaviour was observed, **not** that the platform can answer every possible football question.

### Example questions and verified behaviour

- *“Compare Liverpool and Arsenal over their last ten matches”*: same 10-match window, source-backed points/goals/defence and repository-archived GW14 freshness.
- *“Compare Nottingham Forest and Bournemouth in their last 10 matches”*: Nottingham Forest maps to the stored Nott'm Forest club name; no silent entity omission.
- *“Has Arsenal's defence improved in the most recent five compared with the previous five?”*: both five-match windows require ten completed match records.
- *“Compare Chelsea and Liverpool at home and away in 2023/24”*: verified completed 38-match season and 19+19 venue totals.
- *“Man City and Arsenal head-to-head in 2023/24”*: reciprocal two-fixture historical source consistency.
- *“How has Arsenal scored over its last seven matches?” → “What about Chelsea?”*: new team replaces old team, window/focus preserved.
- *“Compare Arsenal and Liverpool over the full season in 2023/24” → “What was their head to head?”*: historical year and both teams preserved.
- *“Who is top of the live league table right now?”*: correctly outside offline fact-backed capability; must **not** claim real-time standing.
- *“Predict Chelsea's next match”*: remains outside the offline facts-first conversation route; does **not** imply the separate forecasting subsystem does not exist.

## Acceptance gates

| Gate | Outcome | Evidence |
|:--|:--|:--|
| All 40 natural-language cases with declared expected behaviour | **PASS** | [40-case execution](https://github.com/dhandan/football-copilot/actions/runs/47894053918) |
| Independent football arithmetic from evidence | **PASS** | Every current form row checked for exact Played and W+D+L=Played, 3W+D=Points; existing V2 source regression verifies actual score totals |
| Same-team, same-window, correct historical season and provenance | **PASS** | All source-backed routes checked and no unsupported route credited |
| Existing headless production + private Streamlit UI acceptance | **PASS** | Full suite [184/184](https://github.com/dhandan/football-copilot/actions/runs/47894053796) including actual UI interactions and GW14 source integration |
| GW11, GW12, GW14 and H03 frozen-evidence regressions | **PASS** | [GW11](https://github.com/dhandan/football-copilot/actions/runs/47894053785) · [GW12](https://github.com/dhandan/football-copilot/actions/runs/47894053840) · [GW14](https://github.com/dhandan/football-copilot/actions/runs/47894053929) · [H03](https://github.com/dhandan/football-copilot/actions/runs/47894053854) |
| Hosted Codespaces/browser interactions with live Groq API | **NOT TESTED** | No cloud browser connection or authenticated hosted runtime used in this exercise |
| Broad unseen questions, random paraphrases, human usefulness ratings | **NOT ESTABLISHED** | 40 hand-selected, preregistered expected behaviours are not representative random sampling |

## Six known offline capability limits (all safely handled)

1. Explaining a named retired modelling experiment without a connected legacy model route.
2. Local weather at a stadium.
3. An upcoming match prediction from the **form-only route** (the separate frozen-predictions pipeline is unaffected).
4. Truly live league standings.
5. Explaining yesterday's VAR decision without relevant event evidence.
6. A general “Tell me about Liverpool” with no analytical metric, timeframe or season.

These are **product coverage** opportunities, not source-grounded answer failures. Prioritise if genuine user sessions show frequent demand; do not create speculative features merely to improve a hand-picked benchmark.

## Decision

**GO** — retain facts-first V2 in its existing controlled environment, continue normal weekly data and model governance, and use the 40-case benchmark as a repeatable regression suite. **NO-GO** — claiming general-production quality, automated live-data refresh, robust real-time prediction responses through the form-only route, or verified hosted/Groq conversational reliability. This acceptance is a reproducible offline quality gate, not an independently sampled human usability study.

**Next work only if justified:** use real hosted Codespaces/cloud-browser interactions with actual enabled provider access, collect previously unseen user queries and independent human clarity/completeness ratings, then rank critical or material failures. Do not promote a new LLM, reweight 1X2 models, or rewrite archived gameweek forecasts from this acceptance. Keep issue #11 open for genuinely outstanding usability and product readiness.

