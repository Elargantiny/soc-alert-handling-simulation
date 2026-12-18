"""Dark cybersecurity theme for the Streamlit dashboard.

This module holds only styling constants. No simulation logic lives
here, so it can be imported and tested without Streamlit running.
"""
from __future__ import annotations

SEVERITY_COLOURS = {
    "Critical": "#e5484d",
    "High": "#f76b15",
    "Medium": "#f5d90a",
    "Low": "#3e63dd",
}

DARK_CSS = """
<style>
/* Intrux-style SOC dashboard: matte dark navy, purple accent, rounded panels. */
body { background-color: #0a0f1d; color: #e6e6e6; }
.stApp { background-color: #0a0f1d; color: #e6e6e6; }
section[data-testid="stSidebar"] { background-color: #0f1530; }
section[data-testid="stSidebar"] h1, section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 { color: #ffffff; }
h1, h2, h3 { color: #e6e6e6; }
/* KPI cards, Intrux style: dark navy panel, subtle border, rounded corners. */
[data-testid="stMetric"] {
  background-color: #151d33;
  border: 1px solid #232c4a;
  border-radius: 12px;
  padding: 14px 16px;
}
[data-testid="stMetricLabel"] { color: #9aa3b8; font-size: 0.9rem; }
[data-testid="stMetricValue"] { color: #ffffff; font-size: 2rem; }
/* Tabs and panels. */
[data-testid="stTabs"] button { color: #c7cede; }
div[data-testid="stVerticalBlock"] > div { gap: 0.75rem; }
</style>
"""

LIGHT_CSS = """
<style>
/* Light mode for the Intrux-style dashboard (toggled from the sidebar). */
.stApp { background-color: #f4f6fb; color: #1a2233; }
section[data-testid="stSidebar"] { background-color: #eef1f8; }
h1, h2, h3 { color: #1a2233; }
[data-testid="stMetric"] {
  background-color: #ffffff;
  border: 1px solid #dbe1ee;
  border-radius: 12px;
  padding: 14px 16px;
}
[data-testid="stMetricLabel"] { color: #5b6478; font-size: 0.9rem; }
[data-testid="stMetricValue"] { color: #111827; font-size: 2rem; }
</style>
"""

CHART_TEMPLATE = "plotly_dark"


def severity_colour(severity: str) -> str:
    """Fixed colour for a severity, used by every chart."""
    return SEVERITY_COLOURS.get(severity, "#888888")
