# Parameterised Gameweek Release Lifecycle (increment under #8)

## Scope and current safety contract

PR #42 introduces one consistent entrypoint for read-only preflight, complete-source
readiness and **retrospective four-way scoring from already independently verified
results**. It deliberately does **not** yet automate FPL result retrieval, third-party
verification, UK odds purchase/capture, generation of the frozen adaptive shadow, the
canonical gameweek journal, cumulative cohort roll-forward, branch push, or GitHub
Projects board status. Those stages remain mandatory work under #8, not silently
completed here.

Existing GW1–GW15 files, forecasts, results, journal and model weights must not
be regenerated or edited. The original fixed 40/60 blend is still provisional;
Model2 remains benchmark; market-only remains an external comparator; adaptive
v1.0 remains an unpromoted shadow pending explicit issue #41 decision.

## Commands from repository root

```sh
# Earliest non-writing check for a NEW, not-yet-frozen gameweek.
python -m scripts.gameweek_lifecycle --gameweek 16 --phase preflight

# AFTER an authorised official frozen release and full ten results exist:
python -m scripts.gameweek_lifecycle --gameweek 16 --phase results-ready

# AFTER independent full-time verification evidence is archived:
python -m scripts.gameweek_lifecycle --gameweek 16 --phase score

# Write only after all checks pass and the independent manifest is audited:
python -m scripts.gameweek_lifecycle --gameweek 16 --phase score --publish
```

Preflight does **not** assert that the real GW16 FPL fixture identities,
market bookmakers, credentials or 24-hour lead are currently valid. Those must
be checked in the live-source freeze step. It reports only that the target
gameweek has no conflicting release files.

Results-ready demands ten unique matching frozen predictions, fixed 40/60,
exactly one original official UK market capture, the already registered adaptive
shadow, and ten FINISHED full-time results. It checks captured-at versus
kickoff, versions and unchanged fixed weights. No missing fixture, partial
result or wrong model version can be evaluated. These are local archive
integrity checks, **not** independent checks against live source providers.

Score uses the accepted GW15 probability scoring implementation without
fitting or re-forecasting anything; it compares every archived final score to
ten independent manifest fixture scores, with two distinct published-source
references documented. The manifest must first be independently verified:
**a source URL appearing in the manifest is not evidence of an automated
external check by this tool**.

Every read-only command refuses to write. `--publish` is permitted only for
`score`, and uses exclusive-create outputs:
`data/live/evaluations/2026_27_gwNN_four_way_fixture_scores.csv` and
`data/live/evaluations/2026_27_gwNN_four_way_summary.csv`. If any output
already exists the runner refuses a second publication. A partial filesystem
write must be inspected, not blindly retried or overwritten.

## Required release workflow before GW16 (not yet finished)

1. Reconcile latest official 10/10 FPL fixture IDs/teams/kickoffs with a
   second source, and confirm >24h lead or explicitly document exception.
2. Run the existing official write-once FPL/Model2/market/fixed freeze path
   with live credentials securely injected; fail closed on incomplete market
   coverage. Freeze adaptive only in accordance with the existing
   preregistration or documented decision #41.
3. Independently verify and publish source-backed pre-match journal and hashes,
   update docs/index and checklist, run all CI acceptance suites, release via PR.
4. After full time, collect all ten official FPL results **without** changing
   freeze files. Verify identities, scores and kickoff rescheduling against
   separate published sources, and archive the actual verifier manifest.
5. Run readiness and score, confirm four methods on ten identical fixtures,
   then roll forward same-sample cumulative GW6+ and GW8+ evidence and the
   complete season tracker. Preserve prior cohort definitions.
6. Check V2 fresh completed-gameweek answer in real Streamlit,
   historical GW14 and original 1,100 OOT evidence, postmatch documentation,
   model governance, issue and actual Kanban state where permitted.

## Current regression coverage

- Synthetic GW17 rollover: missing, partial or duplicate fixture/bundle and
  overlapping market releases fail closed.
- Score arithmetic: new read-only implementation must reproduce the **actual
  immutable GW15 four-approach summary** to numerical tolerance, including
  model accuracy/log loss/Brier and three draws.
- Intentionally contradicted external manifest is rejected.
- Old GW15 output publication is refused.
- V2 actual Streamlit freshness and original GW15 evidence checks are rerun
  in CI.

**Never treat a passing synthetic GW17 test as a successful live GW16 freeze.**
