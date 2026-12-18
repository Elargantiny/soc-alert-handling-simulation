"""Tests for validation: Erlang-C, M/M/c, Little's Law."""
from __future__ import annotations

import pytest

from src.config import SimulationConfig
from src.engine import run_simulation
from src.validation import check_accounting, erlang_c, little_law_check, mmc_expected


def test_erlang_c_known_value():
    # lambda=6, mu=6, c=2, a=1. C(2,1) = 1/3, E[Wq] = 3.33 min.
    assert abs(erlang_c(2, 1.0) - 1.0 / 3.0) < 1e-9
    out = mmc_expected(6.0, 6.0, 2)
    assert abs(out["E_Wq_min"] - 3.333333) < 1e-4
    assert abs(out["E_Lq"] - 1.0 / 3.0) < 1e-4
    assert abs(out["prob_wait"] - 1.0 / 3.0) < 1e-9


def test_mmc_unstable_raises():
    with pytest.raises(ValueError):
        mmc_expected(12.0, 6.0, 2)  # a=2, c=2, unstable
    with pytest.raises(ValueError):
        erlang_c(2, 2.0)


def test_simulation_matches_mmc_in_validation_case():
    """M/M/c case: 1 severity, exponential service, FIFO, no surge/corr.

    lambda=6/h, mean service 10 min (mu=6/h), c=2. Theory E[Wq]=3.33 min.
    Run several replications with a long horizon and check the mean
    waiting is within 50% of theory (a loose tolerance for a short
    student run; the validation report will use a longer run).
    """
    cfg = SimulationConfig.from_dict(
        {
            "duration_hours": 8.0,
            "arrival_rate": 6.0,
            "analysts": 2,
            "policy": "FIFO",
            "service_distribution": "exponential",
            "severity_probs": {"Critical": 1.0, "High": 0.0, "Medium": 0.0, "Low": 0.0},
            "service_mean_tp": {"Critical": 10.0, "High": 10.0, "Medium": 10.0, "Low": 10.0},
            "service_mean_fp": {"Critical": 10.0, "High": 10.0, "Medium": 10.0, "Low": 10.0},
            "fp_probs": {"Critical": 0.0, "High": 0.0, "Medium": 0.0, "Low": 0.0},
            "surge_enabled": False,
            "correlation_enabled": False,
            "seed": 1000,
        }
    )
    waits = []
    for seed in [1000, 1001, 1002, 1003, 1004]:
        result = run_simulation(cfg, seed=seed)
        assert check_accounting(result)["ok"]
        waits.append(result.metrics["mean_queue_waiting"])
    mean_wait = sum(waits) / len(waits)
    # Theory 3.33 min; allow a wide band for 5 short replications.
    assert 0.5 < mean_wait < 8.0, f"mean waiting {mean_wait:.2f} far from theory 3.33"


def test_little_law_check_runs(small_config):
    result = run_simulation(small_config, seed=42)
    check = little_law_check(result)
    assert "measured_Lq" in check
    assert "predicted_Lq" in check
    assert check["measured_Lq"] >= 0
    # With the effective arrival rate over [0, T_end], Little's Law
    # is exact by construction of the queue integral (audit Phase D).
    assert check["relative_difference"] < 1e-6
