"""Validation: accounting, Little's Law, and M/M/c reference.

These checks prove the engine is correct in cases where the answer is
known from theory. They do not prove the full multi-class model is
correct; they prove the engine reproduces queueing theory when the
model is reduced to the theory's assumptions.
"""
from __future__ import annotations

import math
from typing import Any

from .models import RunResult


def check_accounting(result: RunResult) -> dict[str, Any]:
    """Verify generated = completed + pending, for raw alerts and incidents.

    Returns a dict with booleans and counts. If either identity fails,
    the run is invalid.
    """
    n_raw = len(result.alerts)
    n_comp_raw = sum(1 for a in result.alerts if a.status == "completed")
    n_pend_raw = sum(1 for a in result.alerts if a.status != "completed")
    n_inc = len(result.incidents)
    n_comp_inc = sum(1 for i in result.incidents if i.status == "completed")
    n_pend_inc = sum(1 for i in result.incidents if i.status != "completed")
    # Every raw alert must belong to exactly one incident.
    alert_ids_in_incidents = set()
    for inc in result.incidents:
        alert_ids_in_incidents.update(inc.alert_ids)
    all_alert_ids = {a.alert_id for a in result.alerts}
    ok_raw = (n_raw == n_comp_raw + n_pend_raw)
    ok_inc = (n_inc == n_comp_inc + n_pend_inc)
    ok_membership = (alert_ids_in_incidents == all_alert_ids)
    return {
        "ok": bool(ok_raw and ok_inc and ok_membership),
        "ok_raw": bool(ok_raw),
        "ok_incidents": bool(ok_inc),
        "ok_membership": bool(ok_membership),
        "n_raw": n_raw,
        "n_completed_raw": n_comp_raw,
        "n_pending_raw": n_pend_raw,
        "n_incidents": n_inc,
        "n_completed_incidents": n_comp_inc,
        "n_pending_incidents": n_pend_inc,
    }


def little_law_check(result: RunResult) -> dict[str, Any]:
    """Compare measured mean queue length with lambda * mean waiting.

    Little's Law must use the *effective* arrival rate over the same
    observation period as Lq, i.e. N_raw / T_end per minute, not the
    nominal lambda_0, because T_end includes the drain tail and the
    realised count differs from the expected count in one replication.
    This check is exact when correlation is off; with correlation on
    it is approximate, because the queue holds incidents, not raw alerts.
    """
    metrics = result.metrics or {}
    if result.end_time <= 0:
        lam_per_min = 0.0
    else:
        lam_per_min = len(result.alerts) / result.end_time
    mean_wq = metrics.get("mean_queue_waiting", 0.0)
    measured_lq = metrics.get("mean_queue_length", 0.0)
    predicted_lq = lam_per_min * mean_wq
    if measured_lq == 0 and predicted_lq == 0:
        rel = 0.0
    elif predicted_lq == 0:
        rel = float("inf") if measured_lq != 0 else 0.0
    else:
        rel = abs(measured_lq - predicted_lq) / predicted_lq
    return {
        "measured_Lq": float(measured_lq),
        "predicted_Lq": float(predicted_lq),
        "relative_difference": float(rel),
        "mean_Wq_min": float(mean_wq),
    }


def erlang_c(c: int, a: float) -> float:
    """Erlang-C waiting probability C(c, a), for a < c.

    Args:
        c: Number of servers.
        a: Offered load in Erlangs, lambda / mu.
    """
    if c < 1:
        raise ValueError("c must be >= 1")
    if a < 0:
        raise ValueError("a must be >= 0")
    if a >= c:
        raise ValueError("Erlang-C requires a < c (stable system)")
    # Sum_{k=0}^{c-1} a^k / k!
    total = sum((a ** k) / math.factorial(k) for k in range(c))
    term = (a ** c) / math.factorial(c) * (c / (c - a))
    return term / (total + term)


def mmc_expected(lambda_per_hour: float, mu_per_hour: float, c: int) -> dict[str, float]:
    """Closed-form M/M/c expectations.

    Returns E[Wq] in minutes, E[Lq], E[W] in minutes, E[L], and C(c,a).
    Raises ValueError if unstable (a >= c).
    """
    if lambda_per_hour <= 0 or mu_per_hour <= 0:
        raise ValueError("lambda and mu must be > 0")
    a = lambda_per_hour / mu_per_hour
    if a >= c:
        raise ValueError(f"Unstable M/M/c: a={a:.3f} >= c={c}")
    prob_wait = erlang_c(c, a)
    # E[Wq] in hours = C / (c*mu - lambda); convert to minutes.
    e_wq_hours = prob_wait / (c * mu_per_hour - lambda_per_hour)
    e_wq_min = e_wq_hours * 60.0
    e_lq = lambda_per_hour * e_wq_hours
    e_w_min = e_wq_min + (60.0 / mu_per_hour)
    e_l = lambda_per_hour * (e_w_min / 60.0)
    return {
        "a_erlangs": float(a),
        "rho": float(a / c),
        "prob_wait": float(prob_wait),
        "E_Wq_min": float(e_wq_min),
        "E_Lq": float(e_lq),
        "E_W_min": float(e_w_min),
        "E_L": float(e_l),
    }
