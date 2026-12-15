# Single gameweek release runner (2026/27) — operation and safety

This replaces new GW-specific scripts after GW15. All stages reuse the original
frozen Model2/40:60 code, registered adaptive formula and verified four-way
scorer. The original 1,100-game historical OOT cohort is **not** mixed with
the current prospective gameweek sample.

## Official release

Start [Official parameterised gameweek release](../../.github/workflows/gameweek-official-release.yml)
using **workflow_dispatch only**. Give `gameweek=16` (or a future GW), a
single `phase`, and confirmation `AUTHORISE_GW16_FREEZE` (or
`AUTHORISE_GW16_RESULTS`, `AUTHORISE_GW16_SCORE`,
`AUTHORISE_GW16_CUMULATIVE`). The service does not automatically create,
approve or merge the resulting PR.

A single command executes the selected stage; no per-gameweek script or
workflow should be copied:

```sh
python -m scripts.gameweek_run --gameweek 16 --phase freeze --authorise-write-once
python -m scripts.gameweek_run --gameweek 16 --phase results --authorise-write-once
python -m scripts.gameweek_run --gameweek 16 --phase score --authorise-write-once
python -m scripts.gameweek_run --gameweek 16 --phase cumulative --authorise-write-once
```

**Only use the GitHub Actions workflow for official releases.** It provides
a clean checkout, versioned source, CI, a unique per-GW/phase branch, explicit
credential injection (freeze only) and a reviewable PR. **Never rerun an
already released stage, or attempt to delete evidence to make a retry pass.**
If an attempt fails after some files are created, inspect the branch/runner
state and audit before recovery.

### 1. Freeze (pre-match, no actual outcomes)

- Validate that GW(N−1) has ten completed archived results.
- Fresh official FPL bootstrap/fixtures, ten exact fixture IDs, pre-kickoff
  and **all ten ≥24h** at current source-capture time. Reject otherwise.
- Existing source-code `run_gameweek_once.py` writes Model2, exact genuine
  UK bookmaker market, provisional fixed 40/60 and raw source snapshot.
  A missing Odds API secret or incomplete genuine market aborts; credentials
  never appear in recorded command arguments.
- Original adaptive confidence v1.0 is frozen **unchanged and unpromoted**,
  pending the separately governed issue #41 decision.
- Source-derived four-way pre-match journal records picks, full fixed 1X2
  probabilities, lead, cold-start figures and exactly which files were used.
- Commit exclusively new evidence to a release branch; open a PR, pass CI
  and merge after reviewing T−24, source identities, odds and timestamps.

### 2. Results (after the last match finishes)

- Match the original archived FPL snapshot and fixture IDs to **fresh FPL**.
- Exact 10/10 fixture IDs, home/away teams, week and original-vs-actual
  kickoff times are checked; no partial matches or missing scores allowed.
- Only `data/live/results/2026_27_gwNN_results.csv` is created, once.
- **This step is not independent verification.** It intentionally does not
  announce full post-match completion. Merge its PR before scoring.

### Independent result evidence is mandatory

Before `score`, independently check each of the ten official scorelines
against **at least two different published external match-result sources**
and commit a truthful source-and-time-labelled manifest to:

`reports/gwNN_independent_results_manifest.json`

The manifest needs `sources` (two distinct actual HTTPS source URLs) and
`fixture_results` (10 records: FixtureDate/HomeTeam/AwayTeam/
ActualHomeGoals/ActualAwayGoals). Sources must be *actually inspected*,
not merely listed. The scorer performs exact **10/10 numeric reconciliation
against FPL** and refuses a missing, duplicate, incomplete or contradictory
manifest. This is currently an explicit review boundary: source links on
their own do not prove independent verification. No automatic external
source ingestion has been claimed.

### 3. Score

- Reconciles all ten official FPL scores against that inspected manifest.
- Scores the original **four unchanged frozen** H/D/A probabilities against
  the same ten fixtures: correctness, log loss, multiclass Brier, draws,
  cold starts and source-level disagreement.
- Creates exactly two gameweek scoring files with exclusive-create.
  No outcomes are used to modify historical predictions or models.
- Requires the results and independent manifest PRs merged first.

### 4. Cumulative

- Reads the immediately previous immutable comparable GW6–GW(N−1) fixture
  archive and this complete verified GW(N) four-way scoring.
- Appends exactly **30 + 10 = 40** new fixture/method rows without
  recalculating any earlier gameweek, with strict cohort denominators:
  Model2/market/fixed GW6+; adaptive only GW8+.
- Creates two new cumulative archive files; appends exactly one row to the
  canonical 2026/27 season tracker **preserving the previous bytes**;
  creates separate `GWNN_POSTMATCH.md` without rewriting the pre-match
  journal. Historical benchmarks are a separate dataset.
- The final release still requires checking V2 freshness in the actual app,
  links in docs index and README/MODEL_CARD, research/governance outcome,
  GitHub issue closure and Project board fields when permissions allow.

## Verification and current limitations

CI uses the real unchanged GW15 pre/post archives as an arithmetic regression;
isolated GW16 tests assert 380→420 rows, 100→110 and 80→90 equal-sample
denominators, preserve old cumulative bytes, and refuse incomplete FPL results.
The previously merged GW17 rollover and V2 current-gameweek acceptance remain
required.

Current explicit limitation: **the independent external match verification
manifest is a source-reviewed prerequisite**, not generated by this workflow.
The model-shadow retain/retire decision #41 remains separate. A passing
read-only GW16 prediction dry-run **is not an official odds capture**.
The GitHub Projects v2 board field remains connector-limited (#8).

## Safety and no-rebuild rule

Do not call an old `freeze_gwXX_*.py`, `fetch_gwXX_results.py`,
`complete_gwXX_postmatch.py` for new weeks. Preserve those scripts solely
for historic regression and auditing. Never alter GW1–GW15 immutable source
files, redo odds, train after seeing outcomes, change the production role,
or present market-only as a candidate primary.
