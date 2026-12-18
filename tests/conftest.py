"""Shared fixtures for the SOC test suite. All tests use small, fast
configs with fixed seeds so the suite runs in seconds.
"""
from __future__ import annotations

import pytest

from src.config import SimulationConfig


@pytest.fixture
def small_config() -> SimulationConfig:
    """2-hour, 2-analyst baseline, priority, no surge, no correlation."""
    return SimulationConfig.from_dict(
        {
            "duration_hours": 2.0,
            "arrival_rate": 9.0,
            "analysts": 2,
            "policy": "PRIORITY",
            "surge_enabled": False,
            "correlation_enabled": False,
            "seed": 42,
            "replications": 3,
        }
    )


@pytest.fixture
def tiny_config() -> SimulationConfig:
    """30-minute config for the fastest unit tests."""
    return SimulationConfig.from_dict(
        {
            "duration_hours": 0.5,
            "arrival_rate": 6.0,
            "analysts": 1,
            "policy": "FIFO",
            "surge_enabled": False,
            "correlation_enabled": False,
            "seed": 7,
        }
    )


@pytest.fixture
def overloaded_config() -> SimulationConfig:
    """1 analyst, high arrival rate: a queue is guaranteed to form."""
    return SimulationConfig.from_dict(
        {
            "duration_hours": 2.0,
            "arrival_rate": 20.0,
            "analysts": 1,
            "policy": "PRIORITY",
            "surge_enabled": False,
            "correlation_enabled": False,
            "seed": 123,
        }
    )
