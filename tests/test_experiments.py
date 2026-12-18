"""Tests for experiments: replications, summaries, and CIs."""
from __future__ import annotations

from src.config import SimulationConfig
from src.experiments import (
    bootstrap_ci,
    run_policy_comparison,
    run_scenario,
    run_staffing_experiment,
    summarize_results,
)


def test_run_scenario_returns_replications(small_config):
    results = run_scenario(small_config, n_replications=3, base_seed=100)
    assert len(results) == 3
    assert all(r.metrics["n_raw"] > 0 for r in results)


def test_summarize_has_ci(small_config):
    results = run_scenario(small_config, n_replications=3, base_seed=100)
    summary = summarize_results(results)
    assert not summary.empty
    assert set(["metric", "mean", "std", "n", "ci_low", "ci_high", "bootstrap_ci_low", "bootstrap_ci_high"]).issubset(summary.columns)
    # CI low <= mean <= CI high.
    for _, row in summary.iterrows():
        assert row["ci_low"] <= row["mean"] <= row["ci_high"]
        assert row["bootstrap_ci_low"] <= row["mean"] <= row["bootstrap_ci_high"]


def test_bootstrap_ci_is_nonnegative_for_nonnegative_metric():
    import numpy as np

    low, high = bootstrap_ci(np.array([0.0, 1.0, 2.0, 5.0, 10.0]))
    assert low >= 0.0
    assert low <= high


def test_policy_comparison_uses_both_policies():
    base = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    df = run_policy_comparison(base, n_replications=2, base_seed=1000)
    assert set(df["policy"]) == {"FIFO", "PRIORITY"}
    assert len(df) == 2
    assert "mean_queue_waiting_critical_mean" in df.columns


def test_staffing_experiment_shape(small_config):
    df = run_staffing_experiment(small_config, analysts_list=[1, 2], n_replications=2, base_seed=100)
    assert len(df) == 2
    assert set(df["analysts"]) == {1, 2}
    assert "mean_queue_waiting_mean" in df.columns
