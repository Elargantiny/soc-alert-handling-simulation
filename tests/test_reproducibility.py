"""Tests for reproducibility: same seed, same result."""
from __future__ import annotations

from src.engine import run_simulation


def test_same_seed_same_result(small_config):
    r1 = run_simulation(small_config, seed=42)
    r2 = run_simulation(small_config, seed=42)
    assert r1.metrics == r2.metrics
    assert [a.arrival_time for a in r1.alerts] == [a.arrival_time for a in r2.alerts]
    assert [(a.severity, a.verdict) for a in r1.alerts] == [(a.severity, a.verdict) for a in r2.alerts]


def test_different_seed_different_result(small_config):
    r1 = run_simulation(small_config, seed=42)
    r2 = run_simulation(small_config, seed=43)
    assert r1.metrics != r2.metrics
