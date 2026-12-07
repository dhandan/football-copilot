# V2 LangGraph milestone checkpoint — 23 October 2026

**Status:** Working experimental integration. Preserve as a reproducible baseline, not a replacement for legacy chat.

**Constraints:** Hobby/learning project; zero incremental recurring cost; local Ollama only; avoid expanding modelling scope. Original Streamlit chatbot stays default.

## Delivered
- Separate read-only LangGraph prototype in `agent/langgraph_v2.py`: bounded planner -> tool execution -> answer, with a maximum of three approved football data tools.
- Strict Pydantic/Ollama JSON schema for `frozen_gameweek_predictions`, `model_performance` and `experiment_history`. No paid APIs or unapproved tool actions.
- Model selection via environment variables: Qwen3 0.6B defaults to V2 planner and answer writer; Qwen3 4B remains installed/tested and selectable. **No automatic light/heavy model routing**.
- Conversation history/checkpointing in RAM with isolated `thread_id` sessions; not persistent across restarts.
- Experimental evidence synthesis with numeric/semantic guardrails and safe deterministic fallback. It is **not** a general factuality guarantee.
- Frozen GW8 display includes all ten actual fixtures and model picks, not merely their count.
- V2 opt-in toggle in Streamlit sidebar; existing chatbot continues as the default and offers broader football tools.
- Developer trace/debug capability, plus focused unit and conversation evaluation scripts.

## Evidence from local Windows runs
- **16/16 unit tests passed**: `python -m unittest tests.test_langgraph_v2 -q` (user-run, 23 Oct 2026).
- **7/7 offline conversational scenarios passed**: `python -m scripts.evaluate_v2_conversations`.
- **7/7 live conversational scenarios passed**: `python -m scripts.evaluate_v2_conversations --live` with local Qwen3 0.6B (after earlier 5/7 failure and corrections).
  - Latest live run latencies: 7.37s forecast, 16.64s GW8 comparison, 11.24s performance, 12.16s H07 follow-up, 19.14s three-source question, 0.01s unsupported, 0.01s destructive.
  - The GW8 comparison, champion-only answer and three-source answer reached the factual fallback (`synthesis_rejected_grounding`). A pass reflects correct/evidence-backed end result, **not** universal success of LLM synthesis.
- Both Qwen3 0.6B and Qwen3 4B achieved **12/12** on the separate schema-constrained tool-selection benchmark (single runs, not evidence of statistical reliability).
- The user visually confirmed Streamlit V2 displayed the actual GW8 match predictions after a display bug was fixed.

## Findings / limitations
1. Strict Pydantic schemas materially improved tool-choice results on the observed small benchmark; no broader reliability claim.
2. Qwen3 0.6B was considerably faster than Qwen3 4B on the user's CPU. Both models remain available; 4B is not automatically invoked by V2.
3. The lightweight planner occasionally omits contextual evidence or selects an unrelated tool. There are narrow guards for champion-performance follow-ups and clearly out-of-scope weather queries; these do **not** constitute general intent detection.
4. Grounded answer synthesis is still inconsistent; factual fallback is often used. Some checks are tailored to GW6–GW7 and H07, and general attribution/factual accuracy require more testing.
5. V2 currently exposes only three specialist tools. Legacy chatbot has broader historical team, form, league and on-demand prediction capability.
6. Local in-memory conversation state disappears on process restart. CPU latency for meaningful live conversations is typically seconds to tens of seconds.
7. No production readiness claim; maintain the existing default Streamlit path and separate experimental opt-in.

## Reproduce
```powershell
git switch experiment/h07-player-impact
python -m unittest tests.test_langgraph_v2 -q
python -m scripts.evaluate_v2_conversations
$env:FOOTBALL_AGENT_MODEL = "qwen3:0.6b"
$env:FOOTBALL_ANSWER_MODEL = "qwen3:0.6b"
python -m scripts.evaluate_v2_conversations --live
streamlit run app/streamlit_app.py
```
Enable **Use LangGraph V2** in the sidebar for experimental conversation testing. Requires the project's existing virtual environment/dependencies, installed Ollama and local Qwen3 0.6B; no new hosted services.

## Prioritised next steps (small side-project increments)
1. **Expand tool coverage thoughtfully:** expose existing trusted history/team/form/standings and on-demand prediction tools through LangGraph using typed, read-only wrappers; do not rebuild models or data pipelines.
2. **Test breadth and consistency:** add realistic multi-turn questions covering newly added tools, unsupported intents, incomplete data and factual claims; repeat live runs, track pass rate and latency by planner/tool/synthesis.
3. **Improve synthesis and presentation:** meaningful evidence-backed comparisons, source provenance, correct fixture tables, no invented claims; reduce unnecessary LLM calls and fallbacks.
4. **Evaluate light/heavy strategy:** compare Qwen3 0.6B planning with opt-in Qwen3 4B answer generation, only if measured quality gain warrants CPU cost.
5. **Consider persistent local checkpointing only when useful**, then review if V2 has sufficient feature coverage to replace legacy chat. No premature default switch.
6. V3 portable runtime and public demo remain separate lower-priority issues (#12, #9).

**Decision:** V2 MVP milestone complete; full legacy parity / promotion to default **not complete**. Keep issue #11 open for next incremental work and preserve this checkpoint.


## Mandatory session handoff and change-control rules — 26 October 2026

**These rules apply to ALL Football Copilot work, not just LangGraph V2. This is a £0 incremental-cost, part-time learning project. Time spent rediscovering prior decisions or debugging avoidable breakage is a project defect.**

1. **Review before changing:** At the start of each session, read this handoff, the relevant gameweek journal, relevant GitHub issue and the exact current scripts, input schemas and previous working examples. Distinguish completed work from outstanding work. Do not change code or request commands until the existing process and data contracts are verified.
2. **No speculative fixes:** Reproduce or establish the cause from code and actual evidence, compare with last working gameweek, make the smallest justified change, and run available tests. State clearly what was tested in GitHub versus what still requires the user's local environment. Never present a commit as a verified fix until validated.
3. **One authoritative record:** Update this document with the last verified results, blockers, decisions, next single action and exact validation evidence whenever meaningful progress is made. Keep the relevant issue linked; avoid creating fragmented restart plans. Gameweek-specific immutable forecasts and retrospective findings remain in their own `docs/gameweeks/GWxx.md` journals.
4. **Protect project time:** One bounded increment at a time, with no unsolicited new modelling experiments, reruns of settled work, changes to frozen files, rebuilds or tool/framework migrations. Prefer a stopping point over a troubleshooting spiral. Only one active AI-development item; gameweek scoring remains lightweight maintenance.

### Handoff snapshot — GW8, 26 October 2026

**Verified by user locally:** `python scripts/fetch_gameweek_results.py --gameweek 8` captured all ten final fixtures and created `data/live/results/2026_27_gw08_results.csv`. `python scripts/evaluate_market_shadow.py --gameweek 8` ran after commit `4f7143c` and created `data/live/challenger_evaluations/2026_27_gw08_market_shadow_evaluation.csv`. The frozen 40/60 blend scored **3/10 correct (30%), Log Loss 1.2021, Brier 0.7446**. These files exist on the user's Windows machine; do NOT assume committed/pushed to GitHub.

**Root cause of evaluation failure:** GW8 frozen market-shadow CSV contains `ActualHomeGoals`, `ActualAwayGoals`, `ActualResult` as empty pre-match placeholders. Pandas merged the actual results with suffixes and subsequent direct access to `ActualResult` raised `KeyError`. Commit `4f7143c` removes only empty placeholders before merging and fails if they unexpectedly hold populated values. User rerun successfully evaluated GW8. Do not repeat this investigation.

**Outstanding:** Evaluate the **frozen Model 2 GW8 forecast** with the *existing* scoring workflow after inspecting its current implementation and GW7 precedent. Check whether an adaptive challenger has a valid frozen GW8 snapshot before evaluating. Then independently validate matches, scores, probabilities and forecast timestamps, calculate GW6–GW8 cumulative performance, author `docs/gameweeks/GW08.md` and commit only appropriately checked results/documentation. Do NOT guess Model 2's performance, infer adaptive performance, assume model promotion happened or change weights because GW8 was poor. GW7 journal explicitly says formal 40/60 operational promotion was pending governance exception and technical fallback.

**Next single action:** Inspect the repo's existing Model 2 evaluation process and its frozen GW8 inputs, without editing or running a replacement scoring method first. Give the user only the next necessary command after verification.

**Primary longer-term objective:** Resume V2 grounded-answer quality work in issue #11 after the bounded weekly evaluation, retaining original Streamlit default. No extra paid services, no new backlogs or repeated master-plan discussions.

## Incremental V2 form-tool extension — 28 October 2026

**Committed:** `86b1fb0` adds the existing read-only `form_summary(team, games)` tool to V2's typed allow-list (1–10 completed matches); `1d41c13` adds isolated two-team orchestration and invalid-input tests. No model weights, frozen forecasts or default Streamlit routing changed. The view explicitly labels form as current DuckDB history, **not** a frozen pre-match feature snapshot.

**Verification status:** Changes committed remotely; the new suite and local Ollama end-to-end test have **not** yet been executed on the Windows runtime. Prior 23/23 tests passed before this extension. The next single action is `git pull origin main` followed by `python -m unittest discover -s tests -v`. Then run one real two-team comparison in opt-in V2, observing actual tool selection, data coverage and CPU latency. Do not claim live capability until verified.

### Local verification — 28 October 2026

**User-verified on Windows after commit `a6375a6`:** `python -m unittest discover -s tests -v` passed **25/25**. A live local-Qwen query, “Compare Liverpool and Arsenal recent form over their last 5 matches”, selected and executed exactly two `form_summary` tools. DuckDB response: Liverpool W1 D2 L2, 5 points, GF9 GA10; Arsenal W5 D0 L0, 15 points, GF8 GA1. Trace: `planned 2 tool(s)`, two `executed form_summary`. Single successful live run, not a measured reliability rate. No frozen forecasts changed. Minor presentation backlog: integer-like totals rendered with `.0`; no concise comparative conclusion. **Next bounded choice:** stop after successful proof or separately profile repeatability before considering further synthesis adjustments. 

### Streamlit live test incident — 28 October 2026
User live V2 form comparison Liverpool/Arsenal succeeded but synthesis overclaimed; Manchester City/Chelsea and anaphoric 10-match follow-up returned masked `ValueError`. The completed GW8 page showed metrics but failed before fixture table. Code inspection confirmed `matches_evaluated` undefined in `app/live_predictions.py` and corrected to `matches` (commit `a05750a`); V2 now displays `ValueError` details rather than hiding them (commit `eff3387`), with regression test (commit `d0b6038`). **Not locally verified yet.** Do not claim the latter two query failures are fixed. Need user traceback/error details from one focused retest, then targeted root-cause correction. Do not change frozen forecasts.

### Verified Streamlit recovery — 28 October 2026

**User-confirmed live:** On commit `4857186`, all 28 unittest tests passed. The experimental Streamlit V2 correctly answered 'Compare Manchester City and Chelsea's form over their last 5 matches' for both teams (Man City W2 D2 L1, PPG 1.6; Chelsea W1 D1 L3, PPG 0.8), then resolved 'How does that compare with their last 10 matches?' to both teams (Man City W5 D4 L1, PPG 1.9; Chelsea W2 D1 L7, PPG 0.7). Screenshot supplied. This is one successful two-turn scenario, not a repeated-run reliability claim. Remaining UX polish: whole-number statistics currently show `.0`, and deterministic form summaries lack concise head-to-head comparison prose. The previously reported GW8 page-render fix was committed but its visual verification is not confirmed by this screenshot. Avoid further changes until a bounded next increment is selected.

### GW8 monitoring display correction — 28 October 2026
User screenshot showed outdated GW5 heading, literal f-string code in the 1-1 bullet and obsolete five-gameweek governance wording. Code inspection confirmed static triple-quoted Markdown and undefined names embedded literally. Commit `0ea8dde` changes only `app/live_predictions.py`: dynamic gameweek label, actual gameweek-specific modal 1-1 counts from existing evaluation, ongoing diagnostic caveats and current provisional blend governance. **Unverified locally** pending pull, tests and Streamlit refresh. No model or frozen forecast changes.

### GW8 model comparison dashboard — 28 October 2026
Committed `b4382d4`: completed GW8 Streamlit view now leads with the documented four-method GW8 scorecard and a comparable 30-match GW6–GW8 40/60-versus-Model-2 scorecard. Existing detailed Model 2 evaluation is explicitly labelled a benchmark. Metrics and provisional/non-promoted governance are taken from `docs/gameweeks/GW08.md`, not recalculated or written to frozen data. UI change is GW8/2026-27-scoped; no broad generic tracker implemented. **Outstanding:** user to pull and visually verify; not yet locally run. No model, freeze or evaluation changes.

### V2 grounded comparisons increment — 29 October 2026
Committed a small deterministic two-team recent-form comparison to `agent/langgraph_v2.py`. For exactly two valid same-window form summaries the app now calculates differences in points per game, points, goals scored and goals conceded from read-only DuckDB-derived results. It precedes underlying team facts and the existing form `form_facts_preserved` gate prevents unsupported LLM winner claims. No prediction data, model weights, Streamlit routing or database altered. Two unit tests added covering correct differences and missing-data refusal. **Not yet executed on the user's local Windows environment.** Next: `git pull origin main` and `python -m unittest discover -s tests -q`, followed by the existing Man City/Chelsea Streamlit two-turn scenario. Single live run does not establish repeatability; evaluate further only if this passes.

### V2 live comparison validation — 29 October 2026
User confirmed screenshot of one real Streamlit two-turn comparison (Man City vs Chelsea, last five then last ten matches): correct two-team context, PPG/points/goals differences and source-grounded summaries. Previously 30/30 local tests passed before presentation polish. Additional small follow-up commit formats whole-number match counts as integers and describes lower goals conceded as fewer goals; corresponding regression assertion updated. **Latest polish not yet locally tested or visually confirmed.** No prediction changes. Further reliability testing of diverse questions remains open.

### V2 latency and season correctness incident — 29 October 2026
User reported approximately 20-minute response time for two-team form tests and reported answers based on last season, with poorly separated team facts. Code inspection verified `analytics.football_analytics.get_form_summary` lacked season filtering and the V2 form route invoked local Ollama planner even for unambiguous comparisons. Changes: optional season filter added to summary SQL; V2 default form queries now explicitly request 2026/27, without historical fallbacks; the two-team form fast route bypasses Ollama planning and retains bounded tools; response headings label season/team and missing data returns an honest no-current-data message. Added two relevant regression tests. **Not yet locally tested.** The database's 2026/27 `team_match_stats` coverage is unknown; this may correctly show unavailable current-season form, rather than pretending historical rows are current. Historical season selection as a user-controlled option and detailed timing instrumentation remain future improvements. No prediction files touched.

### Live V2 fast route / missing season test — 29 October 2026
User discovered earlier 10–20-minute sessions had the original Qwen4B agent selected, not V2. With LangGraph V2 actually selected, Liverpool versus Arsenal last-five form returned in under one minute. Both teams showed no available 2026/27 DuckDB matches; a bug also generated a `nan` comparison from the zero-match aggregate row. Commit `cdba33e` rejects zero/nonfinite summary rows for comparisons and `f73a49b` adds regression coverage. **Latest fix not yet locally tested.** Next priority: verify current-season 2026/27 data ingestion into DuckDB (currently no matches for these two teams), then validate live form without synthetic values. Do not claim subsecond response or successful current-season analysis yet.

### Current-season snapshot-backed form — 29 October 2026
Local user query verified DuckDB contains only 2021/22–2025/26 (760 team-match rows each); no 2026/27. For V2 2026/27 form, commit `5660a80` now reads existing completed full-gameweek result CSVs in data/live/results, computes team-specific results/read-only, limits to requested matches and identifies season and source. No DuckDB rebuild, results overwrite, model or frozen forecast changes. Unit test added in `cc0df39` to verify Liverpool's confirmed GW8 result is included. **Not yet locally tested.** Coverage may be below requested last-five/last-ten if older results snapshots are missing; UI must show actual played sample rather than implying full coverage. Future option: unified current-season ingest/maintainable source and provenance, after successful verification.

### Live current-season form — 29 October 2026
User's V2 Streamlit Liverpool/Arsenal last-five response returned Liverpool W3 D1 L1, 10 points, GF5 GA4; Arsenal W4 D0 L1, 12 points, GF7 GA4. Difference arithmetic matched. Response was falsely labelled DuckDB despite current 2026/27 code reading result snapshots. Commit `06a00f7` renders the tool-provided source path and W/D/L concise counts; test expectation updated `2d10a07`. **Pending local pull and test; provenance of individual contributing snapshots was not independently audited.** No forecasts touched.

### Cross-season latest-N interpretation — 29 October 2026
User clarified that 'last 10 matches' means the last ten completed league matches across season boundaries. Implemented read-only fallback from verified 2026/27 result snapshots to 2025/26 DuckDB `get_team_form` when the current-season snapshot window is shorter than requested (`88d5235`). V2 answer headings use source-reported season coverage, potentially 2026/27 and 2025/26 (`036ba51`), and acknowledge partial coverage. Added specific ten-match bridge regression test (`cf4e27a`). **Not yet locally tested**. This changes historical lookback only, no frozen predictions or database writes. Longer-term extend season selection to support all team names/promoted-side histories, and align explicit same-season requests with separate scope semantics.

### V2 comparison presentation improvement — 29 October 2026
User requested a much clearer information hierarchy rather than repetitive paragraph-form output. Latest change replaces paired full prose summaries in V2 responses with an insight-first summary, clearly stated season coverage, compact two-column per-team Markdown table (matches, W/D/L, points, PPG, GF/GA) and one source line. Deterministic calculations and raw evidence unchanged; no added model calls. Regression assertions added for rendered table. **Pending local tests and Streamlit visual confirmation.**

### Defensive intent / conversational follow-up correction — 29 October 2026
User's live V2 session showed generic eight-stat comparisons even for explicit defensive questions, then one-team-only fallback after repeated requests. Fix added intent-specific defensive answer using goals conceded, restricted defensive table, and improved restoration of two-team context from earlier user turns without calling Qwen for recognised recent-form requests. Both 'defence' and 'defensively' wording targeted. Regression test added for successive defensive follow-ups. **Not yet locally verified.** No forecast changes.

### Variable-window conversational defence follow-ups — 29 October 2026
Live V2 demonstrated correct defensive 10-match comparison but failures for 'what about over the last 15 matches?' (returned 10) and 'what about over the last 5' (single-team form). Updated deterministic planner to handle follow-up phrasing, inherit two-team context, support 1–30 matches through FormArgs validation and retain defensive focus on continuation. Added 15/5 follow-up regression test. **Pending local tests and Streamlit check.** Verified current-season results plus historical DB remain read-only; GW forecasts unchanged.

### Issue #11 evaluation increment — 29 October 2026
Existing GitHub issue #11 updated with verified 37/37 unit tests and successful four-turn Streamlit validation. No issue created and GitHub Projects card status not independently editable through current integration. Next existing-scope step implemented in `scripts/evaluate_v2_conversations.py` (commit `682ac15`): extend the established seven-turn conversational evaluator with four realistic Liverpool/Arsenal cross-season form and defensive follow-ups; check tool selection, team identity, requested match counts, sourced evidence, defensive conclusion and rough local timing. **This incremental evaluation change is not yet locally run.** It does not modify prediction assets or default chatbot mode.

### Existing issue #11: evaluation syntax and next-fixture routing — 29 October 2026
User's first local run confirmed 37/37 unit tests, but the newly expanded `scripts.evaluate_v2_conversations` did not start due to an unterminated f-string in its result print. Fixed at `dd28be5`; **11-turn offline evaluation not yet rerun**. A separate live V2 question, 'when are they playing each other next?', incorrectly returned GW1 frozen predictions, twice. Added read-only `next_meeting` lookup using current Fantasy Premier League fixture schedule, deterministic two-team routing with conversational context, and no unsupported date on unavailable schedule. New mocked regression test confirms routing and no GW1 forecast response. Latest fix `6e5bfa5`; **not yet locally tested**. No prediction files changed. This stays within existing issue #11 tool coverage/intent and answer-quality scope; issue remains In Progress.

### Local evaluation verified and fixture-response repair — 29 October 2026
User confirmed 37/37 pre-fixture unit tests and 11/11 offline conversation turns, mean 0.12s and maximum 0.32s (offline, not Ollama timing). New fixture regression failed: tool was selected but empty answer returned. Inspected code and found `next_meeting` rendering mistakenly inserted inside planner call validation, not `respond`. Corrected planning validation and moved rendering into response in `cd85c99`, preserving fixture evidence without LLM rewrite. Added negative fixture-unavailable test (`d93d497`). **Awaiting new local 39-test run** and live follow-up with verified FPL schedule; no actual next-match date asserted. No frozen forecasts or weight changes.

### Live next-meeting fixture verification — 29 October 2026
User's Streamlit V2 two-turn Liverpool/Arsenal session successfully selected `next_meeting` rather than unrelated GW1 predictions. Live FPL schedule returned Liverpool vs Arsenal, 1 November 2026 16:30 UTC, GW9. This verifies context resolution and successful current FPL fixture lookup on the user's machine, though fixture scheduling is subject to updates. UI displayed literal `\\n\\n` between heading and kick-off; corrected string escaping in commit `4b14a03`. **Presentation correction not yet locally tested.** Prior unit run 39/39, offline conversational suite 11/11. Existing issue #11 remains In Progress; no forecast changes.

### Issue #11 next increment: multi-tool form plus frozen forecast — 29 October 2026
After 39/39 local unit tests, 11/11 offline multi-turn acceptance, and live FPL next-fixture check, began the **existing issue #11** multi-tool criterion. Added a bounded deterministic route for requests explicitly combining two teams' recent form, an existing frozen gameweek forecast and requested match window. Calls two form summaries and one immutable frozen forecast tool (three-tool cap); synthesises compact season-labelled form comparison and only a **matching** fixture forecast, or explicitly states no fixture/no frozen forecast rather than presenting unrelated full GW tables or inventing a prediction. New test coverage verifies actual tool selection and missing-fixture behaviour. Commits `dd90262`, `50ffc31`, `be4c853`. **Not yet locally tested; full end-to-end acceptance pending.** No model training, frozen-file changes, promotion or new issues.

### Existing issue #11: positive matching-fixture validation — 29 October 2026
User's live V2 multi-tool negative case passed: Liverpool/Arsenal last five, immutable GW8 tool and correct explicit absence of a Liverpool versus Arsenal GW8 meeting. Added Tottenham/Spurs recognition to existing bounded deterministic team routing (`559c7bd`) and a regression test using the **actual committed GW8 Chelsea vs Tottenham frozen fixture** (`0e47469`); test asserts exactly two recent-form calls plus frozen GW8 lookup, correct fixture selection and no unrelated ten-fixture table. **Pending local test and live Streamlit verification.** Neither immutable forecasts nor model settings modified.

### Live multi-tool positive fixture case — 29 October 2026
User's live Chelsea vs Tottenham last-five plus frozen GW8 question succeeded in selecting the matching fixture with separate completed-form statistics and saved Model 2 prediction. Found a display-only defect: frozen shadow blend codes `H/D/A` were shown verbatim as `H` instead of resolving to the matched home team/draw/away team. The committed GW8 Chelsea-Tottenham shadow row stores `H`, with Chelsea as the home side. Resolved the existing response renderer to translate the code using the matched fixture (`4a86f6e`), with regression assertion against real saved GW8 fixture (`9a9426d`). **Pending local tests and live UI verification.** No forecast/model data or files modified. Issue #11 remains In Progress.

### Issue #11: broader evidence-faithfulness acceptance — 29 October 2026
User locally verified 42/42 unit tests following the frozen 40/60 H/D/A display fix. Extended existing `scripts/evaluate_v2_conversations.py` with positive Chelsea/Tottenham GW8 and negative Liverpool/Arsenal GW8 mixed form/forecast scenarios, and factual assertions against actual returned immutable fixture rows: matching teams, Model 2 pick, mapped 40/60 pick, source, no unrelated full GW table, explicit non-inference where a fixture is absent. Keeps pre-existing measured per-turn latency and offline/live modes. **13-turn evaluation and local unit suite not yet rerun following this evaluation-only change.** No model, dataset, default chat, or forecasting changes. Issue #11 remains In Progress, with live Qwen answer reliability/latency and remaining README handoff still to assess.

### Live Qwen 13-turn acceptance baseline and misroute repair — 29 October 2026
User ran `python -m scripts.evaluate_v2_conversations --live`: **11/13 PASS**, mean **9.05 s**, maximum **50.31 s**. The two failures were `forecast_then_compare` turn 2 (Qwen selected an unrelated Aston Villa form tool instead of the GW8 frozen forecast) and `performance_then_h07` turn 1 (Qwen interpreted 40/60 champion as a team and called form_summary). Historical-model synthesis was also rejected and safely fell back in a multi-source turn. All four recent-form follow-up and both mixed form/forecast cases passed quickly by deterministic routing. Incremental repair adds a bounded explicit model-performance route and a GW-context forecast-plus-performance route, retaining model-performance evidence and bypassing erroneous form tools; regression tests added. **Pending local 44-test and 13-turn live rerun.** Measured live timings include Qwen planning/synthesis and cannot be compared directly with offline timing. Keep V2 opt-in; do not infer full reliability from a single passing future run.

### Follow-up regression correction — 29 October 2026
User's local run at `fe4b25d` produced 42/44 passes; existing `test_conversation_followup_uses_prior_turn` and `test_followup_repairs_missing_champion_tool` failed because the new deterministic performance route pre-empted established planner/fallback behaviour for generic 'How does that compare with champion performance?' questions. Adjusted routing to preserve the existing planner and missing-tool completion for that phrasing, while retaining the targeted deterministic route for live-observed 'recent performance' and standalone 40/60 performance misroutes (commits `a8211e8`, `4ecc5da`). **Local retest still required.** No model/prediction changes.

### Second live Qwen acceptance and explicit multi-source repair — 29 October 2026
User's rerun improved to **12/13 live PASS**, mean **11.42 s**, maximum **40.49 s** (previous 11/13, mean 9.05 s, maximum 50.31 s). Both prior misroutes were repaired. The remaining `multi_source` question, 'Compare the GW8 predictions, champion accuracy and H07 results', was intercepted by the performance-only shortcut, yielding only `model_performance`. Added a narrow explicit three-source route ahead of the single-topic shortcut, invoking immutable GW8 forecast, performance and H07 history (three-tool cap); regression added (`fb1d1a8`, `b5eb86a`). **Local test and live Qwen rerun pending.** The improved acceptance does not establish better average latency, and synthesis rejections continue to fall back to factual tool output. No forecast/data writes or model changes; existing issue #11 remains In Progress.


### Live V2 acceptance milestone — 29 October 2026

**User-verified:** 45/45 local unit tests passed. The 13-turn conversational suite passed **13/13 with local Qwen** following the explicit multi-source tool-selection fix. Average live end-to-end latency was **10.85 seconds**, maximum **40.20 seconds**. The three-source question correctly called `frozen_gameweek_predictions`, `model_performance`, and `experiment_history`. Several generated synthesis attempts were rejected by grounding validation, and the deterministic tool-backed fallback preserved the evidence. The offline 13/13 baseline remains separately verified. This is a **focused acceptance milestone**, not proof of general reliability or readiness to promote the default chatbot.

**Still outstanding within #11:** grounded synthesis quality without frequent rejected responses, realistic latency profiling/improvements, README demo and trade-offs, and explicit promotion-readiness assessment. Keep V2 opt-in, £0 recurring spend and forecast governance unchanged.


## V2 bounded product reliability increment — 7 December 2026

**Scope:** return to the original Football Insight Copilot V2 development after the completed GW14 post-match evaluation and final H03 NO-GO. No model training, feature enrichment, paid inference, upstream data changes or production promotion. The existing facts-first ProductConversation path remains read-only; legacy V2 remains a safe fallback.

**Code-inspected defect:** In \`agent/investigator_v2.py\`, a legitimate follow-up such as **"What about Chelsea?"** after "How has Arsenal scored over its last seven matches?" was parsed as a new named team without its established seven-match window, so the verified form route became unsupported. It also reset the prior attacking/defensive focus. Short natural-language **"And Liverpool?"** follow-ups had the same gap. This is an execution-context loss, not an LLM model problem.

**Change:** For explicit referential follow-ups only, re-use the earlier last-N window and subject focus, replacing prior named teams rather than combining them. Any explicit match window or explicit attack/defence instruction overrides inherited context. A genuinely new standalone question, or a different thread_id, does not inherit another subject/window. The front route refuses to answer *explicit past seasons* (for example 2023/24) or *future prediction, odds and fixture requests* by incorrectly reusing current 2026/27 form; these continue to the separately configured existing legacy V2 tool instead. No statistics are authored by the parser: all values still originate in verified deterministic tools, with the same independent answer audit.

**Verification:** Eight additional source-led \`tests/test_v2_product_conversation.py\` regressions cover short one-team and two-team switches, inherited and overridden windows, attack-to-defence changes, genuinely new named questions, explicit historical seasons and forecast intent, and legacy delegation. The V2 production smoke GitHub workflow includes \`python -m unittest discover -s tests -v\` plus project validation, and passed on PR #33 (GitHub Actions run 47886182171). Existing GW14 archive, GW11, GW12 and H03 regressions remain mandatory release gates. No live Groq call or local end-to-end UI acceptance was performed; **do not equate offline passing tests with 100% natural-language understanding**.

**Next single bounded V2 item (after release):** audit historically scoped requests for season-specific form/standings and implement only source-verifiable historical questions through existing deterministic read-only analytics, without silently mixing 2026/27 with a named historical season. Preserve the original app routing and keep issue #11 open.


## V2 season-scoped historical form coverage — 7 December 2026

**Bounded positive historical-support milestone** after [contextual team-switch reliability PR #33](https://github.com/dhandan/football-copilot/pull/33). Previously, a user could ask “Compare Arsenal and Liverpool's goals scored over their last ten matches in 2023/24”, but the facts-first deterministic route could not honour the season; it correctly fell back rather than showing present-day values. This change **adds explicit season constraints** to the existing read-only DuckDB historical \`get_form_summary(team, games, season)\` evidence route and retains the same grounded answer audit. No new LLM or source data.

**Guaranteed within this bounded scope:** explicit YYYY/YY or YYYY/YYYY season names, last-N 1–30 team summaries, side-by-side point, goal, attacking and defending comparisons, source attribution naming the selected historical season, and short contextual team follow-ups retaining both exact match count and original season. An explicit new year overrides the old one, and “current season” resets to verified 2026/27 live result snapshots. Suggested follow-up strings **include the historical season** rather than ambiguously changing to present-day data if reused in a fresh chat.

**Deliberate limitations:** Historic season-specific venue splits, two-window form trends, point-in-time opponent strength and head-to-head filtered by season are **not** made up from unsupported data. They remain routed to the existing legacy experience if connected, otherwise visibly unsupported. Historical full-season comparisons without an explicit last-N window also remain outside this bounded change; do not automatically assume 38 completed matches. A named season with insufficient matches must fail the existing minimum-match guard, rather than return mismatched sample sizes. This is source-backed scope extension, not blanket historical parity or a claim of improved general AI reasoning.

**Evidence:** \`tests/test_v2_product_conversation.py\` adds five actual DuckDB and current-season tests covering season-exact two-team comparisons, historical team switches and portable suggestions, explicit new-year overrides, reset to current season and unsupported historical dimensions. Run all \`python -m unittest discover -s tests -v\` including existing follow-up and factual-audit scenarios, GW11–GW14 evidence regression and H03 check before merge. Preserve zero-cost runtime and legacy default; next independent V2 increment should add full-season historical comparison only with precise source, result-window and audit contracts.


## V2 complete historical seasons, venues and reciprocal H2H — 7 December 2026

**Bounded next V2 milestone:** [PR #35](https://github.com/dhandan/football-copilot/pull/35) implements three strictly read-only historical analytics abilities in the original Football Insight Copilot: (1) complete-season comparison for one/two teams; (2) season-specific home and away comparisons; and (3) two-match season-specific head-to-head, all through the *existing* Premier League DuckDB tables. No additional recurring cost, LLM calls, forecasting research, model changes, weights, or mutation of frozen gameweek evidence.

**Fact contract and confidence boundary:** only 20-club, 38-match fully reconciled Premier League seasons are described as complete. Each of the 20 team records must have Played=38, W+D+L=38, 3W+D=Points; leaguewide goals for=against and W=L. Each requested team record must match the separately queried table. Home and away must have 19 matches each and sum exactly to the full season for *every* P/W/D/L/points/goals column. Head-to-head is constrained to precisely two unique league meetings, one home and one away, with reciprocal team-perspective match dates, venues and goals independently reconciled. Incomplete data, absent clubs, unverifiable opponents or corrupted source evidence result in an explicitly unavailable answer, **not invented totals**. Named 2026/27 and older 22-club 42-match seasons are outside this contract; do not declare them complete.

**Conversation contract:** a full-season initial question followed by “How about their home/away performance?”, “What was their head-to-head?” or “What about Chelsea?” retains the exact named historical year and correct subject scope. An explicit last-N match window still uses the previous last-N form route rather than silently becoming a full-season answer. Club aliases overlap-resolve to the longest mention; current promoted team labels must not silently vanish in a historical question.

**Verification:** `tests/test_v2_full_season_verified.py` exercises the real historical DuckDB database for complete 2023/24 team comparison, venue/season arithmetic, reciprocal H2H, contextual follow-ups, unsupported and corrupt source records, and cross-thread isolation. Existing historical last-N, V2 form, old app and GW11–GW14/H03 regressions are mandatory. No live remote-LLM benchmark is claimed. **Issue #11 remains open** for end-to-end usability and other historical scope extensions.


## Current 2026/27 gameweek provenance and Streamlit end-to-end acceptance — 7 December 2026

[PR #36](https://github.com/dhandan/football-copilot/pull/36) validates the **full current-season path**: archived original FPL full-time result snapshots `data/live/results/2026_27_gw??_results.csv` → read-only `agent.football_tools._current_season_form` → fact-audited `ProductConversation` → **production Streamlit** `app/streamlit_app.py` and private opt-in `app/v2_groq_preview.py`. Tests calculate the last-ten matches *independently* from all archived exact FPL scores and compare Played/GoalsFor/GoalsAgainst/Points with V2 deterministic output, including the final GW14 result, for Chelsea, Liverpool and both Manchester clubs. They also exercise a real team-change follow-up and a 2023/24 historical-season isolation check.

**User-facing freshness:** For verified current-season form answers, the visible answer states latest completed gameweek (currently **GW14**), source fixture date (latest **2026-12-06**) and **actual latest result-snapshot capture timestamp** (**2026-12-07T17:53:45+00:00**) taken from `ResultTimestamp`, along with **"not a live feed"**. The source is repository state, not a fresh API query at chat time. If a last-N window spans 2025/26, disclose the number of historical matches used. Historical named-season output never inherits current-season GW metadata.

**Source schema issue discovered:** one GW10 capture timestamp cell is missing, even though the GW10 game records are complete and verified. Do *not* drop a valid finished match as a side effect of absent capture metadata. Latest GW is only inferred from fully completed, ten-fixture, properly indexed snapshot files; never fabricate a missing capture time. The original football results and frozen model files are immutable.

**Release boundary:** Real Streamlit `AppTest` acceptance and production-route regression make a grounded code-level end-to-end check, **not** a live hosted Codespaces browser, not automatic continuous event ingestion and not 100% language understanding. The next week requires the official post-match results and source integrity checklist before fresh claims advance to GW15. Model 2, fixed 40/60, adaptive shadow and market-only external comparator unchanged.


## V2 reproducible 40-question acceptance — 7 December 2026

[Full scored V2 acceptance and honest recommendation](v2/REALWORLD_ACCEPTANCE_2026-12-07.md) — **40/40 expected behaviour checks PASS**, **34/40 genuinely answered**, **6/40 correct unsupported replies**. Coverage split: current 12/12, advanced current 6/6, historical 8/8, conversational follow-ups 8/8, unsupported boundaries 6/6. The latest current-season source is saved GW14, not real time. All 184 existing code, UI, source and app regressions pass; GW11/12/14 and H03 evaluation safeguards remain untouched.

The benchmark is **deliberately authored, not a random user sample**. It verifies exact stored source, scope and factual properties of executed tool results. It does not measure deployed Codespaces/Groq reliability, independent human answer ratings or broad unseen intent coverage. No critical/material failure was exposed in these tested paths; preserve current facts-first V2 and avoid further speculative scope development until actual user sessions indicate a material deficit. Issue #11 remains open for hosted acceptance and product readiness.

