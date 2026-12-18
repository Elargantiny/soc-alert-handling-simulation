"""Shared utilities: seeding, time conversion, logging."""
from __future__ import annotations

import logging

import numpy as np


def make_rng(seed: int) -> np.random.Generator:
    """Create a reproducible NumPy random generator.

    Args:
        seed: Integer seed. The same seed always gives the same stream.

    Returns:
        A NumPy Generator.
    """
    if not isinstance(seed, (int, np.integer)):
        raise TypeError(f"seed must be an int, got {type(seed).__name__}")
    return np.random.default_rng(int(seed))


def hours_to_minutes(hours: float) -> float:
    """Convert hours to minutes."""
    return float(hours) * 60.0


def minutes_to_hours(minutes: float) -> float:
    """Convert minutes to hours."""
    return float(minutes) / 60.0


def setup_logging(level: int = logging.INFO) -> None:
    """Configure basic logging for command-line runs."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
