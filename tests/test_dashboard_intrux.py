"""Tests for the Intrux-style dashboard overview.

Checks the new chart builders and KPI helpers use real simulation data
and have titles / axis labels. No Streamlit launch is needed.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dashboard.components import (
    binned_counts,
    binned_merged,
    count_by_severity,
    count_by_source,
    count_by_verdict,
    escalation_rate,
    filter_by_time_range,
    half_delta,
)
from src.config import SimulationConfig
from src.engine import run_simulation
from src.metrics import alerts_dataframe
from src.visualization import (
    alerts_by_severity_over_time_chart,
    escalations_vs_total_chart,
    sparkline_chart,
    top_sources_chart,
)


def _run():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    return result, alerts_dataframe(result)


def test_overview_counts_add_up():
    result, df = _run()
    sev = count_by_severity(df)
    assert sum(sev.values()) == len(df) == result.metrics["n_raw"]
    verdicts = count_by_verdict(df)
    assert verdicts["TP"] + verdicts["FP"] == len(df)
    sources = count_by_source(df)
    assert sum(sources.values()) == len(df)
    assert set(sources) <= {"SIEM", "Firewall", "IDS/IPS", "EDR"}


def test_escalation_rate_matches_metrics():
    result, _df = _run()
    rate = escalation_rate(result.metrics)
    assert 0.0 <= rate <= 1.0
    assert rate == result.metrics["escalations"] / result.metrics["n_completed_incidents"]


def test_binned_counts_cover_all_alerts():
    _result, df = _run()
    bins = binned_counts(df, bin_minutes=30)
    assert int(bins["total"].sum()) == len(df)
    assert int(bins["critical"].sum()) == count_by_severity(df)["Critical"]
    assert int(bins["fp"].sum()) == count_by_verdict(df)["FP"]
    assert int(bins["tp"].sum()) == count_by_verdict(df)["TP"]
    assert int(bins["fp"].sum()) + int(bins["tp"].sum()) == len(df)


def test_half_delta_compares_halves():
    assert half_delta([]) == "—"
    assert half_delta([0, 0]) == "—"
    assert half_delta([10, 20]) == "+100.0% vs 1st half"
    assert half_delta([20, 10]) == "-50.0% vs 1st half"
    assert half_delta([0, 5]) == "new in 2nd half"


def test_merged_is_zero_without_correlation():
    result, df = _run()
    from src.metrics import incidents_dataframe

    merged = binned_merged(df, incidents_dataframe(result), bin_minutes=30)
    assert sum(merged) == len(df) - len(incidents_dataframe(result)) == 0


def test_time_range_filter_splits_run():
    _result, df = _run()
    first = filter_by_time_range(df, "First half", 2.0)
    second = filter_by_time_range(df, "Second half", 2.0)
    assert len(first) + len(second) == len(df)
    assert len(filter_by_time_range(df, "Full run", 2.0)) == len(df)
    assert first["arrival_time"].max() < 60 <= second["arrival_time"].min()


def test_intrux_charts_have_titles_and_labels():
    _result, df = _run()
    fig1 = alerts_by_severity_over_time_chart(df)
    assert "severity" in fig1.layout.title.text.lower()
    assert fig1.layout.xaxis.title.text == "Time (minutes)"
    fig2 = escalations_vs_total_chart(df)
    assert "escalations" in fig2.layout.title.text.lower()
    assert fig2.layout.yaxis.title.text == "Alerts"
    fig3 = top_sources_chart(df)
    assert "source" in fig3.layout.title.text.lower()
    assert fig3.layout.xaxis.title.text == "Alerts"
    fig4 = sparkline_chart([1, 3, 2, 5])
    assert fig4.layout.height == 55
