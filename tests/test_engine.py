"""Tests for the engine: completion, accounting, no lost alerts."""
from __future__ import annotations

from src.engine import run_simulation
from src.validation import check_accounting


def test_run_completes_and_has_metrics(small_config):
    result = run_simulation(small_config, seed=42)
    assert result.metrics
    assert result.metrics["n_raw"] > 0
    assert result.metrics["n_completed_raw"] > 0
    assert result.end_time > 0
    assert 0.0 <= result.metrics["utilization"] <= 1.0


def test_accounting_holds_baseline(small_config):
    result = run_simulation(small_config, seed=42)
    check = check_accounting(result)
    assert check["ok"], check
    assert check["n_raw"] == check["n_completed_raw"] + check["n_pending_raw"]


def test_accounting_holds_with_correlation(small_config):
    cfg = small_config.copy_with(correlation_enabled=True, correlation_window_min=10.0)
    result = run_simulation(cfg, seed=42)
    check = check_accounting(result)
    assert check["ok"], check
    # Correlation must reduce incidents or leave them equal, never increase.
    assert result.metrics["n_incidents"] <= result.metrics["n_raw"]
    # Every raw alert belongs to exactly one incident.
    assert result.metrics["n_raw"] == sum(i.n_alerts for i in result.incidents)


def test_accounting_holds_with_surge(small_config):
    cfg = small_config.copy_with(surge_enabled=True, surge_multiplier=2.5, surge_start_min=30.0, surge_duration_min=30.0)
    result = run_simulation(cfg, seed=42)
    check = check_accounting(result)
    assert check["ok"], check


def test_every_completed_alert_has_times(small_config):
    result = run_simulation(small_config, seed=42)
    for alert in result.alerts:
        if alert.status == "completed":
            assert alert.service_start is not None
            assert alert.service_end is not None
            assert alert.response_time is not None
            assert alert.response_time >= 0
            assert alert.queue_waiting is not None
            assert alert.queue_waiting >= 0


def test_more_analysts_reduces_waiting(small_config):
    # Same seed, 1 vs 3 analysts: mean waiting should fall.
    # Use a loaded config so the difference is visible.
    cfg1 = small_config.copy_with(analysts=1, arrival_rate=12.0)
    cfg3 = small_config.copy_with(analysts=3, arrival_rate=12.0)
    r1 = run_simulation(cfg1, seed=42)
    r3 = run_simulation(cfg3, seed=42)
    assert r3.metrics["mean_queue_waiting"] < r1.metrics["mean_queue_waiting"]
