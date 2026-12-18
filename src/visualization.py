"""Plotly chart builders. No simulation logic here, only charting
from metrics and DataFrames. Severity colours are fixed across the
whole project: Critical red, High orange, Medium yellow, Low blue.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

SEVERITY_COLOURS = {
    "Critical": "#e5484d",
    "High": "#f76b15",
    "Medium": "#f5d90a",
    "Low": "#3e63dd",
}


def severity_distribution_chart(alerts_df: pd.DataFrame) -> go.Figure:
    """Bar chart of alert counts by severity."""
    if alerts_df.empty:
        return go.Figure().update_layout(title="Severity distribution (no alerts)")
    counts = alerts_df["severity"].value_counts().reindex(
        ["Critical", "High", "Medium", "Low"]
    ).fillna(0)
    fig = px.bar(
        x=counts.index,
        y=counts.values,
        color=counts.index,
        color_discrete_map=SEVERITY_COLOURS,
        labels={"x": "Severity", "y": "Alerts"},
        title="Alert count by severity",
    )
    fig.update_layout(showlegend=False)
    return fig


def queue_length_chart(queue_series: list[tuple[float, int]]) -> go.Figure:
    """Step chart of queue length over simulated time (minutes)."""
    if not queue_series:
        return go.Figure().update_layout(title="Queue length over time (no data)")
    df = pd.DataFrame(queue_series, columns=["time_min", "queue_length"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["time_min"], y=df["queue_length"], mode="lines", line_shape="hv", name="Queue length"))
    fig.update_layout(title="Queue length over time", xaxis_title="Time (minutes)", yaxis_title="Incidents waiting")
    return fig


def waiting_by_severity_chart(summary_df: pd.DataFrame) -> go.Figure:
    """Bar chart of mean queue waiting by severity from a metrics dict."""
    # summary_df is expected to have columns severity, mean_queue_waiting.
    if summary_df.empty:
        return go.Figure().update_layout(title="Waiting time by severity (no data)")
    fig = px.bar(
        summary_df,
        x="severity",
        y="mean_queue_waiting",
        color="severity",
        color_discrete_map=SEVERITY_COLOURS,
        labels={"mean_queue_waiting": "Mean queue waiting (minutes)", "severity": "Severity"},
        title="Mean queue waiting time by severity",
    )
    fig.update_layout(showlegend=False)
    return fig


def arrivals_over_time_chart(alerts_df: pd.DataFrame, bin_minutes: int = 30) -> go.Figure:
    """Histogram of arrivals per time bin."""
    if alerts_df.empty:
        return go.Figure().update_layout(title="Alert arrivals over time (no data)")
    df = alerts_df.copy()
    df["bin"] = (df["arrival_time"] // bin_minutes) * bin_minutes
    counts = df.groupby("bin").size().reset_index(name="alerts")
    fig = px.bar(counts, x="bin", y="alerts", labels={"bin": "Time (minutes)", "alerts": "Alerts"}, title="Alert arrivals over time")
    return fig


def scenario_comparison_chart(df: pd.DataFrame, metric: str = "mean_queue_waiting_mean", x: str = "analysts") -> go.Figure:
    """Line/bar comparison of one metric across configurations."""
    if df.empty or metric not in df.columns:
        return go.Figure().update_layout(title="Scenario comparison (no data)")
    fig = px.bar(df, x=x, y=metric, color="policy" if "policy" in df.columns else None, title=f"Scenario comparison: {metric}", barmode="group")
    return fig


# --- Intrux-style overview charts (all data comes from the simulation run) ---

def sparkline_chart(values: list[float], colour: str = "#7dd3fc") -> go.Figure:
    """Tiny line chart for a KPI card, in the Intrux style. No axes or legend."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=list(range(len(values))), y=list(values), mode="lines",
        line=dict(color=colour, width=2), fill="tozeroy",
        fillcolor=colour.replace(")", ",0.15)").replace("#", "") if False else None,
        showlegend=False,
    ))
    fig.update_layout(
        template="plotly_dark", height=55, margin=dict(l=0, r=0, t=2, b=2),
        xaxis=dict(visible=False), yaxis=dict(visible=False),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def alerts_by_severity_over_time_chart(alerts_df: pd.DataFrame, bin_minutes: int = 60) -> go.Figure:
    """Stacked bar: alerts per time bin, split by severity (Intrux 'Alerts by Severity')."""
    if alerts_df.empty:
        return go.Figure().update_layout(title="Alerts by Severity (no alerts)")
    df = alerts_df.copy()
    df["bin"] = (df["arrival_time"] // bin_minutes) * bin_minutes
    grouped = df.groupby(["bin", "severity"]).size().reset_index(name="alerts")
    fig = px.bar(
        grouped, x="bin", y="alerts", color="severity",
        color_discrete_map=SEVERITY_COLOURS,
        category_orders={"severity": ["Critical", "High", "Medium", "Low"]},
        labels={"bin": "Time (minutes)", "alerts": "Alerts", "severity": "Severity"},
        title="Alerts by Severity",
    )
    fig.update_layout(template="plotly_dark", barmode="stack", legend_title_text="Severity")
    return fig


def escalations_vs_total_chart(alerts_df: pd.DataFrame, bin_minutes: int = 60) -> go.Figure:
    """Line chart: total alerts vs escalated alerts per time bin."""
    if alerts_df.empty:
        return go.Figure().update_layout(title="Escalations vs Total Alerts (no alerts)")
    df = alerts_df.copy()
    df["bin"] = (df["arrival_time"] // bin_minutes) * bin_minutes
    total = df.groupby("bin").size().rename("total")
    escalated = df[df["escalated"]].groupby("bin").size().rename("escalated")
    bins = pd.DataFrame({"bin": sorted(df["bin"].unique())})
    bins = bins.join(total, on="bin").join(escalated, on="bin").fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=bins["bin"], y=bins["total"], mode="lines+markers", name="Total Alerts", line=dict(color="#5b8def", width=2)))
    fig.add_trace(go.Scatter(x=bins["bin"], y=bins["escalated"], mode="lines+markers", name="Escalations", line=dict(color="#e5484d", width=2)))
    fig.update_layout(
        template="plotly_dark", title="Escalations vs Total Alerts",
        xaxis_title="Time (minutes)", yaxis_title="Alerts", legend_title_text="",
    )
    return fig


def top_sources_chart(alerts_df: pd.DataFrame) -> go.Figure:
    """Horizontal bar: alert count by source, largest first (Intrux 'Top Sources')."""
    if alerts_df.empty:
        return go.Figure().update_layout(title="Top Sources (no alerts)")
    counts = alerts_df["source"].value_counts().reset_index()
    counts.columns = ["source", "alerts"]
    counts = counts.sort_values("alerts", ascending=True)
    fig = px.bar(
        counts, x="alerts", y="source", orientation="h",
        labels={"alerts": "Alerts", "source": "Source"},
        title="Top Sources",
    )
    fig.update_traces(marker_color="#5b8def")
    fig.update_layout(template="plotly_dark", showlegend=False)
    return fig
