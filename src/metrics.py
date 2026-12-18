"""Metrics: every performance measure is computed from the event log.

No metric is computed from in-memory counters that could drift. The
event log (alerts + incidents + queue series) is the single source of
truth. See Phase 1 §10 and the equation handbook E24–E35.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd

from .models import RunResult, Severity


def _mean(values: list[float]) -> float:
    return float(np.mean(values)) if values else 0.0


def _percentile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(values, q))


def mean_queue_length(queue_series: list[tuple[float, int]], end_time: float) -> float:
    """Time-weighted mean queue length: (1/T) * integral Q(t) dt.

    Note: the series must be kept in event order. Sorting by
    (time, queue) would reorder same-time submit/start events and
    inflate the integral, so we stable-sort by time only.
    """
    if end_time <= 0 or not queue_series:
        return 0.0
    # Stable sort by time only, preserving original event order at
    # equal times (submit before start at the same instant).
    series = sorted(queue_series, key=lambda x: x[0])
    total = 0.0
    for (t0, q0), (t1, _q1) in zip(series, series[1:]):
        if t1 > end_time:
            break
        total += q0 * (t1 - t0)
    # Tail from the last recorded time to end_time.
    last_t, last_q = series[-1]
    if last_t < end_time:
        total += last_q * (end_time - last_t)
    return total / end_time


def max_queue_length(queue_series: list[tuple[float, int]]) -> int:
    return int(max((q for _t, q in queue_series), default=0))


def utilization_from_incidents(result: RunResult) -> float:
    """Empirical utilisation: busy analyst-minutes / available minutes.

    Busy time is clipped to end_time so a service interrupted by the
    drain timeout counts only up to end_time.
    """
    cfg = result.config
    if result.end_time <= 0 or cfg.analysts < 1:
        return 0.0
    busy = 0.0
    for inc in result.incidents:
        if inc.start_time is None:
            continue
        end = inc.end_time if inc.end_time is not None else result.end_time
        busy += max(0.0, min(end, result.end_time) - inc.start_time)
    return busy / (cfg.analysts * result.end_time)


def utilization_over_horizon(result: RunResult) -> float:
    """Utilisation over the arrival horizon [0, H], for comparison with rho.

    Busy time is clipped to the horizon. This is the figure most
    directly comparable to theoretical utilisation rho = lambda/(c*mu),
    which is defined over the horizon, not over the drain tail.
    """
    cfg = result.config
    horizon = cfg.horizon_min
    if horizon <= 0 or cfg.analysts < 1:
        return 0.0
    busy = 0.0
    for inc in result.incidents:
        if inc.start_time is None or inc.start_time >= horizon:
            continue
        end = inc.end_time if inc.end_time is not None else result.end_time
        busy += max(0.0, min(end, horizon) - inc.start_time)
    return busy / (cfg.analysts * horizon)


def alerts_dataframe(result: RunResult) -> pd.DataFrame:
    """One row per raw alert."""
    rows = [a.to_dict() for a in result.alerts]
    return pd.DataFrame(rows)


def incidents_dataframe(result: RunResult) -> pd.DataFrame:
    """One row per incident."""
    rows = [i.to_dict() for i in result.incidents]
    return pd.DataFrame(rows)


def compute_metrics(result: RunResult) -> dict[str, Any]:
    """Compute all per-replication metrics for a RunResult."""
    cfg = result.config
    alerts = result.alerts
    incidents = result.incidents
    completed_alerts = [a for a in alerts if a.status == "completed"]
    completed_incidents = [i for i in incidents if i.status == "completed"]
    pending_alerts = [a for a in alerts if a.status != "completed"]

    metrics: dict[str, Any] = {}
    # Counts (Phase 1 §10.6)
    metrics["n_raw"] = len(alerts)
    metrics["n_incidents"] = len(incidents)
    metrics["n_completed_raw"] = len(completed_alerts)
    metrics["n_completed_incidents"] = len(completed_incidents)
    metrics["n_pending_raw"] = len(pending_alerts)
    metrics["n_pending_incidents"] = len(incidents) - len(completed_incidents)

    # Waiting / response / service (minutes)
    q_waits = [a.queue_waiting for a in completed_alerts if a.queue_waiting is not None]
    tot_waits = [a.total_waiting for a in completed_alerts if a.total_waiting is not None]
    responses = [a.response_time for a in completed_alerts if a.response_time is not None]
    services = [i.service_time for i in completed_incidents if i.service_time is not None]
    corr_delays = [a.correlation_delay for a in completed_alerts]
    metrics["mean_queue_waiting"] = _mean(q_waits)
    metrics["mean_total_waiting"] = _mean(tot_waits)
    metrics["mean_response_time"] = _mean(responses)
    metrics["mean_service_time"] = _mean(services)
    metrics["mean_correlation_delay"] = _mean(corr_delays)
    metrics["p95_queue_waiting"] = _percentile(q_waits, 95)

    # By severity
    for sev in Severity:
        sev_alerts = [a for a in completed_alerts if a.severity is sev]
        sev_q = [a.queue_waiting for a in sev_alerts if a.queue_waiting is not None]
        sev_r = [a.response_time for a in sev_alerts if a.response_time is not None]
        key = sev.value.lower()
        metrics[f"mean_queue_waiting_{key}"] = _mean(sev_q)
        metrics[f"mean_response_time_{key}"] = _mean(sev_r)
        metrics[f"p95_queue_waiting_{key}"] = _percentile(sev_q, 95)
        metrics[f"n_completed_{key}"] = len(sev_alerts)
        # SLA by severity
        sla_count = sum(1 for a in sev_alerts if a.sla_violated)
        metrics[f"sla_violations_{key}"] = sla_count
        metrics[f"sla_violation_rate_{key}"] = (sla_count / len(sev_alerts)) if sev_alerts else 0.0

    # Critical headline (used by optimisation constraints).
    # The by-severity loop above already filled these keys; no
    # self-assignment is needed here (audit B3).

    # Throughput (per hour, divided by arrival horizon, Phase 1 §10.2)
    metrics["throughput_raw"] = len(completed_alerts) / cfg.duration_hours if cfg.duration_hours else 0.0
    metrics["throughput_incidents"] = len(completed_incidents) / cfg.duration_hours if cfg.duration_hours else 0.0

    # Queue length
    metrics["mean_queue_length"] = mean_queue_length(result.queue_series, result.end_time)
    metrics["max_queue_length"] = max_queue_length(result.queue_series)

    # Utilisation
    metrics["utilization"] = utilization_from_incidents(result)
    metrics["utilization_horizon"] = utilization_over_horizon(result)

    # SLA overall
    sla_total = sum(1 for a in completed_alerts if a.sla_violated)
    metrics["sla_violations"] = sla_total
    metrics["sla_violation_rate"] = (sla_total / len(completed_alerts)) if completed_alerts else 0.0

    # Escalation and correlation
    metrics["escalations"] = sum(1 for i in completed_incidents if i.escalated)
    if alerts:
        metrics["correlation_ratio"] = len(incidents) / len(alerts) if alerts else 1.0
        metrics["correlation_reduction"] = 1.0 - metrics["correlation_ratio"]
    else:
        metrics["correlation_ratio"] = 1.0
        metrics["correlation_reduction"] = 0.0

    # FP share of busy time (diagnostic for Scenario F)
    fp_busy = 0.0
    total_busy = 0.0
    for inc in completed_incidents:
        if inc.service_time is None:
            continue
        total_busy += inc.service_time
        if inc.verdict.value == "FP":
            fp_busy += inc.service_time
    metrics["fp_busy_share"] = (fp_busy / total_busy) if total_busy else 0.0
    metrics["end_time"] = float(result.end_time)
    return metrics
