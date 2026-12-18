"""Experiments: replications, scenario definitions, and statistics.

Scenarios A–H follow Phase 1 §13. Each scenario changes one factor
from the baseline, or a stated combination, and keeps the rest
controlled. Comparisons use common random numbers where practical:
replication m uses seed base_seed + m in every scenario.
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from .config import SimulationConfig
from .engine import run_simulation
from .models import RunResult, Severity


# Metrics summarised with mean / SD / 95% CI in experiment tables.
# `utilization` is over [0, T_end] (Phase 1 §10); `utilization_horizon`
# is over [0, H] for comparison with rho. Both are reported.
SUMMARY_METRICS = [
    "mean_queue_waiting",
    "mean_queue_waiting_critical",
    "p95_queue_waiting_critical",
    "mean_response_time",
    "mean_total_waiting",
    "mean_service_time",
    "mean_queue_length",
    "max_queue_length",
    "utilization",
    "utilization_horizon",
    "throughput_raw",
    "sla_violations",
    "sla_violation_rate",
    "escalations",
    "n_pending_raw",
    "correlation_ratio",
    "fp_busy_share",
]


def run_replication(config: SimulationConfig, seed: int) -> RunResult:
    """Run one replication with the given seed."""
    return run_simulation(config, seed=seed)


def run_scenario(
    config: SimulationConfig,
    n_replications: int | None = None,
    base_seed: int | None = None,
) -> list[RunResult]:
    """Run a scenario for N replications.

    Replication m uses seed (base_seed + m). Using the same base_seed
    across scenarios gives common random numbers for fair comparison.
    """
    n = config.replications if n_replications is None else int(n_replications)
    base = config.seed if base_seed is None else int(base_seed)
    if n < 1:
        raise ValueError("n_replications must be >= 1")
    return [run_simulation(config, seed=base + m) for m in range(n)]


def bootstrap_ci(values: np.ndarray, n_boot: int = 2000, seed: int = 12345) -> tuple[float, float]:
    """Supplementary bootstrap percentile CI for the mean (95%).

    The t-interval is the primary CI. The bootstrap interval is a
    supplement for non-negative, skewed metrics, where the symmetric
    t-interval can give a negative lower bound. It resamples the
    observed replication values with replacement.
    """
    vals = np.asarray(values, dtype=float)
    vals = vals[~np.isnan(vals)]
    if len(vals) < 2:
        m = float(np.mean(vals)) if len(vals) else 0.0
        return m, m
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def summarize_results(results: list[RunResult], metrics: list[str] | None = None) -> pd.DataFrame:
    """Aggregate replications: mean, SD, and 95% CI per metric.

    Uses the t-distribution (not z), because the number of
    replications is modest and the SD is estimated. A bootstrap
    percentile CI is added as a supplementary column.
    """
    keys = metrics or SUMMARY_METRICS
    rows: list[dict[str, Any]] = []
    if not results:
        return pd.DataFrame(columns=["metric", "mean", "std", "n", "ci_low", "ci_high", "bootstrap_ci_low", "bootstrap_ci_high"])
    for key in keys:
        values = np.array([r.metrics.get(key, np.nan) for r in results], dtype=float)
        values = values[~np.isnan(values)]
        if len(values) == 0:
            continue
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        n = len(values)
        if n > 1:
            half = float(stats.t.ppf(0.975, n - 1) * std / np.sqrt(n))
        else:
            half = 0.0
        b_low, b_high = bootstrap_ci(values)
        rows.append(
            {"metric": key, "mean": mean, "std": std, "n": n, "ci_low": mean - half, "ci_high": mean + half,
             "bootstrap_ci_low": b_low, "bootstrap_ci_high": b_high}
        )
    return pd.DataFrame(rows)


def scenario_config(base: SimulationConfig, name: str) -> SimulationConfig:
    """Return a copy of `base` with the overrides for scenario `name`.

    Scenarios (approved baseline, Audit Phase B):
      A baseline (2 analysts, FIFO, no surge, no correlation)
      B surge on
      C staffing is handled by the caller (vary `analysts`)
      D FIFO vs Priority — use run_policy_comparison, not this function alone
      E arrival rate is handled by the caller (vary `arrival_rate`)
      F FP rates scaled (see fp_scale argument in run_fp_experiment)
      G correlation on
      H optimisation is handled by optimization.py
    """
    name = name.strip().upper()
    if name == "A":
        return base.copy_with(analysts=2, policy="FIFO", surge_enabled=False, correlation_enabled=False)
    if name == "B":
        return base.copy_with(
            surge_enabled=True,
            surge_multiplier=2.5,
            surge_start_min=120.0,
            surge_duration_min=60.0,
            surge_severity_probs={
                "Critical": 0.20, "High": 0.30, "Medium": 0.30, "Low": 0.20,
            },
        )
    if name == "D":
        return base.copy_with(policy="FIFO")
    if name == "G":
        return base.copy_with(correlation_enabled=True, correlation_window_min=10.0)
    if name in ("C", "E", "F", "H"):
        # These scenarios vary a parameter in a loop; the caller sets it.
        return base.copy_with()
    raise ValueError(f"Unknown scenario: {name!r}. Expected A–H.")


def run_policy_comparison(
    base: SimulationConfig,
    n_replications: int = 30,
    base_seed: int | None = None,
) -> pd.DataFrame:
    """Run Scenario D: FIFO vs severity-priority, paired seeds.

    Both policies use identical parameters and the same replication
    seeds (base_seed + m), so the comparison is paired / common random
    numbers as far as the generator order allows. Returns one row per
    policy with mean / t-CI for the summary metrics.
    """
    rows: list[dict[str, Any]] = []
    for pol in ["FIFO", "PRIORITY"]:
        cfg = base.copy_with(policy=pol, surge_enabled=False, correlation_enabled=False)
        results = run_scenario(cfg, n_replications=n_replications, base_seed=base_seed)
        summary = summarize_results(results)
        row: dict[str, Any] = {"policy": pol, "analysts": cfg.analysts}
        for _, r in summary.iterrows():
            row[f"{r['metric']}_mean"] = r["mean"]
            row[f"{r['metric']}_ci_low"] = r["ci_low"]
            row[f"{r['metric']}_ci_high"] = r["ci_high"]
        rows.append(row)
    return pd.DataFrame(rows)


def run_staffing_experiment(
    base: SimulationConfig,
    analysts_list: list[int] | None = None,
    n_replications: int = 5,
    base_seed: int | None = None,
) -> pd.DataFrame:
    """Run Scenario C: staffing 1–5, same seeds, summarised per level."""
    levels = analysts_list or [1, 2, 3, 4, 5]
    rows: list[dict[str, Any]] = []
    for c in levels:
        cfg = base.copy_with(analysts=c)
        results = run_scenario(cfg, n_replications=n_replications, base_seed=base_seed)
        summary = summarize_results(results)
        row: dict[str, Any] = {"analysts": c, "policy": cfg.policy.value}
        for _, r in summary.iterrows():
            row[f"{r['metric']}_mean"] = r["mean"]
            row[f"{r['metric']}_ci_low"] = r["ci_low"]
            row[f"{r['metric']}_ci_high"] = r["ci_high"]
        rows.append(row)
    return pd.DataFrame(rows)


def run_fp_experiment(
    base: SimulationConfig,
    scales: list[float] | None = None,
    n_replications: int = 5,
    base_seed: int | None = None,
) -> pd.DataFrame:
    """Run Scenario F: FP rates scaled by a factor, capped at 0.95."""
    factors = scales or [0.5, 1.0, 1.5]
    rows: list[dict[str, Any]] = []
    for factor in factors:
        fp = {sev: min(0.95, float(base.fp_probs[sev]) * factor) for sev in Severity}
        fp_dict = {sev.value: v for sev, v in fp.items()}
        cfg = base.copy_with(fp_probs=fp_dict)
        results = run_scenario(cfg, n_replications=n_replications, base_seed=base_seed)
        summary = summarize_results(results)
        row: dict[str, Any] = {"fp_scale": factor, "overall_fp_rate": cfg.overall_fp_rate()}
        for _, r in summary.iterrows():
            row[f"{r['metric']}_mean"] = r["mean"]
        rows.append(row)
    return pd.DataFrame(rows)
