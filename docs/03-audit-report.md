# Phase 2 Audit Report

## SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

**Date:** 7 December 2026
**Auditor role:** Senior Python Engineer / DES Specialist / Tester / Academic Reviewer
**Scope inspected:** `src/`, `dashboard/`, `config/`, `experiments/`, `tests/`, `requirements.txt`, `README.md`, `docs/01-architecture.md`, `docs/02-mathematical-model.md`, `docs/02b-queueing-mathematics.md`, `docs/SOC_Architecture.md`
**Baseline before audit:** 34 tests passed (`pytest -q`, 3.72 s, run 2026-12-07). Previous 5-replication results were saved to `experiments/results/previous_5rep_priority_baseline/` before any fix, and are **not** deleted.

> All values in this project are synthetic academic assumptions, not real SOC industry statistics. The approved decisions in the audit prompt (2026-12-07) supersede the Phase 1 proposal where they conflict. The most important supersession is: **Scenario A baseline policy is FIFO, not severity-priority.**

---

## A1. Confirmed working components

| Component | Evidence |
|---|---|
| Poisson arrivals, exponential gaps | `src/generator.py` thinning; `test_generator.py` gap mean 60/9 = 6.67 min within 0.5 min over 5,000 draws |
| Severity / source / FP classification | Probabilities sum to 1; `test_generator.py` severity mix and FP Low > Critical pass |
| Lognormal service | `src/distributions.py`: $m = \ln(\tau) - \sigma^2/2$, $\sigma = 0.6$; mean test over 5,000 draws within 0.5 min of 10 min |
| SimPy PriorityResource, non-preemptive | `src/engine.py` uses `PriorityResource`, no `PreemptiveResource` anywhere; direct SimPy test in `test_priority.py` passes |
| FIFO order preservation | `test_priority.py`: FIFO run with 1 analyst, $\lambda = 20$/h, 0 inversions |
| Priority jumping | Same test file: under Priority, a Critical starts before an earlier-submitted Low; Critical mean waiting < Low mean waiting |
| Alert accounting | `src/validation.py::check_accounting`; tests pass for baseline, correlation, and surge; every raw alert belongs to exactly one incident |
| Queue integral | Fixed in Phase 2: stable sort by time only. Little's Law check is now exact (relative difference ~1e-16) when effective $\lambda = N^{raw}/T^{end}$ is used |
| M/M/c validation | `erlang_c(2,1) = 1/3`, $E[W_q] = 3.33$ min for $\lambda=6$, $\mu=6$, $c=2$; simulation-vs-theory test passes within a wide band |
| Reproducibility | Same seed gives identical metrics and arrival times; different seed differs |
| Experiments with t-CI | `src/experiments.py::summarize_results` uses $t_{0.975,n-1}$; CI low ≤ mean ≤ high in tests |
| Optimisation cost model | Salary $c \times 30 \times 8$ + penalty $200 \times V$; 10 configurations evaluated; sorted by cost |
| CSV export | `src/export.py` writes alert, incident, metric, and experiment DataFrames |
| Config validation | Sums to 1 checked for severity, source, and surge severity; ranges checked for FP, service means, analysts, rates |

## A2. Bugs found

| # | Bug | Location | Severity | Evidence / impact |
|---|---|---|---|---|
| B1 | **Baseline policy is Priority, not the approved FIFO.** Scenario A, base config, and all previous results used Priority. | `config/base.yaml: policy: PRIORITY`; `src/config.py` default `PRIORITY`; `src/experiments.py::scenario_config("A")` does not set policy; `config/scenarios.yaml` A; `README.md` baseline line; `dashboard/app.py` selectbox order | **Critical** | Previous Scenario A mean waiting 13.8 min / Critical 4.0 min and Scenario H cheapest feasible 2 analysts PRIORITY $600 are **not** the approved baseline. They must be discarded as baseline results (preserved in `previous_5rep_priority_baseline/`). |
| B2 | **Scenario D does not compare policies.** `scenario_config("D")` returns only FIFO, and `run_experiments.py` runs only that one config for D. No fair FIFO-vs-Priority table is produced. | `src/experiments.py`, `experiments/run_experiments.py` | **Critical** | Acceptance criterion "Scenario D compares FIFO and Priority fairly" fails. |
| B3 | **Redundant self-assignment in metrics.** `metrics["mean_queue_waiting_critical"] = metrics["mean_queue_waiting_critical"]` (twice). | `src/metrics.py:153-154` | Low | Harmless, but sloppy and confusing; removed. |
| B4 | **Dashboard tab names do not match Phase E.** Existing tabs: Overview, Alert monitoring, Analyst workload, Queue analytics, Scenario comparison, Optimisation, Export. Required: Overview, System Configuration, Queue Performance, Severity Analysis, Surge Analysis, Correlation Analysis, Experiments & Optimization. No Surge Analysis or Correlation Analysis tab exists. | `dashboard/app.py` | **High** | A user cannot verify surge or correlation effects in the dashboard as specified. |
| B5 | **Dashboard has no System Configuration page.** SLA thresholds, severity/source/FP/service tables, and the full config are not displayed. | `dashboard/app.py` | High | The dashboard does not show what it is simulating. |
| B6 | **Dashboard sidebar does not expose surge multiplier/start/duration or FP scale.** Only a surge on/off checkbox. Correlation has no window control. | `dashboard/app.py` | Medium | Approved surge parameters cannot be changed from the dashboard. |
| B7 | **`AlertGenerator.next_alert` is dead code.** It maintains a separate `_next_id` that the engine never uses; the engine uses `len(alerts)` as the id. | `src/generator.py` | Low | Confusing; removed. |
| B8 | **Mean queue length / Little's Law documentation mismatch (fixed in Phase 2, re-verified here).** The original sort by `(time, queue)` reordered same-time submit/start events and inflated the integral. Fixed with stable sort by time only. The Little's Law check now must use effective $\lambda = N^{raw}/T^{end}$, not nominal $\lambda_0$, because $T^{end}$ includes the drain tail. | `src/metrics.py`, `src/validation.py` | Medium, fixed | Before the fix, $L_q$ was 0.93 vs true 0.50 for seed 1000. After the fix, relative difference ~1e-16. |

## A3. Mathematical inconsistencies

| # | Issue | Location | Resolution |
|---|---|---|---|
| M1 | Phase 1 §13.1 fixes baseline A to severity-priority, with a note "If FIFO is preferred as baseline, Scenario D is unchanged but the baseline numbers change." The audit prompt now approves FIFO as baseline. Phase 1 is therefore superseded on this one point. | `docs/02-mathematical-model.md` §13.1, §13 scenarios, §17.2, §17.3 item 9; `docs/02b-queueing-mathematics.md` baseline line | Corrected in the documents with a dated correction note (2026-12-07, Audit Phase B). All other Phase 1 equations are unchanged. |
| M2 | Utilisation has two definitions in the code: `utilization` over $[0, T^{end}]$ and `utilization_horizon` over $[0, H]$. Phase 1 §10 defines the primary as over $T^{end}$ and the horizon version as a comparison. The summary tables only reported the $T^{end}$ version, so a reader comparing to $\rho = 0.75$ saw ~0.69 and could think the engine was wrong. | `src/metrics.py`, `src/experiments.py::SUMMARY_METRICS` | Both are now reported in summaries. Optimisation F3 continues to use the $T^{end}$ version, as in Phase 1, and the audit report states this explicitly. |
| M3 | FP mean service is "exactly half TP" as an approved decision, but `SimulationConfig.validate()` does not enforce it. The M/M/c validation test intentionally overrides FP means to 10 min (equal to TP), which would fail such an enforcement. | `src/config.py`, `tests/test_validation.py` | Not enforced in `validate()`. Instead, a `fp_service_is_half()` check is added and a test asserts the **base config** satisfies it. The validation-case override is documented as an intentional exception. |
| M4 | Confidence intervals for non-negative metrics can have a negative lower bound (e.g. Scenario A mean waiting CI −4.4 to 32.0 min with 5 replications). This is a known limitation of the symmetric $t$-interval, not a code bug. | `src/experiments.py::summarize_results` | $t$-CI remains primary. A bootstrap percentile CI is added as a supplementary column, and the final report will explain negative lower bounds. |
| M5 | Scenario F result with 5 replications looked counter-intuitive (lower FP → longer waiting). This is **not** a bug: lower FP means more TP alerts, which have longer service times, so mean service and utilisation rise. The audit confirms the mechanism in the code and the numbers. | `src/experiments.py::run_fp_experiment` | Keep the result; explain it in the final summary. Do not "fix" it by changing the model. |

## A4. Configuration mismatches

| File | Mismatch |
|---|---|
| `config/base.yaml` | `policy: PRIORITY` → must be `FIFO` |
| `src/config.py` | Default `policy = SchedulingPolicy.PRIORITY` → must be `FIFO` |
| `config/scenarios.yaml` | Scenario A description and policy say Priority → must say FIFO |
| `README.md` | Baseline line says "priority queue" → must say "FIFO queue" |
| `dashboard/app.py` | Selectbox lists PRIORITY first and defaults to it → must list FIFO first and default to FIFO |
| `docs/02-mathematical-model.md` | Baseline policy Priority in §13.1, §13, §17.2, §17.3 item 9 → corrected to FIFO with a dated note |
| `docs/02b-queueing-mathematics.md` | Baseline line says severity-priority → corrected to FIFO |
| `docs/01-architecture.md` | Dashboard page list (§6.5) uses the old tab names; Phase E supersedes it → correction note added |
| `docs/SOC_Architecture.md` | **Stray duplicate, unapproved.** Different severity probabilities (Critical 5% etc.), different scope notes, and a mention of possibly using `PreemptiveResource`. This file is **not** the approved architecture (`docs/01-architecture.md` is). It must not be cited. Moved to `docs/archive/SOC_Architecture-early-draft.md` with a warning header. |

All other approved values were verified and match: $\lambda_0 = 9$/h, $H = 8$ h, $c = 2$, lognormal $\sigma = 0.6$, FP means exactly half TP in base config, surge $2.5\times$ / 120 min / 60 min, correlation $W = 10$ min / +2 min per child, SLA 15/60/240/480 min, escalation 60 min, $M^{rep} = 30$, base seed 1000, drain 240 min, cost $30$/h, penalty $200$, utilisation cap 0.85.

## A5. Missing features

| # | Missing | Where it belongs |
|---|---|---|
| F1 | Scenario D fair comparison function | `src/experiments.py::run_policy_comparison` (new) and `experiments/run_experiments.py` D branch |
| F2 | Raw per-replication CSVs | `experiments/run_experiments.py` must save `scenario_X_replications.csv` for every scenario, not only summaries |
| F3 | Bootstrap CI as supplementary analysis | `src/experiments.py::bootstrap_ci` (new) |
| F4 | Dashboard `components.py` and `theme.py` | `dashboard/` — required by the architecture, missing before audit |
| F5 | Dashboard Surge Analysis and Correlation Analysis tabs | `dashboard/app.py` — required by Phase E |
| F6 | Tests for: config validation, FP-half, surge boundaries, drain timeout / pending, non-preemptive behaviour, correlation delay/service, queue integral with same-time events, utilisation, Little's Law assertion, dashboard data preparation | `tests/` — new files `test_config.py`, `test_correlation.py`, `test_engine_extra.py`, `test_dashboard.py`, plus additions to existing files |
| F7 | Validation report | `docs/03-validation-report.md` — required by the architecture, missing before audit; created in Phase I as a short validation summary (not the final academic report) |
| F8 | `utilization_horizon`, `mean_total_waiting`, `mean_service_time`, `correlation_ratio`, `fp_busy_share` in experiment summaries | `src/experiments.py::SUMMARY_METRICS` |

## A6. Potential statistical errors — checked, none found as code bugs

- **Single-run conclusions:** Previous 5-replication runs had very wide CIs (e.g. A mean waiting CI −4.4 to 32.0 min). That is a sample-size problem, not a code bug. Final runs use 30 replications.
- **Common random numbers:** `run_scenario` uses seed `base_seed + m` in every scenario, so paired comparisons share streams as far as the generator order allows. Surge and correlation change the stream after the point where they diverge; this is documented in Phase 1 §14.4 and is not treated as a bug.
- **Surge thinning:** Verified by code inspection and by the surge-boundary test added in Phase F. Candidate arrivals are drawn at $\lambda_{max}$ and accepted with probability $\lambda(t)/\lambda_{max}$.
- **No silent normalisation:** `draw_from_probs` raises if probabilities do not sum to 1 within $10^{-6}$; `SimulationConfig.validate()` raises on the same condition. NumPy's `choice` is not relied on to normalise.

## A7. Recommended corrections (all implemented in Phases B–F)

1. Change baseline policy to FIFO everywhere listed in A4.
2. Implement Scenario D as a paired FIFO-vs-Priority comparison.
3. Restructure the dashboard to the 7 Phase E tabs; add `theme.py` and `components.py`; expose surge and correlation controls.
4. Remove the redundant self-assignment in `metrics.py`; remove dead `next_alert`.
5. Add `fp_service_is_half()` and a base-config test for it.
6. Add bootstrap CI columns to summaries.
7. Add the missing tests in F6; do not change tests to make wrong code pass.
8. Move the stray `SOC_Architecture.md` duplicate to `docs/archive/` with a warning.
9. Run final 30-replication experiments only after Phases A–F pass.
10. Preserve the previous 5-replication Priority-baseline results in `experiments/results/previous_5rep_priority_baseline/`; do not present them as baseline results.

---

## Audit conclusion

The engine, generator, metrics, and validation are fundamentally sound. The critical failure was **baseline inconsistency**: the approved baseline is FIFO, the implementation used Priority, and Scenario D did not actually compare policies. The dashboard also did not match the required 7-section structure. Both are fixed in this audit, with evidence in the phases that follow. No working functionality was deleted.
