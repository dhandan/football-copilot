# V2 formal real-browser assessment — 15 December 2026

This milestone extends the existing formal [V2 readiness decision](V2_RELEASE_READINESS_DECISION_2026-12-15.md) without overriding its evidential limits.

## Verification levels

| Level | Current evidence | Conclusion |
|---|---|---|
| Deterministic answer source integrity | Existing 40-case suite: 40/40 expected, 34 grounded, 6 honest unsupported | PASS on selected source-backed queries |
| Headless Streamlit widget tests | Existing AppTest feedback, thread, reset, default rollback | PASS in automated application harness |
| **Real browser against running Streamlit** | Chromium on Linux GitHub runner, actual localhost app, user click, verified answer, evidence disclosure, typed follow-up, reset | This PR must pass first |
| Private authenticated GitHub Codespaces session | No Codespaces browser access via existing GitHub connector | NOT OBSERVED |
| Real Groq/Qwen synthesis quality and failures | Groq deliberately disabled for CI; no authorised credentials | NOT OBSERVED |
| Genuine unseen human-originated question and independent evaluation | No user sessions or independent assessor ratings provided | NOT OBSERVED |

## Test plan and safeguards

`scripts/evaluate_v2_chromium_browser.py` runs **a real Chromium browser**, not merely Streamlit AppTest. It targets `http://127.0.0.1:8501`, tests rendering, a deterministic Arsenal/Liverpool ten-match analysis, visible verified evidence, an explicitly typed Chelsea follow-up and clearing conversation. It records elapsed times and pass/fail flags in a private workflow artifact. The fixed regression questions are public/developer-authored and **must not be described as blind human-originated**. No paid LLM, no external session recording, no user tokens, no source asset mutation.

The GitHub Actions job installs Playwright/Chromium and existing open-source dependencies, serves the V2 private preview on 127.0.0.1 only, then runs the UI journey. It is a **real DOM browser** but **not the user's hosted Codespaces** and cannot establish real internet latency or Groq production costs. Do not infer a validated P95 SLA from two test turns. Browser timings are diagnostics only.

## Release decision

- **GO** to keep the existing deterministic facts-first V2 default and fallback/rollback based on real data-backed regression and existing production AppTest.
- **NO-GO** to declaring broad independently tested human usability, authenticated hosted reliability, or promoting free Groq/Qwen inference to default without the missing data.
- All new test results must be recorded with actual GitHub run IDs and test outcomes before this assessment is accepted. Issue #11 stays open until authenticated deployed and independently reviewed real-user acceptance is observed. No self-reported fabricated pass.

No historical gameweek archives, 2026/27 official forecasts, market comparator or prediction model settings changed.
