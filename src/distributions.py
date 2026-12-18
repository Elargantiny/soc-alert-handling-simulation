"""Probability distributions for the SOC simulation.

All draws take an explicit NumPy Generator so replications are
reproducible and testable. No global random state is used.
"""
from __future__ import annotations

import math

import numpy as np

from .config import SimulationConfig
from .models import AlertSource, Severity, Verdict


def exponential_gap_minutes(rng: np.random.Generator, rate_per_hour: float) -> float:
    """Draw one exponential inter-arrival gap, in minutes.

    Args:
        rng: Seeded generator.
        rate_per_hour: Mean arrivals per hour. Must be > 0.

    Returns:
        Gap in minutes. Mean is 60 / rate_per_hour.
    """
    if rate_per_hour <= 0:
        raise ValueError("rate_per_hour must be > 0")
    return float(rng.exponential(60.0 / rate_per_hour))


def draw_from_probs(rng: np.random.Generator, keys: list, probs: list[float]):
    """Draw one key with the given probabilities (they must sum to 1)."""
    if not math.isclose(sum(probs), 1.0, abs_tol=1e-6):
        raise ValueError(f"probabilities must sum to 1, got {sum(probs)}")
    idx = int(rng.choice(len(keys), p=np.asarray(probs, dtype=float)))
    return keys[idx]


def draw_source(rng: np.random.Generator, config: SimulationConfig) -> AlertSource:
    keys = list(config.source_probs.keys())
    probs = [config.source_probs[k] for k in keys]
    return draw_from_probs(rng, keys, probs)


def draw_severity(rng: np.random.Generator, config: SimulationConfig, time_min: float) -> Severity:
    probs_map = config.severity_probs_at(time_min)
    keys = list(probs_map.keys())
    probs = [probs_map[k] for k in keys]
    return draw_from_probs(rng, keys, probs)


def draw_verdict(rng: np.random.Generator, config: SimulationConfig, severity: Severity) -> Verdict:
    """Draw TP/FP. FP probability depends on severity (Phase 1 §4.4)."""
    fp_prob = config.fp_probs[severity]
    return Verdict.FP if float(rng.random()) < fp_prob else Verdict.TP


def lognormal_service_minutes(rng: np.random.Generator, mean_min: float, sigma: float) -> float:
    """Draw a lognormal service time with the given mean, in minutes.

    Parameterisation: m = ln(mean) - sigma^2 / 2, so E[S] = mean.
    """
    if mean_min <= 0:
        raise ValueError("mean_min must be > 0")
    if sigma <= 0:
        raise ValueError("sigma must be > 0")
    m = math.log(mean_min) - (sigma ** 2) / 2.0
    return float(rng.lognormal(mean=m, sigma=sigma))


def exponential_service_minutes(rng: np.random.Generator, mean_min: float) -> float:
    """Draw an exponential service time with the given mean, in minutes."""
    if mean_min <= 0:
        raise ValueError("mean_min must be > 0")
    return float(rng.exponential(mean_min))


def service_time_minutes(
    rng: np.random.Generator,
    config: SimulationConfig,
    severity: Severity,
    verdict: Verdict,
) -> float:
    """Draw one service time for an incident with this severity/verdict."""
    mean = config.service_mean_tp[severity] if verdict is Verdict.TP else config.service_mean_fp[severity]
    if config.service_distribution.value == "exponential":
        return exponential_service_minutes(rng, mean)
    return lognormal_service_minutes(rng, mean, config.service_sigma)
