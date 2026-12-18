"""Tests for optimisation: cost, feasibility, best feasible."""
from __future__ import annotations

from src.config import SimulationConfig
from src.optimization import is_feasible, salary_cost, total_cost


def test_salary_cost():
    cfg = SimulationConfig.from_dict({"analysts": 2, "duration_hours": 8.0, "analyst_hourly_cost": 30.0})
    assert salary_cost(cfg) == 480.0
    assert total_cost(cfg, 6) == 480.0 + 200.0 * 6


def test_is_feasible_pass_and_fail():
    good = {"mean_queue_waiting_critical": 10.0, "sla_violation_rate": 0.02, "utilization": 0.70, "n_pending_raw": 0}
    assert is_feasible(good)["feasible"] is True
    bad = {"mean_queue_waiting_critical": 30.0, "sla_violation_rate": 0.02, "utilization": 0.70, "n_pending_raw": 0}
    result = is_feasible(bad)
    assert result["feasible"] is False
    assert result["F1_critical_wait"] is False


def test_optimization_ranks_by_cost(small_config):
    from src.optimization import evaluate_configurations

    df = evaluate_configurations(small_config, analysts_list=[2, 3], policies=["PRIORITY"], n_replications=2, base_seed=100)
    assert len(df) == 2
    assert "mean_total_cost" in df.columns
    assert "feasible" in df.columns
    # Sorted ascending by cost.
    assert list(df["mean_total_cost"]) == sorted(df["mean_total_cost"])
