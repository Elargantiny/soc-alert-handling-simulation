"""Tests for dashboard data preparation (Phase F).

These test the pure helpers in dashboard/components.py and the chart
builders in src/visualization.py, without launching Streamlit.
The live dashboard launch is verified separately (HTTP 200, no
traceback) and recorded in docs/03-audit-report.md and the final report.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from dashboard.components import (
    config_table_rows,
    is_unstable,
    severity_table,
    sla_table,
    waiting_by_severity_frame,
)
from dashboard.theme import SEVERITY_COLOURS, severity_colour
from src.config import SimulationConfig
from src.engine import run_simulation
from src.metrics import alerts_dataframe
from src.visualization import (
    arrivals_over_time_chart,
    queue_length_chart,
    severity_distribution_chart,
    waiting_by_severity_chart,
)


def test_config_table_has_units_and_fifo_baseline():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    rows = config_table_rows(cfg)
    assert any(r["Parameter"] == "Queue policy" and r["Value"] == "FIFO" for r in rows)
    assert any(r["Parameter"] == "Arrival rate" and r["Unit"] == "alerts/hour" for r in rows)
    assert any(r["Parameter"] == "Theoretical utilisation (rho)" for r in rows)


def test_severity_and_sla_tables():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    sev = severity_table(cfg)
    assert list(sev["Severity"]) == ["Critical", "High", "Medium", "Low"]
    assert sev.loc[0, "Mean service FP (min)"] == 0.5 * sev.loc[0, "Mean service TP (min)"]
    sla = sla_table(cfg)
    assert list(sla["SLA queue-waiting threshold (minutes)"]) == [15.0, 60.0, 240.0, 480.0]


def test_waiting_by_severity_frame():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    frame = waiting_by_severity_frame(result.metrics)
    assert list(frame["severity"]) == ["Critical", "High", "Medium", "Low"]
    assert "mean_queue_waiting" in frame.columns
    assert (frame["mean_queue_waiting"] >= 0).all()


def test_unstable_flag():
    cfg = SimulationConfig.from_yaml("config/base.yaml")
    assert is_unstable(cfg) is False
    assert is_unstable(cfg.copy_with(analysts=1)) is True


def test_theme_severity_colours():
    assert severity_colour("Critical") == "#e5484d"
    assert severity_colour("Low") == "#3e63dd"
    assert set(SEVERITY_COLOURS) == {"Critical", "High", "Medium", "Low"}


def test_charts_have_titles_and_units():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    df = alerts_dataframe(result)
    fig1 = severity_distribution_chart(df)
    assert "severity" in fig1.layout.title.text.lower()
    fig2 = queue_length_chart(result.queue_series)
    assert fig2.layout.xaxis.title.text == "Time (minutes)"
    assert fig2.layout.yaxis.title.text == "Incidents waiting"
    fig3 = arrivals_over_time_chart(df)
    assert fig3.layout.xaxis.title.text == "Time (minutes)"
    fig4 = waiting_by_severity_chart(waiting_by_severity_frame(result.metrics))
    assert "waiting" in fig4.layout.title.text.lower()
