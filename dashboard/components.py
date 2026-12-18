"""Reusable dashboard components.

Pure data helpers (config tables, SLA tables, waiting-by-severity
frames) are testable without Streamlit. The `render_*` helpers are
thin Streamlit wrappers.
"""
from __future__ import annotations

import pandas as pd

from src.config import SimulationConfig
from src.models import Severity


def config_table_rows(config: SimulationConfig) -> list[dict[str, str]]:
    """One row per main configuration value, with units."""
    return [
        {"Parameter": "Arrival rate", "Value": f"{config.arrival_rate:.1f}", "Unit": "alerts/hour"},
        {"Parameter": "Arrival horizon", "Value": f"{config.duration_hours:.1f}", "Unit": "hours"},
        {"Parameter": "Analysts", "Value": f"{config.analysts}", "Unit": "analysts"},
        {"Parameter": "Queue policy", "Value": config.policy.value, "Unit": "—"},
        {"Parameter": "Service distribution", "Value": config.service_distribution, "Unit": "—"},
        {"Parameter": "Service sigma", "Value": f"{config.service_sigma:.2f}", "Unit": "—"},
        {"Parameter": "Mean service time", "Value": f"{config.mean_service_time():.2f}", "Unit": "minutes/alert"},
        {"Parameter": "Mean service rate", "Value": f"{config.mean_service_rate():.2f}", "Unit": "alerts/hour/analyst"},
        {"Parameter": "Theoretical utilisation (rho)", "Value": f"{config.theoretical_utilization():.3f}", "Unit": "—"},
        {"Parameter": "Overall FP rate", "Value": f"{config.overall_fp_rate():.3f}", "Unit": "fraction"},
        {"Parameter": "Surge enabled", "Value": str(config.surge_enabled), "Unit": "—"},
        {"Parameter": "Surge multiplier", "Value": f"{config.surge_multiplier:.1f}", "Unit": "×"},
        {"Parameter": "Surge start", "Value": f"{config.surge_start_min:.0f}", "Unit": "minutes"},
        {"Parameter": "Surge duration", "Value": f"{config.surge_duration_min:.0f}", "Unit": "minutes"},
        {"Parameter": "Correlation enabled", "Value": str(config.correlation_enabled), "Unit": "—"},
        {"Parameter": "Correlation window", "Value": f"{config.correlation_window_min:.0f}", "Unit": "minutes"},
        {"Parameter": "Extra service per child", "Value": f"{config.correlation_extra_min_per_child:.0f}", "Unit": "minutes"},
        {"Parameter": "Escalation threshold", "Value": f"{config.escalation_wait_min:.0f}", "Unit": "minutes queue waiting"},
        {"Parameter": "Drain timeout", "Value": f"{config.drain_timeout_min:.0f}", "Unit": "minutes"},
        {"Parameter": "Analyst cost", "Value": f"${config.analyst_hourly_cost:.0f}", "Unit": "$/hour"},
        {"Parameter": "SLA penalty", "Value": f"${config.penalty_per_sla_violation:.0f}", "Unit": "$/violation"},
        {"Parameter": "Base seed", "Value": f"{config.seed}", "Unit": "—"},
        {"Parameter": "Replications (final)", "Value": f"{config.replications}", "Unit": "—"},
    ]


def severity_table(config: SimulationConfig) -> pd.DataFrame:
    """Severity, source, FP, service, and SLA in one table."""
    rows = []
    for sev in Severity:
        rows.append(
            {
                "Severity": sev.value,
                "Probability": config.severity_probs[sev],
                "FP probability": config.fp_probs[sev],
                "Mean service TP (min)": config.service_mean_tp[sev],
                "Mean service FP (min)": config.service_mean_fp[sev],
                "SLA threshold (min)": config.sla_thresholds_min[sev],
            }
        )
    return pd.DataFrame(rows)


def sla_table(config: SimulationConfig) -> pd.DataFrame:
    """SLA thresholds by severity, with units."""
    return pd.DataFrame(
        [
            {"Severity": sev.value, "SLA queue-waiting threshold (minutes)": config.sla_thresholds_min[sev]}
            for sev in Severity
        ]
    )


def waiting_by_severity_frame(metrics: dict) -> pd.DataFrame:
    """DataFrame for the waiting-by-severity chart: severity, mean queue waiting (min)."""
    rows = []
    for sev in Severity:
        key = sev.value.lower()
        rows.append(
            {
                "severity": sev.value,
                "mean_queue_waiting": float(metrics.get(f"mean_queue_waiting_{key}", 0.0)),
                "mean_response_time": float(metrics.get(f"mean_response_time_{key}", 0.0)),
                "p95_queue_waiting": float(metrics.get(f"p95_queue_waiting_{key}", 0.0)),
                "sla_violations": int(metrics.get(f"sla_violations_{key}", 0)),
                "n_completed": int(metrics.get(f"n_completed_{key}", 0)),
            }
        )
    return pd.DataFrame(rows)


def is_unstable(config: SimulationConfig) -> bool:
    """True when theoretical utilisation rho >= 1."""
    return config.theoretical_utilization() >= 1.0


# --- Intrux-style overview helpers (pure data, no Streamlit) ----------------

def count_by_severity(alerts_df: pd.DataFrame) -> dict[str, int]:
    """Completed + pending raw alerts per severity, from the alert log."""
    if alerts_df.empty:
        return {"Critical": 0, "High": 0, "Medium": 0, "Low": 0}
    counts = alerts_df["severity"].value_counts().to_dict()
    return {sev: int(counts.get(sev, 0)) for sev in ["Critical", "High", "Medium", "Low"]}


def count_by_source(alerts_df: pd.DataFrame) -> dict[str, int]:
    """Raw alerts per source (SIEM, Firewall, IDS/IPS, EDR)."""
    if alerts_df.empty:
        return {}
    return {str(k): int(v) for k, v in alerts_df["source"].value_counts().to_dict().items()}


def count_by_verdict(alerts_df: pd.DataFrame) -> dict[str, int]:
    """Raw alerts per verdict: TP (true positive) and FP (false positive / benign)."""
    if alerts_df.empty:
        return {"TP": 0, "FP": 0}
    counts = alerts_df["verdict"].value_counts().to_dict()
    return {"TP": int(counts.get("TP", 0)), "FP": int(counts.get("FP", 0))}


def escalation_rate(metrics: dict) -> float:
    """Escalated incidents / completed incidents, 0 when there are none."""
    completed = int(metrics.get("n_completed_incidents", 0))
    if not completed:
        return 0.0
    return float(metrics.get("escalations", 0)) / completed


def binned_counts(alerts_df: pd.DataFrame, bin_minutes: int = 30) -> pd.DataFrame:
    """Alerts per time bin, for KPI sparklines.

    Columns: bin, total, critical, high, escalated, fp, tp, pending.
    """
    cols = ["bin", "total", "critical", "high", "escalated", "fp", "tp", "pending"]
    if alerts_df.empty:
        return pd.DataFrame(columns=cols)
    df = alerts_df.copy()
    df["bin"] = (df["arrival_time"] // bin_minutes) * bin_minutes
    total = df.groupby("bin").size().rename("total")
    critical = df[df["severity"] == "Critical"].groupby("bin").size().rename("critical")
    high = df[df["severity"] == "High"].groupby("bin").size().rename("high")
    escalated = df[df["escalated"]].groupby("bin").size().rename("escalated")
    fp = df[df["verdict"] == "FP"].groupby("bin").size().rename("fp")
    tp = df[df["verdict"] == "TP"].groupby("bin").size().rename("tp")
    pending = df[df["status"] != "completed"].groupby("bin").size().rename("pending")
    out = pd.DataFrame({"bin": sorted(df["bin"].unique())})
    out = (
        out.join(total, on="bin").join(critical, on="bin").join(high, on="bin")
        .join(escalated, on="bin").join(fp, on="bin").join(tp, on="bin").join(pending, on="bin")
    )
    return out.fillna(0)


def half_delta(values: list[float]) -> str:
    """Change of the second half of a series vs the first half, as text.

    Used for the Intrux-style "vs previous period" line under each KPI.
    Returns e.g. "+25.0% vs 1st half", "new in 2nd half", or "—" when
    both halves are zero. No data is invented: it compares two halves
    of the same simulation run.
    """
    if not values:
        return "—"
    half = max(1, len(values) // 2)
    first = float(sum(values[:half]))
    second = float(sum(values[half:]))
    if first == 0:
        return "new in 2nd half" if second > 0 else "—"
    change = (second - first) / first * 100.0
    sign = "+" if change >= 0 else ""
    return f"{sign}{change:.1f}% vs 1st half"


def binned_merged(alerts_df: pd.DataFrame, incidents_df: pd.DataFrame, bin_minutes: int = 30) -> list[float]:
    """Alerts merged into incidents per time bin (raw alerts − incidents).

    This is the honest equivalent of the screenshot's "Duplicate Alerts"
    card: the simulation has no duplicate-alert concept, but correlation
    merges several raw alerts into one incident, so merged = raw − incidents.
    With correlation off this is 0 in every bin.
    """
    if alerts_df.empty:
        return []
    a = alerts_df.copy()
    a["bin"] = (a["arrival_time"] // bin_minutes) * bin_minutes
    raw = a.groupby("bin").size()
    bins = sorted(a["bin"].unique())
    if incidents_df.empty:
        inc = pd.Series(dtype=float)
    else:
        i = incidents_df.copy()
        i["bin"] = (i["arrival_time"] // bin_minutes) * bin_minutes
        inc = i.groupby("bin").size()
    return [float(raw.get(b, 0) - inc.get(b, 0)) for b in bins]


def filter_by_time_range(alerts_df: pd.DataFrame, time_range: str, duration_hours: float) -> pd.DataFrame:
    """Filter an alert log to the Intrux-style Time Range selection.

    "Full run" keeps everything; "First half" / "Second half" split the
    simulation horizon in two. The split is by arrival time, in minutes.
    """
    if alerts_df.empty or time_range == "Full run":
        return alerts_df
    mid = float(duration_hours) * 60.0 / 2.0
    if time_range == "First half":
        return alerts_df[alerts_df["arrival_time"] < mid]
    return alerts_df[alerts_df["arrival_time"] >= mid]
