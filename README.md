# SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

A reproducible SimPy discrete-event simulation of a Security Operations
Center (SOC). Alerts arrive from SIEM, Firewall, IDS/IPS, and EDR,
wait in a queue, and are investigated by a limited team of analysts.
The project compares staffing levels (1–5 analysts) and queue
policies (FIFO vs severity-priority), simulates attack surges, studies
false positives and alert correlation, and finds a cost-effective
staffing level that meets SLA targets.

**All parameters are synthetic illustrative assumptions, not real SOC
data.** See `docs/02-mathematical-model.md` for the full model.

## Installation

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

Python 3.11+ is required.

## Quick start

```bash
# Run one baseline replication and print its metrics
python -m experiments.run_experiments --scenarios A --replications 3

# Run the final experiments: all scenarios, 30 replications, base seed 1000
python -m experiments.run_experiments --all --replications 30

# Run all tests (73 tests)
pytest -q

# Open the dashboard
streamlit run dashboard/app.py
```

## Dashboard

Seven tabs, in order: 1 Overview, 2 System Configuration,
3 Queue Performance, 4 Severity Analysis, 5 Surge Analysis,
6 Correlation Analysis, 7 Experiments & Optimization.
The sidebar controls duration, arrival rate, analysts, policy
(FIFO first — the Scenario A baseline), surge multiplier / start /
duration, correlation window, seed, and replications for comparisons.
A warning appears when theoretical utilisation ρ ≥ 1.
CSV export is available from the Overview and Experiments &
Optimization tabs. The dashboard was launched and verified on
2026-12-07 (Streamlit, localhost:8501, HTTP 200, no traceback).

## Final results (30 replications, base seed 1000)

Full tables, raw replication CSVs, and confidence intervals are in
`experiments/results/` and `docs/04-experiment-results-summary.md`.
Headline numbers, mean [95% t-CI]:

- **A — Baseline, 2 analysts, FIFO:** mean queue waiting 8.07 min [6.26, 9.87], Critical 7.78 min [5.41, 10.15], Critical p95 18.56 min, utilisation 0.71, SLA rate 1.72%, pending 0.
- **B — Surge:** mean waiting 42.33 min, Critical 42.79 min, SLA rate 14.32%, max queue 17.3.
- **C — Staffing (FIFO):** 1 analyst 98.07 min, 2 analysts 8.07 min, 3 analysts 1.39 min, 4 analysts 0.19 min, 5 analysts 0.01 min.
- **D — FIFO vs Priority (paired seeds):** FIFO Critical 7.78 min, Priority Critical 2.42 min; Priority overall mean waiting 11.15 min vs FIFO 8.07 min.
- **E — Arrival rate:** 6/h 3.33 min, 9/h 8.07 min, 12/h 26.78 min, 15/h 71.96 min.
- **F — FP scale:** 0.5× waiting 16.15 min, 1.0× 8.07 min, 1.5× 6.10 min (lower FP means more TP alerts, which take longer).
- **G — Correlation on:** queue waiting 7.03 min vs 8.07 min off, but total waiting 16.52 min vs 8.07 min and response 27.28 min vs 18.14 min; correlation ratio 0.90.
- **H — Optimisation:** cheapest feasible **among the tested alternatives** is **2 analysts, PRIORITY, $513** mean total cost. 2 analysts FIFO is also feasible at $727. 1 analyst is infeasible under both policies.

Previous 5-replication results, which used the old Priority baseline,
are preserved in `experiments/results/previous_5rep_priority_baseline/`
and must not be cited as baseline results.

## Audit (2026-12-07)

See `docs/03-audit-report.md` for the full Phase 2 audit: the critical
finding was that the baseline had been implemented as Priority instead
of the approved FIFO, and Scenario D did not compare policies. Both
were fixed, the dashboard was restructured to the 7 required tabs,
32 new tests were added, and the final 30-replication experiments were
re-run. See also `docs/03-validation-report.md`.

## Project structure

```
soc-alert-simulation/
├── config/          base.yaml, scenarios.yaml, surge.yaml
├── src/             config, models, distributions, generator,
│                    scheduling, engine, correlation, metrics,
│                    validation, experiments, optimization,
│                    visualization, export, utils
├── dashboard/       Streamlit app
├── experiments/     run_experiments.py, results/ (generated CSVs)
├── tests/           pytest suite
└── docs/            architecture, mathematical model, validation report
```

## Baseline (approved 2026-12-07, Audit Phase B)

- Arrival rate 9 alerts/hour, 8-hour shift, 2 analysts, FIFO queue (Scenario A baseline; severity-priority is the alternative in Scenario D)
- Severity: Critical 8%, High 22%, Medium 35%, Low 35%
- Overall FP rate about 48%; mean service about 10.02 min
- Theoretical utilisation rho about 0.75 with 2 analysts
- SLA waiting thresholds: Critical 15, High 60, Medium 240, Low 480 min
- Synthetic costs: $30 per analyst-hour, $200 per SLA violation

## Reproducibility

Every replication uses an explicit seed: replication `m` uses
`base_seed + m`. The same seed and config always give the same result.
Run `pytest` to verify accounting, priority ordering, metrics, and
reproducibility.
