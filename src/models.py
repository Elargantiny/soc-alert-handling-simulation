"""Data models for the SOC simulation.

This module has no SimPy, Streamlit, or file I/O dependency so it can be
imported and tested in isolation. Time is in minutes on the simulation
clock, unless a field name says otherwise.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class Severity(Enum):
    """Alert severity, highest first."""

    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

    @property
    def priority(self) -> int:
        """Priority number: smaller means higher priority (SimPy order)."""
        return {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}[self.value]

    @classmethod
    def from_str(cls, value: str) -> "Severity":
        for member in cls:
            if member.value.lower() == value.strip().lower():
                return member
        raise ValueError(f"Unknown severity: {value!r}")


class AlertSource(Enum):
    """Where an alert came from."""

    SIEM = "SIEM"
    FIREWALL = "Firewall"
    IDS = "IDS/IPS"
    EDR = "EDR"

    @classmethod
    def from_str(cls, value: str) -> "AlertSource":
        normalised = value.strip().lower().replace("/", "").replace(" ", "")
        mapping = {
            "siem": cls.SIEM,
            "firewall": cls.FIREWALL,
            "fw": cls.FIREWALL,
            "ids": cls.IDS,
            "idsips": cls.IDS,
            "ips": cls.IDS,
            "edr": cls.EDR,
        }
        if normalised not in mapping:
            raise ValueError(f"Unknown alert source: {value!r}")
        return mapping[normalised]


class Verdict(Enum):
    """True Positive (real threat) or False Positive (false alarm)."""

    TP = "TP"
    FP = "FP"


class SchedulingPolicy(Enum):
    """Queue discipline."""

    FIFO = "FIFO"
    PRIORITY = "PRIORITY"

    @classmethod
    def from_str(cls, value: str) -> "SchedulingPolicy":
        normalised = value.strip().upper()
        if normalised in ("FIFO", "FIRST_IN_FIRST_OUT"):
            return cls.FIFO
        if normalised in ("PRIORITY", "SEVERITY_PRIORITY", "SEVERITY-PRIORITY"):
            return cls.PRIORITY
        raise ValueError(f"Unknown scheduling policy: {value!r}")


class ServiceDistribution(Enum):
    """Service-time distribution."""

    LOGNORMAL = "lognormal"
    EXPONENTIAL = "exponential"

    @classmethod
    def from_str(cls, value: str) -> "ServiceDistribution":
        normalised = value.strip().lower()
        if normalised == "lognormal":
            return cls.LOGNORMAL
        if normalised == "exponential":
            return cls.EXPONENTIAL
        raise ValueError(f"Unknown service distribution: {value!r}")


@dataclass
class RawAlert:
    """One generated alert. One row per raw alert in the output log."""

    alert_id: int
    arrival_time: float  # minutes
    source: AlertSource
    severity: Severity
    verdict: Verdict
    incident_id: Optional[int] = None
    correlation_delay: float = 0.0  # minutes, submit - arrival
    queue_waiting: Optional[float] = None  # minutes, start - submit
    total_waiting: Optional[float] = None  # minutes, start - arrival
    response_time: Optional[float] = None  # minutes, end - arrival
    service_start: Optional[float] = None
    service_end: Optional[float] = None
    escalated: bool = False
    sla_violated: bool = False
    status: str = "pending"  # "completed" or "pending"

    def to_dict(self) -> dict[str, Any]:
        return {
            "alert_id": self.alert_id,
            "arrival_time": self.arrival_time,
            "source": self.source.value,
            "severity": self.severity.value,
            "verdict": self.verdict.value,
            "incident_id": self.incident_id,
            "correlation_delay": self.correlation_delay,
            "queue_waiting": self.queue_waiting,
            "total_waiting": self.total_waiting,
            "response_time": self.response_time,
            "service_start": self.service_start,
            "service_end": self.service_end,
            "escalated": self.escalated,
            "sla_violated": self.sla_violated,
            "status": self.status,
        }


@dataclass
class Incident:
    """One service task: a group of >=1 raw alerts investigated together."""

    incident_id: int
    root_alert_id: int
    source: AlertSource
    severity: Severity
    verdict: Verdict  # verdict of the root alert
    arrival_time: float  # root arrival, minutes
    submit_time: Optional[float] = None  # minutes
    start_time: Optional[float] = None
    end_time: Optional[float] = None
    service_time: Optional[float] = None  # minutes
    alert_ids: list[int] = field(default_factory=list)
    escalated: bool = False
    status: str = "pending"  # "completed" or "pending"

    @property
    def n_alerts(self) -> int:
        return len(self.alert_ids)

    @property
    def queue_waiting(self) -> Optional[float]:
        if self.start_time is None or self.submit_time is None:
            return None
        return self.start_time - self.submit_time

    def to_dict(self) -> dict[str, Any]:
        return {
            "incident_id": self.incident_id,
            "root_alert_id": self.root_alert_id,
            "source": self.source.value,
            "severity": self.severity.value,
            "verdict": self.verdict.value,
            "arrival_time": self.arrival_time,
            "submit_time": self.submit_time,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "service_time": self.service_time,
            "n_alerts": self.n_alerts,
            "alert_ids": ",".join(str(i) for i in self.alert_ids),
            "escalated": self.escalated,
            "status": self.status,
        }


@dataclass
class RunResult:
    """Everything one replication produced, before aggregation."""

    config: Any  # SimulationConfig, typed as Any to avoid a circular import
    seed: int
    alerts: list[RawAlert] = field(default_factory=list)
    incidents: list[Incident] = field(default_factory=list)
    # queue_series: list of (time_minutes, queue_length) snapshots.
    queue_series: list[tuple[float, int]] = field(default_factory=list)
    end_time: float = 0.0  # minutes, final completion or drain timeout
    metrics: dict[str, Any] = field(default_factory=dict)
