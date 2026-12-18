"""Alert generation: Poisson arrivals with optional surge (thinning).

The generator is streaming: it yields one alert at a time, in arrival
order, using a single seeded RNG. This keeps the engine reproducible
and lets common random numbers work across scenarios.
"""
from __future__ import annotations

import numpy as np

from .config import SimulationConfig
from .distributions import draw_severity, draw_source, draw_verdict, exponential_gap_minutes
from .models import RawAlert
from .utils import make_rng


class AlertGenerator:
    """Generates raw alerts for one replication."""

    def __init__(self, config: SimulationConfig, rng: np.random.Generator | None = None, seed: int | None = None):
        self.config = config
        self.config.validate()
        if rng is not None:
            self.rng = rng
        elif seed is not None:
            self.rng = make_rng(seed)
        else:
            self.rng = make_rng(config.seed)

    def next_gap_minutes(self, current_time_min: float) -> float:
        """Gap to the next *accepted* arrival, in minutes.

        Without a surge this is a plain exponential gap. With a surge
        this uses thinning: candidate arrivals are drawn at the maximum
        rate lambda_max and accepted with probability
        lambda(t) / lambda_max. That correctly generates a
        non-homogeneous Poisson process with piecewise rate lambda(t).
        """
        cfg = self.config
        if not cfg.surge_enabled:
            return exponential_gap_minutes(self.rng, cfg.arrival_rate)
        lambda_max = cfg.arrival_rate * cfg.surge_multiplier
        total_gap = 0.0
        # Thinning loop. In practice it accepts quickly; the guard
        # prevents an unbounded loop in a pathological configuration.
        for _ in range(10000):
            gap = exponential_gap_minutes(self.rng, lambda_max)
            total_gap += gap
            candidate = current_time_min + total_gap
            accept_prob = cfg.rate_at(candidate) / lambda_max
            if float(self.rng.random()) < accept_prob:
                return total_gap
        raise RuntimeError("AlertGenerator thinning loop did not accept an arrival")

    def make_alert(self, alert_id: int, arrival_time: float) -> RawAlert:
        """Create one alert at `arrival_time`, drawing its attributes."""
        source = draw_source(self.rng, self.config)
        severity = draw_severity(self.rng, self.config, arrival_time)
        verdict = draw_verdict(self.rng, self.config, severity)
        return RawAlert(
            alert_id=alert_id,
            arrival_time=float(arrival_time),
            source=source,
            severity=severity,
            verdict=verdict,
        )
