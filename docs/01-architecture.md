# SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation

## Architecture Design Document

**Project:** SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation  
**Student:** Solo project, one student  
**Language:** Python 3 only. No MATLAB. No Arena.  
**Status:** Architecture finalised. No full implementation code yet.  
**Date:** 7 December 2026  
**Version:** 1.0 — for approval before Phase 2 (implementation)

> This document is the contract for the build. If a later file disagrees with this document, this document wins until it is formally updated.

---

## 1. Project Scope and Objectives

### 1.1 Scope

**In scope**

- A reproducible discrete-event simulation of a Security Operations Center (SOC) that receives, queues, investigates, and escalates security alerts.
- Alert sources: SIEM, Firewall, IDS/IPS, EDR.
- Severity levels: Critical, High, Medium, Low.
- Verdicts: True Positive (TP) and False Positive (FP).
- Analysts as a limited, shared resource, from 1 to 5 in experiments.
- Two scheduling policies: FIFO and severity-priority.
- Attack surges: a temporary increase in arrival rate.
- Alert correlation: grouping similar alerts into one incident, on vs off, with stated assumptions.
- Metrics, experiments with replications, scenario comparison, and cost-vs-SLA optimisation.
- A dark-themed Streamlit dashboard, CSV exports, tests, a validation report, a full academic report, and a presentation.

**Out of scope**

- No connection to a real SOC, real SIEM, or real alert data.
- No live threat intelligence, no malware analysis, no network packet capture.
- No automated response or blocking of real systems.
- No user authentication, multi-user accounts, or production deployment.
- No machine-learning alert classifier. TP/FP is assigned by a configured probability in the generator, not predicted from features.
- No real-time streaming. The dashboard runs simulations on demand and visualises completed results, plus a step-wise progress view where feasible.

All parameters are illustrative synthetic assumptions, labelled as such. They are not real SOC data.

### 1.2 Objectives

| ID | Objective | How success is shown |
|---|---|---|
| O1 | Model alert arrivals and service times with justified probability distributions | Distributions, parameters, and justification in the mathematical model; generator tests pass |
| O2 | Simulate multiple analysts and priority-based queues | SimPy `PriorityResource`, priority semantics tested explicitly |
| O3 | Measure waiting time, response time, throughput, queue length, utilisation, SLA violations, and critical-alert delays | Metrics module produces all of them per alert, per severity, and per run |
| O4 | Compare staffing levels and queue strategies | Scenarios C and D, same seeds where practical, with confidence intervals |
| O5 | Simulate sudden cyberattack alert surges | Surge configuration, Scenario B, queue and waiting-time impact shown |
| O6 | Study the impact of false positives and alert correlation | Scenarios F and G, with correlation assumptions stated |
| O7 | Find a cost-effective staffing level while meeting defined performance targets | Optimisation module, explicit cost assumptions, feasible set, recommended level, no claim of global optimality unless demonstrated |

### 1.3 Research questions

**Main question:** What is the minimum-cost analyst staffing level and queue policy that keeps Critical alerts within SLA during normal load and during a surge, without letting overall waiting time and SLA violations become unacceptable?

**Sub-questions**

1. How does waiting time by severity change when analysts increase from 1 to 5?
2. Does severity-priority help Critical alerts enough to justify the extra delay it causes to Low alerts?
3. How much does a surge degrade response time, and how many extra analysts would absorb it?
4. How much analyst time is wasted on false positives?
5. How much does alert correlation reduce effective load?

---

## 2. Problem Statement

A SOC receives a continuous, random stream of alerts. Most alerts are low severity or false positives, but a small number are Critical and time-sensitive. Analysts are expensive and limited, so the SOC cannot simply hire its way out of every peak.

If there are too few analysts, queues grow, Critical alerts wait too long, SLA targets are missed, and real incidents are detected late. If there are too many analysts, utilisation falls, cost rises, and analysts sit idle most of the time.

FIFO feels fair, but it lets a Low alert block a Critical alert that arrived one second later. Severity-priority feels safer, but it can starve Low alerts. A surge makes the trade-off worse: arrival rate jumps for a short period, and a system that was stable at normal load can become unstable.

The problem is therefore a queueing and resource-allocation problem, not only a security problem. It needs a model that can be run many times, with controlled randomness, so staffing and policy can be compared fairly before any real hiring decision.

**Why simulation, not only queueing theory?** Closed-form M/M/c results are useful for validation in simple cases, but they do not handle priority queues with four severity classes, different service times by severity and by TP/FP, surges, correlation, and SLA rules in one model. Simulation handles all of them, and theory is used to check the simulation where the assumptions overlap.

---

## 3. Requirements

### 3.1 Functional requirements

| ID | Requirement |
|---|---|
| FR1 | Configure simulation duration, arrival rate, analyst count, severity distribution, service-time parameters, false-positive rate, surge settings, scheduling policy, and random seed |
| FR2 | Generate alerts from SIEM, Firewall, IDS/IPS, and EDR, with severity and TP/FP assigned by configured probabilities |
| FR3 | Simulate analysts as a limited SimPy resource, with explicit queueing |
| FR4 | Support FIFO and severity-priority scheduling, with priority semantics tested |
| FR5 | Support a surge: start time, duration, and arrival-rate multiplier |
| FR6 | Support alert correlation on/off, with a stated reduction rule, and log correlated alerts as merged, never silently dropped |
| FR7 | Track every alert from arrival to completion: arrival, queue start, service start, service end, waiting time, response time, outcome, escalation flag |
| FR8 | Escalate alerts that meet a defined rule, for example Critical TP, or any alert exceeding a waiting-time threshold |
| FR9 | Compute per-run and per-severity metrics: mean waiting time, mean response time, throughput, mean and maximum queue length, analyst utilisation, SLA violations, critical-alert delay |
| FR10 | Run named scenarios A to H, each with multiple replications and controlled seeds |
| FR11 | Compare scenarios with means, standard deviations, and 95% confidence intervals where appropriate |
| FR12 | Optimise staffing and policy against explicit cost and SLA constraints, and return the feasible set, not only one answer |
| FR13 | Provide a Streamlit dashboard with Overview and controls, Alert Monitoring, Analyst Workload, Queue and Response-Time Analytics, Scenario Comparison, Staffing and Cost Optimisation, and Export |
| FR14 | Export alert-level logs, run summaries, and experiment results as CSV |
| FR15 | Validate every generated alert is accounted for: completed + in-system at end + merged by correlation = generated |
| FR16 | Validate simple cases against analytical M/M/c and Little's Law where assumptions permit, and report the difference |

### 3.2 Non-functional requirements

| ID | Requirement | Target |
|---|---|---|
| NFR1 | Reproducibility | Same seed and config produce the same results |
| NFR2 | Correctness | All tests pass; no alert is lost without a log entry |
| NFR3 | Performance | Baseline run (8 simulated hours, about 2 analysts) completes in seconds on a normal laptop; a full experiment set completes in minutes, not hours |
| NFR4 | Usability | Dashboard labels every number with its unit and definition; unstable configurations show a clear warning before running |
| NFR5 | Stability guard | If utilisation rho >= 1, the dashboard warns the user and the report marks the run unstable |
| NFR6 | Testability | Engine, generator, metrics, and optimisation are pure Python modules with no Streamlit dependency, so they can be tested without the dashboard |
| NFR7 | Maintainability | One responsibility per module; no file contains the whole application; configuration is data, not hard-coded values in the engine |
| NFR8 | Portability | Runs on Windows, macOS, and Linux with Python 3.11+ and `pip install -r requirements.txt` |
| NFR9 | Academic honesty | Synthetic data is labelled synthetic; no invented references; limitations are stated in the report |

### 3.3 Key definitions and units

| Term | Unit | Definition |
|---|---|---|
| Arrival rate, lambda | alerts / hour | Mean number of alerts arriving per simulated hour |
| Service time | minutes | Time one analyst spends investigating one alert |
| Service rate, mu | alerts / hour / analyst | 60 / mean service time in minutes |
| Waiting time | minutes | Service start minus arrival |
| Response time | minutes | Service end minus arrival, that is waiting + service |
| Throughput | alerts / hour | Alerts completed divided by simulated hours |
| Utilisation, rho | fraction 0 to 1 | Busy analyst-time divided by available analyst-time; also lambda / (c x mu) in theory |
| Queue length | alerts | Number waiting, not in service, at a sampled time |
| SLA violation | count and % | Alert whose waiting time exceeds its severity SLA target |
| Critical delay | minutes | Mean and 95th percentile waiting time for Critical alerts |

**Illustrative SLA targets (assumptions, not industry standards):** Critical 15 min to start, High 60 min, Medium 240 min, Low 480 min. These are configurable and will be stated as assumptions in the report.

**Illustrative cost assumptions (to be finalised in the optimisation phase):** analyst cost per hour, plus a penalty cost per SLA violation. The exact numbers will be stated in the optimisation module and report, and sensitivity to them will be tested.

---

## 4. System Architecture

### 4.1 Architecture diagram

Mermaid diagram, also readable as a layered description below it.

```mermaid
flowchart TB
    User[User / Student / Examiner] --> Dash[Streamlit Dashboard]
    Dash --> Exp[Experiment Orchestrator]
    Dash --> Opt[Optimisation]
    Dash --> Viz[Visualisation - Plotly]

    Exp --> Engine[Simulation Engine - SimPy]
    Exp --> Metrics[Metrics & Statistics]
    Exp --> Export[Export - CSV]

    Engine --> Gen[Alert Generator]
    Engine --> Sched[Scheduling Policy]
    Engine --> Res[Analyst Resource]

    Gen --> Dist[Distributions - NumPy / SciPy]
    Metrics --> Stats[Statistics - SciPy]
    Opt --> Metrics
    Viz --> Metrics

    Config[Config - YAML / dataclass] --> Dash
    Config --> Engine
    Config --> Exp
    Config --> Opt

    Engine --> Log[Event Log - Pandas DataFrame]
    Log --> Metrics
    Log --> Export
```

ASCII version, for the report:

```
+--------------------------------------------------------------+
|  PRESENTATION LAYER                                          |
|  Streamlit dashboard: controls, tabs, charts, warnings       |
+--------------------------------------------------------------+
|  APPLICATION LAYER                                           |
|  Experiments runner  |  Optimisation  |  Visualisation       |
+--------------------------------------------------------------+
|  SIMULATION LAYER                                            |
|  SimPy engine  |  Alert generator  |  Scheduling policy    |
|  Analyst resource (PriorityResource)  |  Surge & correlation |
+--------------------------------------------------------------+
|  DATA & ANALYSIS LAYER                                       |
|  Event log (Pandas)  |  Metrics  |  Statistics / validation|
+--------------------------------------------------------------+
|  CONFIGURATION                                               |
|  YAML + dataclasses, seeds, scenarios, SLA, costs            |
+--------------------------------------------------------------+
```

### 4.2 How data flows

1. The user sets a configuration in the dashboard, or loads a named scenario from YAML.
2. The configuration is validated. Utilisation is estimated. If rho >= 1, a warning is shown.
3. The experiment orchestrator creates a seeded random-number generator for each replication.
4. The alert generator produces alerts over simulated time, using Poisson arrivals and the configured severity and FP probabilities.
5. The SimPy engine places each alert in the queue, requests an analyst, waits, serves, logs every event, and releases the analyst.
6. The event log becomes a Pandas DataFrame, one row per alert, plus a time series of queue length and utilisation.
7. Metrics are computed from the log, not from in-memory counters that could drift.
8. Visualisation builds Plotly charts from the metrics. Export writes the same data to CSV.
9. Optimisation reads metrics for staffing levels 1 to 5 and both policies, filters to the feasible set that meets SLA and waiting-time constraints, and ranks the feasible set by cost.

### 4.3 Design principles

- **Separation of concerns:** the engine knows nothing about Streamlit. The dashboard knows nothing about SimPy internals. That makes both testable.
- **Configuration as data:** no magic numbers in the engine. Every parameter lives in config.
- **One source of truth:** the event log. Metrics, charts, exports, and validation all read the same log.
- **Explicit queueing:** queue length and waiting time are measured, not inferred.
- **Fail visibly:** unstable configs, missing data, and unaccounted alerts raise a warning or an error, they are never hidden.
- **Deterministic by seed:** same seed plus same config equals same output. Different replications use different, recorded seeds.

### 4.4 Why this layering matters for a solo student

Each layer can be built and tested alone. If the dashboard breaks, the engine still runs from the command line. If a chart is wrong, the CSV still proves the numbers. That is what makes the project defensible in a discussion: the examiner can check the engine, the metrics, and the results independently.

---

## 5. Complete Folder and File Structure

```
soc-alert-simulation/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
│
├── config/
│   ├── base.yaml                 # Default configuration, all parameters
│   ├── scenarios.yaml            # Named scenarios A to H
│   └── surge.yaml                # Surge presets: mild, severe, short, long
│
├── src/
│   ├── __init__.py
│   ├── config.py                 # Dataclasses, YAML loading, validation, rho check
│   ├── models.py                 # Enums and dataclasses: Alert, Analyst, Event, Result
│   ├── distributions.py          # Arrival and service-time distributions
│   ├── generator.py              # Alert generation: source, severity, TP/FP, surge
│   ├── scheduling.py             # FIFO and severity-priority policies
│   ├── engine.py                 # SimPy environment, processes, event logging
│   ├── correlation.py            # Alert correlation rules, on/off
│   ├── metrics.py                # Per-alert and per-run metrics
│   ├── validation.py             # Accounting check, M/M/c, Little's Law
│   ├── experiments.py            # Scenario runner, replications, CI
│   ├── optimization.py           # Cost model, feasible set, recommendation
│   ├── visualization.py          # Plotly chart builders, one function per chart
│   ├── export.py                 # CSV export for logs, summaries, experiments
│   └── utils.py                  # Seeding, time helpers, logging setup
│
├── dashboard/
│   ├── app.py                    # Streamlit entry point, navigation, theme
│   ├── components.py             # Shared UI: metric cards, warnings, tables
│   └── theme.py                  # Dark cybersecurity theme, colours, CSS
│
├── experiments/
│   ├── run_experiments.py        # CLI entry point: run all scenarios, save results
│   └── results/                  # Generated CSVs, created by runs, not committed
│       ├── .gitkeep
│
├── tests/
│   ├── conftest.py               # Shared fixtures, fixed seeds, small configs
│   ├── test_generator.py         # Arrival counts, severity mix, TP/FP rate, seeds
│   ├── test_engine.py            # Completion, accounting, no lost alerts
│   ├── test_priority.py          # Priority semantics: Critical before Low
│   ├── test_metrics.py           # Waiting, response, utilisation, SLA
│   ├── test_validation.py        # M/M/c and Little's Law in simple cases
│   ├── test_experiments.py       # Replications, CI, fair comparison with same seeds
│   ├── test_optimization.py      # Feasible set, cost ranking, constraints
│   └── test_reproducibility.py   # Same seed gives same output
│
└── docs/
    ├── 01-architecture.md        # This document
    ├── 02-mathematical-model.md  # Equations, distributions, parameters (Phase 1)
    ├── 03-validation-report.md   # Validation results and limitations (Phase 4)
    ├── report/
    │   └── outline.md            # Full academic report outline
    └── presentation/
        └── outline.md            # Slide-by-slide outline with speaker notes
```

No file is a placeholder with no purpose. Every file above has a single owner and a test or a consumer.

---

## 6. Description of Every Module

### 6.1 Configuration and data models

| File | Purpose | Inputs | Outputs |
|---|---|---|---|
| `src/config.py` | Load YAML, build typed config objects, validate ranges, compute theoretical rho and warn if unstable | YAML files, dashboard dict | `SimulationConfig`, `ScenarioConfig`, validation errors or warnings |
| `src/models.py` | Define the vocabulary of the system, so every module uses the same types | Nothing, it is the base | `Severity`, `AlertSource`, `Verdict`, `Alert`, `AlertEvent`, `RunResult` |
| `src/distributions.py` | Wrap random distributions in one place, so the maths is auditable | Seed, parameters | Arrival gaps, service times, severity draws |

Key data model, `Alert`, in words: id, arrival time, source, severity, verdict (TP/FP), correlation group id, queue start, service start, service end, analyst id, escalated flag, status. Every later metric is derived from these fields.

### 6.2 Simulation core

| File | Purpose |
|---|---|
| `src/generator.py` | Produce the alert stream. Poisson arrivals by exponential inter-arrival times. Severity by configured probabilities. TP/FP by configured FP rate, which may differ by severity. Apply surge multiplier during the surge window. Yield alerts in arrival order. |
| `src/scheduling.py` | Define the priority number for each alert. FIFO: all alerts have the same priority, order is arrival order. Severity-priority: Critical 0, High 1, Medium 2, Low 3, so SimPy serves the lowest number first. This file is the only place priority logic lives, so it can be tested in isolation. |
| `src/engine.py` | Own the SimPy environment. Create the analyst `PriorityResource` with capacity equal to analyst count. Run the alert process: arrive, log, request analyst with priority, wait, serve for the sampled service time, log completion, release analyst. Handle correlation by merging, and escalation by flagging. Collect the event log. Return a `RunResult`. |
| `src/correlation.py` | Group similar alerts, for example same source and severity arriving within a short window, into one incident. Merged alerts are logged as merged, with a group id, and count as one service task. Correlation off means no merging. Assumptions are explicit: window length, grouping keys, and service time for a merged group. |

### 6.3 Analysis

| File | Purpose |
|---|---|
| `src/metrics.py` | Compute everything from the event log: mean and percentile waiting and response time by severity, throughput, mean and maximum queue length, utilisation, SLA violations by severity, critical delay, escalation count. Return a typed summary, not loose numbers. |
| `src/validation.py` | Three checks. 1) Accounting: generated equals completed plus in-system plus merged. 2) Little's Law: measured mean number in system against lambda times mean response time. 3) M/M/c check in the simple single-class, exponential case: simulated waiting time against the analytical value, with the difference reported. |
| `src/experiments.py` | Run a scenario for N replications with controlled seeds. Use common random numbers where practical, meaning the same seed stream for the same replication index across scenarios, so comparisons are fair. Aggregate means, standard deviations, and 95% confidence intervals. |
| `src/optimization.py` | Define the cost model: analyst cost per hour times analysts times duration, plus penalty per SLA violation. Apply constraints: for example Critical mean waiting time below target, overall SLA violation rate below target, utilisation below a ceiling. Return the feasible set sorted by cost, the recommended staffing and policy, and the trade-off table. State clearly that this is the best among the tested levels, not a proven global optimum. |

### 6.4 Presentation and export

| File | Purpose |
|---|---|
| `src/visualization.py` | One Plotly builder per chart: arrivals over time, severity distribution, queue length over time, waiting time by severity, utilisation, throughput, SLA violations, scenario comparison. No simulation logic here, only charting from metrics. |
| `src/export.py` | Write alert-level logs, run summaries, and experiment tables to CSV with a stable column order and a header that records config and seed. |
| `src/utils.py` | Seeding helpers, time conversion between minutes and hours, and logging setup. Small, shared, and tested. |

### 6.5 Dashboard

| File | Purpose |
|---|---|
| `dashboard/app.py` | Streamlit entry point. Sidebar controls for all parameters. Tabs for the seven pages. Calls the experiment and optimisation modules, never re-implements them. Shows warnings for unstable configs. |
| `dashboard/components.py` | Reusable cards: KPI card, SLA badge, warning box, results table. Keeps `app.py` readable. |
| `dashboard/theme.py` | Dark cybersecurity theme: background, accent colours for severity, chart defaults, CSS. Severity colours are fixed across the whole dashboard: Critical red, High orange, Medium yellow, Low blue or grey. |

Dashboard pages, in order (corrected 2026-12-07, Audit Phase E, which supersedes the list below in the original architecture): 1 Overview, 2 System Configuration, 3 Queue Performance, 4 Severity Analysis, 5 Surge Analysis, 6 Correlation Analysis, 7 Experiments & Optimization. Export (CSV download) is available from the Overview and Experiments & Optimization pages. Original architecture list: 1 Overview and simulation controls, 2 Alert monitoring and severity distribution, 3 Analyst workload and utilisation, 4 Queue and response-time analytics, 5 Scenario comparison, 6 Staffing and cost optimisation, 7 Exportable reports.

### 6.6 Tests

Each test file maps to one module, so a failure points to the exact place. `conftest.py` provides a small, fast, fixed-seed configuration for all tests. Tests cover: arrival generation, service completion, priority handling, metrics, reproducibility, edge cases (1 analyst, 0 surge, 100% FP, very low arrival rate), and utilisation. No test depends on the dashboard.

### 6.7 Experiments runner

`experiments/run_experiments.py` is the command-line way to reproduce every result in the report without opening the dashboard. It loads `config/scenarios.yaml`, runs all scenarios, and writes CSVs to `experiments/results/`. The report numbers must come from these files.

---

## 7. Technology Justification

| Technology | Role | Why it is chosen | Alternative rejected, and why |
|---|---|---|---|
| Python 3.11+ | Main language | Readable, standard for simulation and data work, one language for the whole project | MATLAB: not required, licence cost, weaker dashboard story. Arena: not required, proprietary, no code control |
| SimPy 4.x | Discrete-event engine | Mature, event-based, `PriorityResource` gives priority queues directly, reproducible with seeds | Writing a custom event loop: more code, more bugs, harder to defend academically |
| NumPy | Numerical work | Fast arrays, random distributions, reproducible generators | Pure Python random only: slower, less clear for statistics |
| Pandas | Data handling | Event log as DataFrame, grouping by severity, CSV export, time series | Manual lists and dicts: error-prone for metrics |
| SciPy | Statistics | Confidence intervals, distribution fitting and checks where appropriate | Hand-rolled statistics: risk of formula errors |
| Plotly | Interactive charts | Interactive, works natively in Streamlit, clear legends and hover values | Matplotlib only: static, less suited to a dashboard |
| Streamlit | Dashboard | Fast to build, Python only, no HTML or JavaScript needed, good for a solo student | Flask plus JavaScript: much more work for the same result |
| Pytest | Testing | Simple, standard, fixtures for fixed seeds | Unittest only: more boilerplate for the same coverage |
| YAML | Configuration | Human-readable, separates config from code, scenarios are files not code | JSON only: less readable for comments and presets |
| Git | Version control | Track architecture, code, and report changes; recover from mistakes | No version control: unacceptable for a final submission |

**Version notes:** Pin versions in `requirements.txt` at build time, for example `simpy`, `streamlit`, `plotly`, `pandas`, `numpy`, `scipy`, `pytest`, `pyyaml`. The architecture does not depend on an exact patch version, only on the APIs named above.

---

## 8. Development Roadmap and Milestones

Work in phases. Wait for approval after each major phase before proceeding, as requested.

| Phase | Milestone | Work | Exit criteria |
|---|---|---|---|
| Phase 0 | M0: Setup | Create folder structure, `requirements.txt`, README, config files, Git repo | Project installs and imports cleanly |
| Phase 1 | M1: Blueprint and maths | This architecture document plus `02-mathematical-model.md`: variables, assumptions, equations, distributions, parameters, SLA and cost definitions | You approve the architecture and the maths. No code beyond config skeletons. |
| Phase 2 | M2: Engine and tests | `models`, `distributions`, `generator`, `scheduling`, `engine`, `correlation`, `metrics`, `validation`, plus tests | All tests pass. Accounting check is 100%. Priority test passes. Simple case matches M/M/c within a stated tolerance. |
| Phase 3 | M3: Dashboard | Streamlit app, theme, all seven pages, charts, warnings, CSV export | Dashboard runs from a clean install, every control changes the result, unstable config shows a warning. |
| Phase 4 | M4: Experiments | `experiments`, `optimization`, `run_experiments.py`, full runs for scenarios A to H, results in CSV | Every scenario has multiple replications, means and CIs, and the results are reproducible from the saved CSVs. |
| Phase 5 | M5: Report and presentation | Validation report, full academic report, presentation outline with speaker notes and demo instructions | Report covers abstract to references, with no invented references and synthetic data labelled. |
| Phase 6 | M6: Final check | Re-run all tests and experiments, check the ZIP, check the report against the results | Everything in Section 9 is present and consistent. |

**Suggested solo timeline, if working steadily:** Phase 0 half a day, Phase 1 one to two days, Phase 2 three to four days, Phase 3 two to three days, Phase 4 two days, Phase 5 two to three days, Phase 6 half a day. Total about two weeks of focused work, not counting discussion preparation.

**Risks and mitigations**

| Risk | Mitigation |
|---|---|
| Unstable config, rho >= 1, queue explodes | Pre-run rho check, dashboard warning, cap on simulated time in experiments |
| One slow GridSearch-style run, as in the ML project | Keep runs short, use small replications first, then the full set |
| Priority starves Low alerts | Measure waiting time by severity, report it, do not hide it |
| Results depend on one seed | Multiple replications, CIs, common random numbers for fair comparison |
| Dashboard and engine drift apart | Dashboard only calls engine functions, it never copies their logic |

---

## 9. Expected Deliverables

### 9.1 Code and runnable project

- [ ] Complete folder structure from Section 5
- [ ] `requirements.txt` with pinned versions
- [ ] `README.md` with installation and run commands
- [ ] `config/base.yaml`, `config/scenarios.yaml`, `config/surge.yaml`
- [ ] All `src/` modules, all `dashboard/` files, all tests
- [ ] `experiments/run_experiments.py` and its CSV outputs

**Run commands, to be verified in Phase 2 and Phase 3:**

```bash
pip install -r requirements.txt
pytest
python experiments/run_experiments.py
streamlit run dashboard/app.py
```

### 9.2 Dashboard

- [ ] Seven pages, dark cybersecurity theme
- [ ] All controls from FR1
- [ ] All charts: arrivals over time, severity distribution, queue length over time, waiting time by severity, utilisation, throughput, SLA violations, scenario comparison
- [ ] Units and definitions on every chart
- [ ] Warning for unstable configurations
- [ ] CSV export

### 9.3 Experiments and analysis

- [ ] Scenarios A to H, multiple replications each
- [ ] Means, standard deviations, 95% confidence intervals
- [ ] Sensitivity analysis: arrival rate, FP rate, correlation, surge size
- [ ] Cost-vs-SLA optimisation table and recommendation

### 9.4 Academic documentation

- [ ] Validation report: accounting, Little's Law, M/M/c comparison, limitations
- [ ] Full report: abstract, introduction, problem statement, objectives, scope, background, assumptions, conceptual model, mathematical model, methodology, implementation, experimental design, results, discussion, limitations, conclusion, future work, references
- [ ] Presentation: slide-by-slide outline, speaker notes, motivation, architecture, equations, workflow, dashboard screenshots placeholders, scenarios, results, conclusions, live demo instructions

### 9.5 Quality bar for submission

- Every generated alert is accounted for.
- No conclusion is drawn from a single run.
- No synthetic number is presented as real SOC data.
- No reference is invented.
- The project can be re-run from a clean checkout by following the README alone.

---

## Approval

**Architecture status:** Ready for review.  
**Next step after approval:** Phase 1 completion, the mathematical model document, then Phase 2, the simulation engine and tests. No full implementation code will be written until this architecture is approved.
