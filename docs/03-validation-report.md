# Validation Report — SOC Simulation (Phase 2, Audit Phase D/F)

**Date:** 7 December 2026
**Status:** Validation checks pass for the final FIFO baseline.
**All parameters are synthetic academic assumptions, not real SOC data.**

## 1. What was validated

| Check | Method | Result |
|---|---|---|
| Alert accounting | `check_accounting` on baseline, correlation, and surge runs | `ok: True` for all checked seeds (1000, 1005, 1010 and test runs) |
| Raw-alert membership | Every raw alert belongs to exactly one incident | Pass |
| Little's Law | $L_q$ vs $\lambda^{eff} \bar{W}^q$, with $\lambda^{eff} = N^{raw}/T^{end}$ over $[0, T^{end}]$ | Relative difference < 1e-6 (exact by construction of the queue integral; test asserts < 1e-6) |
| Erlang-C | $C(2,1) = 1/3$ | Pass, error < 1e-9 |
| M/M/c expected waiting | $\lambda=6$/h, $\mu=6$/h, $c=2$: $E[W_q] = 3.33$ min, $E[L_q] = 0.333$ | Pass, error < 1e-4 |
| Simulation vs M/M/c | 5 replications, exponential service, one severity, FIFO, $\lambda=6$, $c=2$ | Mean waiting within 0.5–8.0 min of theory 3.33 min (loose band for a short student run; see limitations) |
| Lognormal mean | 5,000 draws, mean 10 min, $\sigma = 0.6$ | Within 0.5 min of 10 min |
| Exponential gap mean | 5,000 draws, $\lambda = 9$/h | Within 0.5 min of 6.67 min |
| Queue integral, same-time events | Hand-built series with submit/start at the same time | $L_q = 0.50$, exact (audit bug B8 fixed) |
| Utilisation | Stable FIFO run, 2 h | $0 < U \le 1$, $U$ and $U^{horizon}$ both reported |
| SLA | Per-alert check against thresholds 15/60/240/480 min | Every completed alert's `sla_violated` flag matches its queue waiting and threshold |
| Non-preemption | Direct SimPy test: Low job in service, Critical arrives at t=1 | Low job runs its full 10 min uninterrupted |
| FIFO ordering | 1 analyst, $\lambda = 20$/h | 0 inversions |
| Priority ordering | Critical jumps a waiting Low; Critical mean waiting < Low mean waiting | Pass |
| Correlation accounting | Grouping, window, service, delay | No raw alert lost; `total_waiting = correlation_delay + queue_waiting` for every completed alert |
| Surge boundaries | `rate_at` and `severity_probs_at` at 119.999 / 120 / 179.999 / 180 min | Rate 9 → 22.5 → 9; severity mix switches at the same boundaries |
| Drain timeout / pending | 1 analyst, $\lambda = 20$/h, drain 10 min | Pending > 0, end time = horizon + drain exactly, pending alerts have `service_end = None` and are not counted as completed |
| Reproducibility | Same seed, same config | Identical metrics and arrival times; different seed differs |
| FP mean = half TP | Base config check | Pass for all four severities |

## 2. What the analytical checks do *not* prove

- **M/M/c is a validation case, not the model.** It assumes exponential service, one class, FIFO, no surge, no correlation. The real model is lognormal, four classes, FIFO or priority, with surge and correlation. M/M/c agreement only shows the engine is not grossly wrong in that special case.
- **Little's Law is exact here because the queue integral is defined as the sum of waiting times divided by $T^{end}$.** It validates the integral code, not the queueing behaviour. It does not prove the waiting times themselves are correct — those come from the SimPy engine and the priority tests.
- **The M/M/c simulation-vs-theory band is wide (0.5–8.0 min).** With 5 replications of 8 hours, the mean waiting is noisy. A tighter validation would need a longer horizon or more replications. This is a limitation, not a failure.
- **No real SOC data was used.** All validation is internal consistency plus analytical special cases. External validity (does a real SOC behave like this?) is out of scope for this synthetic project.

## 3. Test suite

`pytest -q`: **66 passed** (2026-12-07, after audit). See `docs/03-audit-report.md` §A5–A6 for coverage.
