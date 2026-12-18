"""Tests for configuration validation (Phase F)."""
from __future__ import annotations

import pytest

from src.config import SimulationConfig
from src.models import Severity


def test_base_config_is_fifo_baseline():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    assert cfg.policy.value == "FIFO"
    assert cfg.arrival_rate == 9.0
    assert cfg.duration_hours == 8.0
    assert cfg.analysts == 2
    assert cfg.service_sigma == 0.6
    assert cfg.surge_multiplier == 2.5
    assert cfg.surge_start_min == 120.0
    assert cfg.surge_duration_min == 60.0
    assert cfg.correlation_window_min == 10.0
    assert cfg.correlation_extra_min_per_child == 2.0
    assert cfg.sla_thresholds_min[Severity.CRITICAL] == 15.0
    assert cfg.sla_thresholds_min[Severity.HIGH] == 60.0
    assert cfg.sla_thresholds_min[Severity.MEDIUM] == 240.0
    assert cfg.sla_thresholds_min[Severity.LOW] == 480.0
    assert cfg.escalation_wait_min == 60.0
    assert cfg.replications == 30
    assert cfg.seed == 1000
    assert cfg.drain_timeout_min == 240.0
    assert cfg.analyst_hourly_cost == 30.0
    assert cfg.penalty_per_sla_violation == 200.0


def test_fp_service_is_exactly_half_tp_in_base():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    assert cfg.fp_service_is_half()
    for sev in Severity:
        assert cfg.service_mean_fp[sev] == 0.5 * cfg.service_mean_tp[sev]


def test_probabilities_sum_to_one():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    assert abs(sum(cfg.severity_probs.values()) - 1.0) < 1e-9
    assert abs(sum(cfg.source_probs.values()) - 1.0) < 1e-9
    assert abs(sum(cfg.surge_severity_probs.values()) - 1.0) < 1e-9


def test_invalid_severity_sum_rejected():
    with pytest.raises(ValueError):
        SimulationConfig.from_dict(
            {"severity_probs": {"Critical": 0.5, "High": 0.5, "Medium": 0.5, "Low": 0.5}}
        )


def test_invalid_fp_probability_rejected():
    with pytest.raises(ValueError):
        SimulationConfig.from_dict({"fp_probs": {"Critical": 1.5}})


def test_invalid_analysts_rejected():
    with pytest.raises(ValueError):
        SimulationConfig.from_dict({"analysts": 0})


def test_invalid_sigma_rejected():
    with pytest.raises(ValueError):
        SimulationConfig.from_dict({"service_sigma": -0.1})


def test_theoretical_utilization_baseline():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    # rho = 9 / (2 * 60/10.02) ≈ 0.75
    assert 0.70 < cfg.theoretical_utilization() < 0.80
    assert cfg.is_stable()


def test_rate_at_surge_boundaries():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(surge_enabled=True)
    assert cfg.rate_at(0.0) == 9.0
    assert cfg.rate_at(119.999) == 9.0
    assert cfg.rate_at(120.0) == 22.5
    assert cfg.rate_at(179.999) == 22.5
    assert cfg.rate_at(180.0) == 9.0
    assert cfg.rate_at(500.0) == 9.0


def test_severity_probs_at_surge_boundaries():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(surge_enabled=True)
    assert cfg.severity_probs_at(119.0)[Severity.CRITICAL] == 0.08
    assert cfg.severity_probs_at(120.0)[Severity.CRITICAL] == 0.20
    assert cfg.severity_probs_at(180.0)[Severity.CRITICAL] == 0.08
