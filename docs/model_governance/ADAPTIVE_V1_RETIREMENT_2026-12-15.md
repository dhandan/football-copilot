# Decision record: retire adaptive market-confidence v1.0 after GW15

**Decision date:** 15 December 2026  
**Effective:** Official GW16 pre-match release, before any GW16 market snapshot  
**Decision:** **RETIRE from active weekly forecasting and scoring. No version promotion.**  
**Evidence:** Already-frozen GW8–GW15 (80 matches). This is a prospective operating decision, not a retrospective redefinition of the prior experiment's success threshold.

## Exact same-fixture evidence

| Measure | Registered adaptive v1.0 | Fixed 40/60 |
|---|---:|---:|
| Matches | 80 | 80 |
| Correct H/D/A | 36 | 36 |
| Accuracy | 45.0% | 45.0% |
| Mean Log Loss | 1.0928967918 | 1.0906925989 |
| Mean multiclass Brier | 0.6603955149 | 0.6590006895 |
| Highest-probability choices differing from fixed | **0/80** | — |

Adaptive has 0/80 incremental decisions, 0 incremental correct picks, and slightly worse probability scores than fixed on matched prospective fixtures. Neither a win nor a statistically resolved negative effect is asserted. These 80 results are too small to establish every possible future calibration effect. They do show insufficient measured practical value to continue an indefinitely running, almost identical challenger.

## Consequences, effective before GW16 freeze

1. **Stop freezing and scoring adaptive v1.0 at GW16 onward.** Do not write a replacement or synthetic proxy adaptive vector. The original adaptive formula, registration (23 October 2026), all GW8–GW15 frozen CSV/JSON, evaluation rows and published charts remain available and unchanged.
2. Continue **Model2 v1.0 benchmark**, **fixed Model2/UK-market 40/60 provisional primary**, and **market-only external comparator**. No promotion, new blend weights or tuned draw model; H03 NO-GO remains.
3. The new GW16+ official scoring produces **30 fixture-level rows** across ten common fixtures (rather than 40). Keep legacy artifact filenames `*_four_way_*` for backward-compatible archive lookup; their contents and journals explicitly state **three current approaches**. Do not misrepresent the filenames as four live models.
4. The GW6+ main three-method window continues growing by ten fixtures per new GW. The **adaptive GW8–GW15 historical 80-match cohort stays fixed at 80**, explicitly labelled retired. Do not compare adaptive's frozen 80 to another method's later 90/100/... as if matched; show the separate historical eight-week comparison when needed.
5. A newly proposed adaptive version would require a **distinct version and prospective preregistration** with a defensible incremental metric, model-complexity/maintenance assessment and a bounded evaluation horizon, before its first freeze. No experiment is automatically authorised by this decision.

## Safeguards and tests

`scripts/gameweek_model_governance.py` is a single machine-readable retirement policy enforced by the preflight, official freeze, journal, retrospective scorer and cumulative roll-forward. CI checks historical GW15 arithmetic parity, genuine 3-method outputs, no new adaptive CSV/JSON, and the 80-match retired cohort. Entire pre-GW16 evidence is immutable.

This decision does **not** mean the original ≥56% OOT accuracy target has been reached. Original 594/1,100 baseline and 616/1,100 target remain a separate historical experiment. New prospective GW6+ windows remain their own cohorts.

**Authoritative inputs:** [GW15 independent retrospective](../gameweeks/GW15.md), [GW6–GW15 original comparable summary](../../data/live/evaluations/2026_27_gw06_gw15_comparable_summary.csv), [GW15 paired analysis regression](../../tests/test_gw15_incremental_value.py), [issue #41](https://github.com/dhandan/football-copilot/issues/41).

**Execution governance:** No GW16 model was refitted, and no official live GW16 market/forecast was captured as part of this decision.
