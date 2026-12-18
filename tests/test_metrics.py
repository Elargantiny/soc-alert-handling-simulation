"""Tests for metrics: hand-crafted results with known answers."""
from __future__ import annotations

from src.config import SimulationConfig
from src.metrics import compute_metrics, mean_queue_length
from src.models import AlertSource, Incident, RawAlert, RunResult, Severity, Verdict


def _handcrafted_result() -> RunResult:
    cfg = SimulationConfig.from_dict({"duration_hours": 1.0, "arrival_rate": 6.0, "analysts": 1})
    # Two incidents, each one alert, both completed.
    # Incident 1: submit 0, start 10, end 20 (service 10, wait 10).
    # Incident 2: submit 5, start 20, end 30 (service 10, wait 15).
    alerts = [
        RawAlert(alert_id=0, arrival_time=0.0, source=AlertSource.SIEM, severity=Severity.CRITICAL, verdict=Verdict.TP, incident_id=0, correlation_delay=0.0, queue_waiting=10.0, total_waiting=10.0, response_time=20.0, service_start=10.0, service_end=20.0, sla_violated=False, status="completed"),
        RawAlert(alert_id=1, arrival_time=5.0, source=AlertSource.SIEM, severity=Severity.LOW, verdict=Verdict.FP, incident_id=1, correlation_delay=0.0, queue_waiting=15.0, total_waiting=15.0, response_time=25.0, service_start=20.0, service_end=30.0, sla_violated=False, status="completed"),
    ]
    incidents = [
        Incident(incident_id=0, root_alert_id=0, source=AlertSource.SIEM, severity=Severity.CRITICAL, verdict=Verdict.TP, arrival_time=0.0, submit_time=0.0, start_time=10.0, end_time=20.0, service_time=10.0, alert_ids=[0], status="completed"),
        Incident(incident_id=1, root_alert_id=1, source=AlertSource.SIEM, severity=Severity.LOW, verdict=Verdict.FP, arrival_time=5.0, submit_time=5.0, start_time=20.0, end_time=30.0, service_time=10.0, alert_ids=[1], status="completed"),
    ]
    return RunResult(config=cfg, seed=1, alerts=alerts, incidents=incidents, queue_series=[(0.0, 0), (0.0, 1), (5.0, 2), (10.0, 1), (20.0, 0)], end_time=30.0)


def test_mean_waiting_and_response():
    result = _handcrafted_result()
    m = compute_metrics(result)
    assert m["mean_queue_waiting"] == 12.5  # (10 + 15) / 2
    assert m["mean_response_time"] == 22.5  # (20 + 25) / 2
    assert m["mean_service_time"] == 10.0
    assert m["mean_queue_waiting_critical"] == 10.0
    assert m["mean_queue_waiting_low"] == 15.0


def test_mean_queue_length_integral():
    # Q=1 from 0-5, Q=2 from 5-10, Q=1 from 10-20, Q=0 from 20-30.
    # Integral = 5 + 10 + 10 + 0 = 25; / 30 = 0.8333.
    series = [(0.0, 1), (5.0, 2), (10.0, 1), (20.0, 0)]
    assert abs(mean_queue_length(series, 30.0) - 25.0 / 30.0) < 1e-9


def test_throughput_and_utilization():
    result = _handcrafted_result()
    m = compute_metrics(result)
    assert m["throughput_raw"] == 2.0  # 2 completed / 1 hour
    # Busy 20 minutes of 1 analyst * 30 minutes = 0.6667.
    assert abs(m["utilization"] - 20.0 / 30.0) < 1e-9


def test_sla_violation():
    result = _handcrafted_result()
    # Critical waited 10 min, threshold 15 -> no violation. Make it violate.
    result.alerts[0].queue_waiting = 20.0
    result.alerts[0].sla_violated = True
    m = compute_metrics(result)
    assert m["sla_violations"] == 1
    assert m["sla_violations_critical"] == 1
    assert m["sla_violation_rate"] == 0.5
