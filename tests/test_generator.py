"""Tests for alert generation: counts, severity mix, FP rate, seeds."""
from __future__ import annotations

import numpy as np

from src.config import SimulationConfig
from src.distributions import draw_severity, draw_verdict, exponential_gap_minutes, lognormal_service_minutes
from src.generator import AlertGenerator
from src.models import Severity
from src.utils import make_rng


def test_exponential_gap_mean(small_config):
    rng = make_rng(1)
    gaps = [exponential_gap_minutes(rng, 9.0) for _ in range(5000)]
    # Mean gap should be 60/9 = 6.67 minutes, within sampling tolerance.
    assert abs(np.mean(gaps) - 60.0 / 9.0) < 0.5


def test_severity_probabilities_sum_to_one(small_config):
    assert abs(sum(small_config.severity_probs.values()) - 1.0) < 1e-9
    assert abs(sum(small_config.source_probs.values()) - 1.0) < 1e-9


def test_severity_mix_approximate(small_config):
    rng = make_rng(2)
    counts = {s: 0 for s in Severity}
    for _ in range(5000):
        counts[draw_severity(rng, small_config, 0.0)] += 1
    assert abs(counts[Severity.CRITICAL] / 5000 - 0.08) < 0.02
    assert abs(counts[Severity.LOW] / 5000 - 0.35) < 0.02


def test_fp_rate_higher_for_low_than_critical(small_config):
    rng = make_rng(3)
    fp_c = np.mean([draw_verdict(rng, small_config, Severity.CRITICAL).value == "FP" for _ in range(5000)])
    fp_l = np.mean([draw_verdict(rng, small_config, Severity.LOW).value == "FP" for _ in range(5000)])
    assert fp_l > fp_c
    assert abs(fp_c - 0.15) < 0.03
    assert abs(fp_l - 0.65) < 0.03


def test_lognormal_service_mean(small_config):
    rng = make_rng(4)
    samples = [lognormal_service_minutes(rng, 10.0, 0.6) for _ in range(5000)]
    assert abs(np.mean(samples) - 10.0) < 0.5
    assert all(s > 0 for s in samples)


def test_generator_reproducible(small_config):
    g1 = AlertGenerator(small_config, seed=99)
    g2 = AlertGenerator(small_config, seed=99)
    a1 = [g1.make_alert(i, float(i)) for i in range(20)]
    a2 = [g2.make_alert(i, float(i)) for i in range(20)]
    assert [(a.source, a.severity, a.verdict) for a in a1] == [(a.source, a.severity, a.verdict) for a in a2]


def test_generator_different_seed_differs(small_config):
    g1 = AlertGenerator(small_config, seed=1)
    g2 = AlertGenerator(small_config, seed=2)
    a1 = [g1.make_alert(i, float(i)) for i in range(20)]
    a2 = [g2.make_alert(i, float(i)) for i in range(20)]
    assert [(a.source, a.severity, a.verdict) for a in a1] != [(a.source, a.severity, a.verdict) for a in a2]


def test_invalid_config_rejected():
    with __import__("pytest").raises(ValueError):
        SimulationConfig.from_dict({"severity_probs": {"Critical": 0.5, "High": 0.5, "Medium": 0.5, "Low": 0.5}})
