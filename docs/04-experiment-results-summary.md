# Experiment Results Summary — Final 30-Replication Run

**Date:** 7 December 2026
**Baseline (approved):** Scenario A = 2 analysts, **FIFO**, arrival 9 alerts/hour, 8-hour horizon, lognormal service $\sigma = 0.6$, no surge, no correlation.
**Replications:** 30 per scenario, base seed 1000, replication $m$ uses seed $1000 + m$ (paired seeds across scenarios).
**Files:** `experiments/results/` — summary CSVs, comparison CSVs, and raw per-replication CSVs (`scenario_X_replications.csv`). Previous 5-replication Priority-baseline results are preserved in `experiments/results/previous_5rep_priority_baseline/` and must not be cited as baseline results.
**All values are synthetic academic assumptions, not real SOC data.**

## How to read the numbers

- Mean [95% t-CI] is the primary interval: `mean ± t_{0.975,29} × SD / √30`.
- Bootstrap CI (percentile, 2,000 resamples) is a supplementary column in the summary CSVs. It is non-negative for non-negative metrics, unlike the symmetric t-interval, which can give a negative lower bound for a metric with a large SD relative to its mean (e.g. SLA violations with 5 replications; with 30 replications the t-CIs below are all non-negative except where noted).
- Queue waiting is analyst-queue waiting (start − submission). Response is completion − arrival. SLA is measured on queue waiting.
- Utilisation is over $[0, T^{end}]$; `utilization_horizon` over $[0, H]$ is also in the CSVs and is within 0.01 of it in every scenario below.

## Scenario A — Baseline, 2 analysts, FIFO

| Metric | Mean | SD | 95% t-CI | Bootstrap CI |
|---|---|---|---|---|
| Mean queue waiting (min) | 8.07 | 4.84 | [6.26, 9.87] | [6.45, 9.83] |
| Critical mean queue waiting (min) | 7.78 | 6.35 | [5.41, 10.15] | [5.65, 10.33] |
| Critical p95 queue waiting (min) | 18.56 | 12.37 | [13.95, 23.18] | [14.20, 23.18] |
| Mean response time (min) | 18.14 | 5.60 | [16.05, 20.23] | [16.25, 20.15] |
| Mean queue length | 1.16 | 0.77 | [0.88, 1.45] | [0.92, 1.45] |
| Max queue length | 6.83 | 2.69 | [5.83, 7.84] | [5.90, 7.77] |
| Utilisation | 0.710 | 0.103 | [0.672, 0.748] | [0.675, 0.745] |
| Throughput (raw/hour) | 8.77 | 0.88 | [8.44, 9.09] | [8.45, 9.06] |
| SLA violations (count) | 1.23 | 1.52 | [0.66, 1.80] | [0.73, 1.83] |
| SLA violation rate | 1.72% | 1.98% | [0.98%, 2.46%] | [1.07%, 2.49%] |
| Escalations | 5.27 | 2.30 | [4.41, 6.13] | [4.47, 6.03] |
| Pending raw alerts | 0 | 0 | — | — |
| FP busy share | 25.4% | 6.6% | [22.9%, 27.9%] | [23.2%, 27.9%] |

Mean service time realised was 10.08 min (theory 10.02 min). The system is stable ($\rho \approx 0.75$ theory, $U \approx 0.71$ realised).

## Scenario B — Surge (2.5×, 120–180 min, surge severity mix)

Mean queue waiting **42.33 min** [30.25, 54.41], Critical **42.79 min** [31.31, 54.26], Critical p95 79.55 min, mean response 52.99 min, mean queue length 6.72, max queue 17.33, utilisation 0.848, throughput 10.40/hour, SLA violations 12.43, SLA rate **14.32%** [10.47%, 18.17%], escalations 30.83, pending 0.

Under FIFO, the surge hits Critical alerts as hard as any other severity — Critical waiting (42.79 min) is essentially the overall mean (42.33 min). That is the cost of the FIFO baseline, and it is exactly what Scenario D measures against.

## Scenario C — Staffing, FIFO, 1–5 analysts

| Analysts | Mean queue waiting (min) | Critical mean waiting (min) | Utilisation | SLA rate | Pending raw |
|---|---|---|---|---|---|
| 1 | 98.07 [82.38, 113.76] | 99.11 [83.30, 114.92] | 0.970 | 22.09% | 4.1 |
| 2 | 8.07 [6.26, 9.87] | 7.78 [5.41, 10.15] | 0.710 | 1.72% | 0 |
| 3 | 1.39 [0.90, 1.88] | 0.90 [0.47, 1.34] | 0.478 | 0% | 0 |
| 4 | 0.19 [0.10, 0.27] | 0.27 [0.05, 0.50] | 0.367 | 0% | 0 |
| 5 | 0.01 [0.01, 0.02] | 0.02 [-0.02, 0.06] | 0.294 | 0% | 0 |

The gain from 1 → 2 analysts is enormous, from 2 → 3 is large, and after 3 there is almost nothing left to gain — mean response is already dominated by service time (~10 min) at 3 analysts. One analyst is unstable in practice ($\rho \approx 1.50$ theory, $U = 0.97$ realised, pending 4.1 per shift).

Note: the t-CI lower bound for Critical waiting at 5 analysts is −0.02 min. That is the known limitation of the symmetric t-interval for a non-negative metric with a mean near zero; the bootstrap CI is [0.00, 0.06] min. Do not report a negative waiting time.

## Scenario D — FIFO vs severity-priority, paired seeds, 2 analysts

| Policy | Mean queue waiting (min) | Critical mean waiting (min) | Critical p95 (min) | Mean response (min) | SLA violations | SLA rate |
|---|---|---|---|---|---|---|
| FIFO | 8.07 [6.26, 9.87] | 7.78 [5.41, 10.15] | 18.56 | 18.14 | 1.23 | 1.72% |
| PRIORITY | 11.15 [7.21, 15.10] | **2.42** [1.67, 3.18] | **6.46** | 21.06 | **0.17** | **0.25%** |

Priority cuts Critical waiting by about 5.4 min and Critical p95 by about 12 min, and cuts SLA violations from 1.23 to 0.17 per shift. It pays for that by delaying Low alerts: overall mean waiting rises from 8.07 to 11.15 min and mean response from 18.14 to 21.06 min. Priority does not improve everything; it redistributes waiting from Critical to Low. That is the intended finding, and it is why the optimisation in Scenario H can favour Priority even though the baseline is FIFO.

## Scenario E — Arrival rate, FIFO, 2 analysts

| Arrival rate (/h) | Mean queue waiting (min) | Critical mean waiting (min) | Utilisation | SLA rate | Pending |
|---|---|---|---|---|---|
| 6 | 3.33 [1.81, 4.86] | 2.79 | 0.494 | 0.52% | 0 |
| 9 | 8.07 [6.26, 9.87] | 7.78 | 0.710 | 1.72% | 0 |
| 12 | 26.78 [19.13, 34.43] | 27.79 | 0.870 | 6.30% | 0 |
| 15 | 71.96 [59.59, 84.32] | 71.10 | 0.957 | 18.11% | 0.6 |

Waiting grows non-linearly with load, as queueing theory predicts. At 12/h the system is at the stability edge ($\rho \approx 1.00$); at 15/h it is unstable in practice.

## Scenario F — False-positive scale

| FP scale | Overall FP rate | Mean queue waiting (min) | Critical mean waiting (min) | Utilisation | SLA rate | FP busy share |
|---|---|---|---|---|---|---|
| 0.5 | 24.0% | 16.15 | 14.76 | 0.803 | 3.82% | 10.6% |
| 1.0 | 48.1% | 8.07 | 7.78 | 0.710 | 1.72% | 25.4% |
| 1.5 | 71.2% | 6.10 | 4.92 | 0.642 | 0.92% | 43.0% |

Lower FP means **longer** waiting, not shorter. The mechanism is in the model: FP service is half TP service, so a lower FP rate means more TP alerts, a longer mean service time (11.53 min at scale 0.5 vs 8.96 min at scale 1.5), and higher utilisation. FP alerts still waste time — 43.0% of busy time at scale 1.5 — but the net effect on waiting is measured here, not assumed.

## Scenario G — Correlation on vs off, FIFO, 2 analysts

| | Mean queue waiting (min) | Mean total waiting (min) | Mean response (min) | Utilisation | SLA rate | Correlation ratio |
|---|---|---|---|---|---|---|
| Off (A) | 8.07 | 8.07 | 18.14 | 0.710 | 1.72% | 1.00 |
| On | 7.03 [4.23, 9.82] | **16.52** [13.73, 19.32] | **27.28** [24.22, 30.34] | 0.677 | 1.73% | **0.90** |

Correlation merges about 10% of raw alerts into groups (ratio 0.90), which lowers queue waiting slightly (8.07 → 7.03 min) and utilisation slightly (0.710 → 0.677). It costs a correlation delay of up to 10 min per group, so total waiting and response time rise by about 9 min. Correlation is a trade-off, not a free win, at this load. At higher load or with a larger correlation ratio the queue saving could outweigh the delay; that is a sensitivity to test in the report, not a conclusion from this run.

## Scenario H — Cost vs SLA optimisation (all 10 configurations)

Cost = $30 × analysts × 8 h + $200 × mean SLA violations. Feasible = Critical mean waiting ≤ 15 min, SLA rate ≤ 5%, utilisation ≤ 0.85, mean pending ≤ 2.

| Analysts | Policy | Mean total cost ($) | Salary ($) | Mean SLA violations | Critical waiting (min) | SLA rate | Utilisation | Pending | Feasible |
|---|---|---|---|---|---|---|---|---|---|
| **2** | **PRIORITY** | **513** | 480 | 0.17 | 2.42 | 0.25% | 0.699 | 0 | **Yes — cheapest feasible** |
| 3 | FIFO | 720 | 720 | 0.00 | 0.90 | 0% | 0.478 | 0 | Yes |
| 2 | FIFO | 727 | 480 | 1.23 | 7.78 | 1.72% | 0.710 | 0 | Yes |
| 3 | PRIORITY | 740 | 720 | 0.10 | 1.00 | 0.15% | 0.485 | 0 | Yes |
| 4 | FIFO | 960 | 960 | 0.00 | 0.27 | 0% | 0.367 | 0 | Yes |
| 4 | PRIORITY | 960 | 960 | 0.00 | 0.16 | 0% | 0.366 | 0 | Yes |
| 5 | PRIORITY | 1200 | 1200 | 0.00 | 0.01 | 0% | 0.294 | 0 | Yes |
| 5 | FIFO | 1200 | 1200 | 0.00 | 0.02 | 0% | 0.294 | 0 | Yes |
| 1 | PRIORITY | 3087 | 240 | 14.23 | 13.46 | 26.70% | 0.969 | 11.4 | No — fails F2, F3, F4 |
| 1 | FIFO | 3167 | 240 | 14.63 | 99.11 | 22.09% | 0.970 | 4.1 | No — fails F1, F2, F3, F4 |

**Cheapest feasible configuration among the tested alternatives: 2 analysts, severity-priority, $513 mean total cost.** This is not a proven global optimum — only 10 configurations were tested, and the result is a mean over 30 replications with sampling variation. Note that 2 analysts FIFO ($727) and 3 analysts FIFO ($720) are within $7 of each other; with different seeds or a different penalty the ranking of those two could flip. The robust conclusion is that 2 analysts with priority, or 2–3 analysts under either policy, meet the constraints, while 1 analyst does not under either policy.

**Why Priority wins on cost even though the baseline is FIFO:** the baseline is a reference for comparison, not a recommendation. Priority cuts SLA violations from 1.23 to 0.17 per shift at 2 analysts, saving about $213 in expected penalties for no extra salary. That saving exceeds the extra waiting it imposes on Low alerts, which the cost model does not penalise directly. If Low-alert waiting were penalised, the ranking could change — a limitation to state in the report.
