"""CSV export: alert logs, run summaries, and experiment tables."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from .metrics import alerts_dataframe, incidents_dataframe
from .models import RunResult


def _ensure_parent(path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def export_alerts(result: RunResult, path: str | Path) -> Path:
    """Write one row per raw alert to CSV. Returns the path."""
    p = _ensure_parent(path)
    alerts_dataframe(result).to_csv(p, index=False)
    return p


def export_incidents(result: RunResult, path: str | Path) -> Path:
    """Write one row per incident to CSV. Returns the path."""
    p = _ensure_parent(path)
    incidents_dataframe(result).to_csv(p, index=False)
    return p


def export_metrics(result: RunResult, path: str | Path) -> Path:
    """Write one row with the run's metrics to CSV. Returns the path."""
    p = _ensure_parent(path)
    pd.DataFrame([result.metrics]).to_csv(p, index=False)
    return p


def export_dataframe(df: pd.DataFrame, path: str | Path) -> Path:
    """Write any experiment DataFrame to CSV. Returns the path."""
    p = _ensure_parent(path)
    df.to_csv(p, index=False)
    return p
