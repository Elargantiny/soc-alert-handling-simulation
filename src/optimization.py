"""Cost and optimisation: cheapest feasible staffing and policy.

Cost model (Phase 1 §15, synthetic dollars):
  total = analysts * hourly_cost * hours + penalty * SLA violations.
A configuration is feasible only if it passes all constraints F1–F4.
The result is the best feasible configuration among the tested
alternatives, not a proven global optimum.
"""
from __future__ import annotations

from typing import Any

import pandas as pd

from .config import SimulationConfig
from .experiments import run_scenario, summarize_results


# Feasibility constraints (Phase 1 §15.3, assumptions requiring approval).
CRITICAL_WAIT_MAX_MIN = 15.0
SLA_RATE_MAX = 0.05
UTILIZATION_MAX = 0.85
PENDING_MAX = 2.0


def salary_cost(config: SimulationConfig) -> float:
    """Salary cost for one shift: c * w * H_op."""
    return config.analysts * config.analyst_hourly_cost * config.duration_hours


def total_cost(config: SimulationConfig, sla_violations: float) -> float:
    """Total cost: salary + penalty * violations."""
    return salary_cost(config) + config.penalty_per_sla_violation * float(sla_violations)


def is_feasible(mean_metrics: dict[str, float]) -> dict[str, Any]:
    """Check F1–F4 against mean metrics over replications."""
    checks = {
        "F1_critical_wait": bool(mean_metrics.get("mean_queue_waiting_critical", float("inf")) <= CRITICAL_WAIT_MAX_MIN),
        "F2_sla_rate": bool(mean_metrics.get("sla_violation_rate", float("inf")) <= SLA_RATE_MAX),
        "F3_utilization": bool(mean_metrics.get("utilization", float("inf")) <= UTILIZATION_MAX),
        "F4_pending": bool(mean_metrics.get("n_pending_raw", float("inf")) <= PENDING_MAX),
    }
    checks["feasible"] = bool(all(checks.values()))
    return checks


def evaluate_configurations(
    base: SimulationConfig,
    analysts_list: list[int] | None = None,
    policies: list[str] | None = None,
    n_replications: int = 5,
    base_seed: int | None = None,
) -> pd.DataFrame:
    """Evaluate every (analysts, policy) combination and rank by cost.

    Returns a DataFrame with one row per configuration, sorted by
    mean total cost ascending, with a `feasible` flag.
    """
    levels = analysts_list or [1, 2, 3, 4, 5]
    pols = policies or ["FIFO", "PRIORITY"]
    rows: list[dict[str, Any]] = []
    for c in levels:
        for pol in pols:
            cfg = base.copy_with(analysts=c, policy=pol)
            results = run_scenario(cfg, n_replications=n_replications, base_seed=base_seed)
            summary = summarize_results(results)
            means = {row["metric"]: row["mean"] for _, row in summary.iterrows()}
            # Mean SLA violations (count) for the penalty: use the mean
            # of the per-replication counts, not the rate.
            mean_violations = float(means.get("sla_violations", 0.0))
            cost = total_cost(cfg, mean_violations)
            feasibility = is_feasible(means)
            rows.append(
                {
                    "analysts": c,
                    "policy": pol,
                    "mean_total_cost": cost,
                    "salary_cost": salary_cost(cfg),
                    "mean_sla_violations": mean_violations,
                    "mean_queue_waiting_critical": means.get("mean_queue_waiting_critical", float("nan")),
                    "mean_sla_violation_rate": means.get("sla_violation_rate", float("nan")),
                    "mean_utilization": means.get("utilization", float("nan")),
                    "mean_pending_raw": means.get("n_pending_raw", float("nan")),
                    "feasible": feasibility["feasible"],
                    **{k: v for k, v in feasibility.items() if k != "feasible"},
                }
            )
    df = pd.DataFrame(rows)
    return df.sort_values("mean_total_cost").reset_index(drop=True)


def best_feasible(df: pd.DataFrame) -> pd.Series | None:
    """Return the cheapest feasible row, or None if none is feasible."""
    feasible = df[df["feasible"] == True]  # noqa: E712
    if feasible.empty:
        return None
    return feasible.iloc[0]
