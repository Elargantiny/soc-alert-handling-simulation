"""Scheduling policies: FIFO and severity-priority."""
from __future__ import annotations

from .models import SchedulingPolicy, Severity


def priority_of(severity: Severity) -> int:
    """Priority number for a severity: Critical 0, High 1, Medium 2, Low 3."""
    return severity.priority


def priority_for(policy: SchedulingPolicy, severity: Severity) -> int:
    """Priority to pass to SimPy PriorityResource.

    FIFO: every incident gets priority 0, so SimPy serves in request
    (arrival) order. Priority: severity priority numbers.
    """
    if policy is SchedulingPolicy.FIFO:
        return 0
    return priority_of(severity)
