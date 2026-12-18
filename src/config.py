"""Configuration for the SOC simulation.

All parameters are data, not hard-coded values in the engine. Baseline
values are the Phase 1 approved proposal: synthetic illustrative
assumptions, not real SOC data. See docs/02-mathematical-model.md §17.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .models import (
    AlertSource,
    SchedulingPolicy,
    ServiceDistribution,
    Severity,
)


def _severity_map(values: dict[str, float]) -> dict[Severity, float]:
    return {Severity.from_str(k): float(v) for k, v in values.items()}


def _source_map(values: dict[str, float]) -> dict[AlertSource, float]:
    return {AlertSource.from_str(k): float(v) for k, v in values.items()}


@dataclass
class SimulationConfig:
    """One complete, validated simulation configuration."""

    duration_hours: float = 8.0
    arrival_rate: float = 9.0  # alerts / hour, baseline lambda_0
    analysts: int = 2
    policy: SchedulingPolicy = SchedulingPolicy.FIFO
    service_distribution: ServiceDistribution = ServiceDistribution.LOGNORMAL
    service_sigma: float = 0.6

    severity_probs: dict[Severity, float] = field(
        default_factory=lambda: {
            Severity.CRITICAL: 0.08,
            Severity.HIGH: 0.22,
            Severity.MEDIUM: 0.35,
            Severity.LOW: 0.35,
        }
    )
    source_probs: dict[AlertSource, float] = field(
        default_factory=lambda: {
            AlertSource.SIEM: 0.40,
            AlertSource.FIREWALL: 0.25,
            AlertSource.IDS: 0.20,
            AlertSource.EDR: 0.15,
        }
    )
    fp_probs: dict[Severity, float] = field(
        default_factory=lambda: {
            Severity.CRITICAL: 0.15,
            Severity.HIGH: 0.30,
            Severity.MEDIUM: 0.50,
            Severity.LOW: 0.65,
        }
    )
    # Mean service time in minutes, TP and FP, by severity.
    service_mean_tp: dict[Severity, float] = field(
        default_factory=lambda: {
            Severity.CRITICAL: 25.0,
            Severity.HIGH: 18.0,
            Severity.MEDIUM: 12.0,
            Severity.LOW: 7.0,
        }
    )
    service_mean_fp: dict[Severity, float] = field(
        default_factory=lambda: {
            Severity.CRITICAL: 12.5,
            Severity.HIGH: 9.0,
            Severity.MEDIUM: 6.0,
            Severity.LOW: 3.5,
        }
    )

    # Surge
    surge_enabled: bool = False
    surge_multiplier: float = 2.5
    surge_start_min: float = 120.0
    surge_duration_min: float = 60.0
    surge_severity_probs: dict[Severity, float] | None = None

    # Correlation
    correlation_enabled: bool = False
    correlation_window_min: float = 10.0
    correlation_extra_min_per_child: float = 2.0

    sla_thresholds_min: dict[Severity, float] = field(
        default_factory=lambda: {
            Severity.CRITICAL: 15.0,
            Severity.HIGH: 60.0,
            Severity.MEDIUM: 240.0,
            Severity.LOW: 480.0,
        }
    )
    escalation_wait_min: float = 60.0
    drain_timeout_min: float = 240.0

    # Cost (synthetic dollars)
    analyst_hourly_cost: float = 30.0
    penalty_per_sla_violation: float = 200.0

    seed: int = 1000
    replications: int = 30

    # -- derived properties -------------------------------------------------
    @property
    def horizon_min(self) -> float:
        return self.duration_hours * 60.0

    def mean_service_time(self) -> float:
        """Overall mean service time per raw alert, minutes (Eq. E13)."""
        total = 0.0
        for sev in Severity:
            p = self.severity_probs[sev]
            f = self.fp_probs[sev]
            total += p * ((1 - f) * self.service_mean_tp[sev] + f * self.service_mean_fp[sev])
        return total

    def mean_service_rate(self) -> float:
        """Mean service rate per analyst, alerts / hour."""
        return 60.0 / self.mean_service_time()

    def overall_fp_rate(self) -> float:
        """Overall FP fraction, sum_s p_s * f_s."""
        return sum(self.severity_probs[s] * self.fp_probs[s] for s in Severity)

    def fp_service_is_half(self) -> bool:
        """Approved decision check: FP mean service is exactly half the TP mean, per severity.

        This is a *check*, not a validation rule: `validate()` does not
        enforce it, because the M/M/c validation case intentionally
        overrides FP means to equal TP means. The base config must
        satisfy it; see `tests/test_config.py`.
        """
        return all(
            abs(self.service_mean_fp[s] - 0.5 * self.service_mean_tp[s]) < 1e-9 for s in Severity
        )

    def theoretical_utilization(self, arrival_rate: float | None = None) -> float:
        """rho = lambda / (c * mu). Approximation only, see Phase 1 §11."""
        lam = self.arrival_rate if arrival_rate is None else arrival_rate
        return lam / (self.analysts * self.mean_service_rate())

    def is_stable(self) -> bool:
        return self.theoretical_utilization() < 1.0

    def rate_at(self, time_min: float) -> float:
        """Arrival rate (alerts/hour) at simulated time `time_min`."""
        if self.surge_enabled and self.surge_start_min <= time_min < self.surge_start_min + self.surge_duration_min:
            return self.arrival_rate * self.surge_multiplier
        return self.arrival_rate

    def severity_probs_at(self, time_min: float) -> dict[Severity, float]:
        """Severity distribution at `time_min` (surge mix if in surge)."""
        if (
            self.surge_enabled
            and self.surge_severity_probs is not None
            and self.surge_start_min <= time_min < self.surge_start_min + self.surge_duration_min
        ):
            return self.surge_severity_probs
        return self.severity_probs

    # -- validation ---------------------------------------------------------
    def validate(self) -> None:
        """Raise ValueError if any parameter is out of range."""
        if self.duration_hours <= 0:
            raise ValueError("duration_hours must be > 0")
        if self.arrival_rate <= 0:
            raise ValueError("arrival_rate must be > 0")
        if self.analysts < 1:
            raise ValueError("analysts must be >= 1")
        if self.service_sigma <= 0:
            raise ValueError("service_sigma must be > 0")
        if self.drain_timeout_min < 0:
            raise ValueError("drain_timeout_min must be >= 0")
        if self.correlation_window_min < 0:
            raise ValueError("correlation_window_min must be >= 0")
        for name, probs in [
            ("severity_probs", self.severity_probs),
            ("source_probs", self.source_probs),
            ("surge_severity_probs", self.surge_severity_probs),
        ]:
            if probs is None:
                continue
            total = sum(probs.values())
            if not math.isclose(total, 1.0, abs_tol=1e-6):
                raise ValueError(f"{name} must sum to 1, got {total}")
            for key, value in probs.items():
                if not 0.0 <= value <= 1.0:
                    raise ValueError(f"{name}[{key}] must be in [0, 1], got {value}")
        for name, probs in [("fp_probs", self.fp_probs)]:
            for key, value in probs.items():
                if not 0.0 <= value <= 1.0:
                    raise ValueError(f"{name}[{key}] must be in [0, 1], got {value}")
        for mapping in (self.service_mean_tp, self.service_mean_fp):
            for key, value in mapping.items():
                if value <= 0:
                    raise ValueError(f"service mean for {key} must be > 0, got {value}")

    # -- construction -------------------------------------------------------
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SimulationConfig":
        """Build a config from a plain dict (YAML or dashboard)."""
        cfg = cls()
        if not data:
            cfg.validate()
            return cfg
        # Simple scalar fields.
        for fname in [
            "duration_hours", "arrival_rate", "analysts", "service_sigma",
            "surge_enabled", "surge_multiplier", "surge_start_min",
            "surge_duration_min", "correlation_enabled",
            "correlation_window_min", "correlation_extra_min_per_child",
            "escalation_wait_min", "drain_timeout_min",
            "analyst_hourly_cost", "penalty_per_sla_violation",
            "seed", "replications",
        ]:
            if fname in data and data[fname] is not None:
                setattr(cfg, fname, data[fname])
        if "policy" in data and data["policy"] is not None:
            cfg.policy = data["policy"] if isinstance(data["policy"], SchedulingPolicy) else SchedulingPolicy.from_str(str(data["policy"]))
        if "service_distribution" in data and data["service_distribution"] is not None:
            cfg.service_distribution = data["service_distribution"] if isinstance(data["service_distribution"], ServiceDistribution) else ServiceDistribution.from_str(str(data["service_distribution"]))
        if data.get("severity_probs"):
            cfg.severity_probs = _severity_map(data["severity_probs"])
        if data.get("source_probs"):
            cfg.source_probs = _source_map(data["source_probs"])
        if data.get("fp_probs"):
            cfg.fp_probs = _severity_map(data["fp_probs"])
        if data.get("service_mean_tp"):
            cfg.service_mean_tp = _severity_map(data["service_mean_tp"])
        if data.get("service_mean_fp"):
            cfg.service_mean_fp = _severity_map(data["service_mean_fp"])
        if data.get("sla_thresholds_min"):
            cfg.sla_thresholds_min = _severity_map(data["sla_thresholds_min"])
        if data.get("surge_severity_probs"):
            cfg.surge_severity_probs = _severity_map(data["surge_severity_probs"])
        cfg.validate()
        return cfg

    @classmethod
    def from_yaml(cls, path: str | Path) -> "SimulationConfig":
        """Load a config from a YAML file."""
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        return cls.from_dict(data)

    def to_dict(self) -> dict[str, Any]:
        """Serialise to plain dicts/strings (for YAML, CSV headers, logs)."""
        return {
            "duration_hours": self.duration_hours,
            "arrival_rate": self.arrival_rate,
            "analysts": self.analysts,
            "policy": self.policy.value,
            "service_distribution": self.service_distribution.value,
            "service_sigma": self.service_sigma,
            "severity_probs": {s.value: p for s, p in self.severity_probs.items()},
            "source_probs": {s.value: p for s, p in self.source_probs.items()},
            "fp_probs": {s.value: p for s, p in self.fp_probs.items()},
            "service_mean_tp": {s.value: v for s, v in self.service_mean_tp.items()},
            "service_mean_fp": {s.value: v for s, v in self.service_mean_fp.items()},
            "surge_enabled": self.surge_enabled,
            "surge_multiplier": self.surge_multiplier,
            "surge_start_min": self.surge_start_min,
            "surge_duration_min": self.surge_duration_min,
            "surge_severity_probs": (
                {s.value: p for s, p in self.surge_severity_probs.items()}
                if self.surge_severity_probs else None
            ),
            "correlation_enabled": self.correlation_enabled,
            "correlation_window_min": self.correlation_window_min,
            "correlation_extra_min_per_child": self.correlation_extra_min_per_child,
            "sla_thresholds_min": {s.value: v for s, v in self.sla_thresholds_min.items()},
            "escalation_wait_min": self.escalation_wait_min,
            "drain_timeout_min": self.drain_timeout_min,
            "analyst_hourly_cost": self.analyst_hourly_cost,
            "penalty_per_sla_violation": self.penalty_per_sla_violation,
            "seed": self.seed,
            "replications": self.replications,
        }

    def copy_with(self, **overrides: Any) -> "SimulationConfig":
        """Return a copy with the given fields replaced."""
        data = self.to_dict()
        # to_dict uses string keys for enums; from_dict handles them.
        data.update(overrides)
        return SimulationConfig.from_dict(data)


def load_config(path: str | Path) -> SimulationConfig:
    """Convenience loader used by the CLI and the dashboard."""
    return SimulationConfig.from_yaml(path)
