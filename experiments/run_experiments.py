"""Command-line experiment runner: reproduce every result in the report.

Usage:
    python -m experiments.run_experiments --scenarios A B --replications 5
    python -m experiments.run_experiments --all --replications 30

Outputs CSVs to experiments/results/:
  - scenario_X_replications.csv : one row per replication, all metrics
  - scenario_X_summary.csv      : mean / SD / 95% t-CI / bootstrap CI per metric
  - scenario_C_staffing.csv, scenario_D_comparison.csv,
    scenario_E_arrival_rate.csv, scenario_F_fp.csv,
    scenario_H_optimization.csv : comparison tables

Baseline is FIFO (approved 2026-12-07, Audit Phase B). Replication m
uses seed base_seed + m in every scenario (paired seeds).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import SimulationConfig
from src.experiments import (
    run_fp_experiment,
    run_policy_comparison,
    run_scenario,
    run_staffing_experiment,
    scenario_config,
    summarize_results,
)
from src.export import export_dataframe
from src.optimization import evaluate_configurations


def raw_frame(results, *, scenario: str, **context) -> pd.DataFrame:
    """One row per replication, with config context and all metrics."""
    rows = []
    for m, r in enumerate(results):
        row = {"scenario": scenario, "replication": m, "seed": r.config.seed + m}
        row.update(context)
        row["policy"] = r.config.policy.value
        row["analysts"] = r.config.analysts
        row["arrival_rate"] = r.config.arrival_rate
        row["surge_enabled"] = r.config.surge_enabled
        row["correlation_enabled"] = r.config.correlation_enabled
        row.update(r.metrics)
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run SOC simulation experiments")
    parser.add_argument("--scenarios", nargs="*", default=["A"], help="Scenarios A-H, or --all")
    parser.add_argument("--all", action="store_true", help="Run all scenarios A-H")
    parser.add_argument("--replications", type=int, default=30, help="Replications per scenario")
    parser.add_argument("--config", default=str(ROOT / "config" / "base.yaml"))
    parser.add_argument("--out", default=str(ROOT / "experiments" / "results"))
    args = parser.parse_args()

    base = SimulationConfig.from_yaml(args.config)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    names = ["A", "B", "C", "D", "E", "F", "G", "H"] if args.all else [s.upper() for s in args.scenarios]
    print(f"Base: lambda={base.arrival_rate}/h, analysts={base.analysts}, policy={base.policy.value}, replications={args.replications}, base_seed={base.seed}")

    for name in names:
        print(f"\n--- Scenario {name} ---")
        if name == "C":
            df = run_staffing_experiment(base, n_replications=args.replications, base_seed=base.seed)
            export_dataframe(df, out / "scenario_C_staffing.csv")
            print(df.to_string(index=False))
        elif name == "D":
            df = run_policy_comparison(base, n_replications=args.replications, base_seed=base.seed)
            export_dataframe(df, out / "scenario_D_comparison.csv")
            # Raw rows for both policies.
            raw_rows = []
            for pol in ["FIFO", "PRIORITY"]:
                cfg = base.copy_with(policy=pol, surge_enabled=False, correlation_enabled=False)
                results = run_scenario(cfg, n_replications=args.replications, base_seed=base.seed)
                raw_rows.append(raw_frame(results, scenario="D"))
            export_dataframe(pd.concat(raw_rows, ignore_index=True), out / "scenario_D_replications.csv")
            print(df.to_string(index=False))
        elif name == "F":
            df = run_fp_experiment(base, n_replications=args.replications, base_seed=base.seed)
            export_dataframe(df, out / "scenario_F_fp.csv")
            print(df.to_string(index=False))
        elif name == "H":
            df = evaluate_configurations(base, n_replications=args.replications, base_seed=base.seed)
            export_dataframe(df, out / "scenario_H_optimization.csv")
            print(df.to_string(index=False))
        elif name == "E":
            rows, raw_rows = [], []
            for lam in [6.0, 9.0, 12.0, 15.0]:
                cfg = base.copy_with(arrival_rate=lam)
                results = run_scenario(cfg, n_replications=args.replications, base_seed=base.seed)
                summary = summarize_results(results)
                row = {"arrival_rate": lam}
                for _, r in summary.iterrows():
                    row[f"{r['metric']}_mean"] = r["mean"]
                    row[f"{r['metric']}_ci_low"] = r["ci_low"]
                    row[f"{r['metric']}_ci_high"] = r["ci_high"]
                rows.append(row)
                raw_rows.append(raw_frame(results, scenario="E"))
            df = pd.DataFrame(rows)
            export_dataframe(df, out / "scenario_E_arrival_rate.csv")
            export_dataframe(pd.concat(raw_rows, ignore_index=True), out / "scenario_E_replications.csv")
            print(df.to_string(index=False))
        else:
            cfg = scenario_config(base, name)
            results = run_scenario(cfg, n_replications=args.replications, base_seed=base.seed)
            summary = summarize_results(results)
            export_dataframe(summary, out / f"scenario_{name}_summary.csv")
            export_dataframe(raw_frame(results, scenario=name), out / f"scenario_{name}_replications.csv")
            print(summary.to_string(index=False))
    print(f"\nResults saved to {out}")


if __name__ == "__main__":
    main()
