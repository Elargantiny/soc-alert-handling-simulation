"""Tests for correlation: grouping, window, service, delay, accounting."""
from __future__ import annotations

import pytest

from src.config import SimulationConfig
from src.correlation import CorrelationManager, group_service_time
from src.engine import run_simulation
from src.models import AlertSource, RawAlert, Severity, Verdict


def _alert(alert_id: int, arrival: float, source=AlertSource.SIEM, severity=Severity.HIGH) -> RawAlert:
    return RawAlert(alert_id=alert_id, arrival_time=arrival, source=source, severity=severity, verdict=Verdict.TP)


def _corr_config() -> SimulationConfig:
    return SimulationConfig.from_yaml("config/base.yaml").copy_with(
        correlation_enabled=True, correlation_window_min=10.0, correlation_extra_min_per_child=2.0
    )


def test_group_service_time():
    assert group_service_time(10.0, 1, 2.0) == 10.0
    assert group_service_time(10.0, 2, 2.0) == 12.0
    assert group_service_time(10.0, 4, 2.0) == 16.0


def test_same_source_severity_groups_within_window():
    mgr = CorrelationManager(_corr_config())
    g1, is_new1 = mgr.add(_alert(0, 0.0))
    g2, is_new2 = mgr.add(_alert(1, 5.0))
    assert is_new1 is True
    assert is_new2 is False
    assert g1 is g2
    assert len(g1.alerts) == 2
    assert g1.close_time == 10.0


def test_alert_after_window_starts_new_group():
    mgr = CorrelationManager(_corr_config())
    g1, _ = mgr.add(_alert(0, 0.0))
    g2, is_new = mgr.add(_alert(1, 10.01))
    assert is_new is True
    assert g2 is not g1


def test_alert_at_window_edge_joins():
    mgr = CorrelationManager(_corr_config())
    g1, _ = mgr.add(_alert(0, 0.0))
    g2, is_new = mgr.add(_alert(1, 10.0))
    assert is_new is False
    assert g2 is g1


def test_different_source_or_severity_does_not_group():
    mgr = CorrelationManager(_corr_config())
    _, _ = mgr.add(_alert(0, 0.0))
    _, is_new_source = mgr.add(_alert(1, 1.0, source=AlertSource.EDR))
    _, is_new_sev = mgr.add(_alert(2, 1.0, severity=Severity.LOW))
    assert is_new_source is True
    assert is_new_sev is True


def test_correlation_off_every_alert_is_own_group():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(correlation_enabled=False)
    mgr = CorrelationManager(cfg)
    _, n1 = mgr.add(_alert(0, 0.0))
    _, n2 = mgr.add(_alert(1, 1.0))
    assert n1 is True and n2 is True


def test_correlation_engine_no_alerts_lost_and_delay_separate():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(
        duration_hours=2.0, correlation_enabled=True, seed=1000
    )
    result = run_simulation(cfg, seed=1000)
    # Accounting: every raw alert is in exactly one incident.
    assert result.metrics["n_raw"] == result.metrics["n_completed_raw"] + result.metrics["n_pending_raw"]
    assert sum(i.n_alerts for i in result.incidents) == result.metrics["n_raw"]
    # Correlation delay is separate from queue waiting.
    for alert in result.alerts:
        if alert.correlation_delay is not None and alert.queue_waiting is not None:
            assert alert.total_waiting == pytest.approx(
                alert.correlation_delay + alert.queue_waiting, abs=1e-9
            )
    # With correlation on, there are fewer incidents than raw alerts (usually).
    assert result.metrics["n_incidents"] <= result.metrics["n_raw"]
    assert 0.0 <= result.metrics["correlation_ratio"] <= 1.0
