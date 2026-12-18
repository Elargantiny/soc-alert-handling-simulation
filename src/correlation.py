"""Alert correlation: group matching alerts into one incident.

Rule (Phase 1 §7): alerts can be grouped when they share the same
source and severity. The first alert becomes the root. Alerts arriving
within W_corr minutes after the root join the group. The group closes
at root_time + W_corr and is then submitted to the analyst queue.
Merged alerts are never lost: they complete with their incident.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .config import SimulationConfig
from .models import AlertSource, RawAlert, Severity


@dataclass
class CorrelationGroup:
    key: tuple[AlertSource, Severity]
    root: RawAlert
    close_time: float  # minutes
    alerts: list[RawAlert] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.alerts:
            self.alerts = [self.root]

    @property
    def root_time(self) -> float:
        return self.root.arrival_time


def group_service_time(root_service_min: float, n_alerts: int, extra_per_child_min: float) -> float:
    """Service time for a group: root + delta * (n - 1) (Phase 1 Eq. 5.6)."""
    if n_alerts < 1:
        raise ValueError("n_alerts must be >= 1")
    return float(root_service_min + extra_per_child_min * (n_alerts - 1))


class CorrelationManager:
    """Tracks open correlation groups for one replication."""

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.open_groups: dict[tuple[AlertSource, Severity], CorrelationGroup] = {}

    def add(self, alert: RawAlert) -> tuple[CorrelationGroup, bool]:
        """Add an alert to a group.

        Returns:
            (group, is_new_group). If correlation is off, every alert
            is its own group and is_new_group is always True.
        """
        if not self.config.correlation_enabled:
            group = CorrelationGroup(
                key=(alert.source, alert.severity),
                root=alert,
                close_time=alert.arrival_time,
                alerts=[alert],
            )
            return group, True
        key = (alert.source, alert.severity)
        group = self.open_groups.get(key)
        if group is not None and alert.arrival_time <= group.close_time:
            group.alerts.append(alert)
            return group, False
        new_group = CorrelationGroup(
            key=key,
            root=alert,
            close_time=alert.arrival_time + self.config.correlation_window_min,
            alerts=[alert],
        )
        self.open_groups[key] = new_group
        return new_group, True

    def close(self, group: CorrelationGroup) -> None:
        """Remove a group from the open set (called when it is submitted)."""
        current = self.open_groups.get(group.key)
        if current is group:
            del self.open_groups[group.key]
