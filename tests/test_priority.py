"""Tests for queue ordering: FIFO preserves order, priority jumps it."""
from __future__ import annotations

import simpy

from src.engine import run_simulation
from src.scheduling import priority_for
from src.models import SchedulingPolicy, Severity


def test_priority_numbers():
    assert priority_for(SchedulingPolicy.PRIORITY, Severity.CRITICAL) == 0
    assert priority_for(SchedulingPolicy.PRIORITY, Severity.HIGH) == 1
    assert priority_for(SchedulingPolicy.PRIORITY, Severity.MEDIUM) == 2
    assert priority_for(SchedulingPolicy.PRIORITY, Severity.LOW) == 3
    for sev in Severity:
        assert priority_for(SchedulingPolicy.FIFO, sev) == 0


def test_simpy_priority_resource_orders_by_priority():
    """Direct SimPy check: a Critical request jumps a waiting Low request."""
    env = simpy.Environment()
    res = simpy.PriorityResource(env, capacity=1)
    order: list[str] = []

    def holder():
        with res.request(priority=0) as req:
            yield req
            yield env.timeout(10)

    def waiter(name, priority, delay):
        yield env.timeout(delay)
        with res.request(priority=priority) as req:
            yield req
            order.append(name)
            yield env.timeout(1)

    env.process(holder())
    env.process(waiter("low", 3, 1))
    env.process(waiter("critical", 0, 2))
    env.run(until=30)
    assert order == ["critical", "low"]


def _inversions(result) -> int:
    """Count pairs where a later-submitted incident started earlier.

    Under FIFO this must be 0. Under priority it can be > 0.
    """
    started = [i for i in result.incidents if i.start_time is not None]
    started_sorted_by_submit = sorted(started, key=lambda x: (x.submit_time, x.incident_id))
    started_sorted_by_start = sorted(started, key=lambda x: (x.start_time, x.incident_id))
    return sum(1 for a, b in zip(started_sorted_by_submit, started_sorted_by_start) if a.incident_id != b.incident_id)


def test_fifo_preserves_submit_order(overloaded_config):
    cfg = overloaded_config.copy_with(policy="FIFO")
    result = run_simulation(cfg, seed=123)
    assert _inversions(result) == 0


def test_priority_allows_critical_to_jump(overloaded_config):
    cfg = overloaded_config.copy_with(policy="PRIORITY")
    result = run_simulation(cfg, seed=123)
    # With a queue, at least one Critical should start before an
    # earlier-submitted Low incident.
    started = [i for i in result.incidents if i.start_time is not None]
    jumped = False
    for crit in started:
        if crit.severity is not Severity.CRITICAL:
            continue
        for low in started:
            if low.severity is Severity.LOW and low.submit_time < crit.submit_time and crit.start_time < low.start_time:
                jumped = True
    assert jumped, "Expected at least one Critical to jump a waiting Low under priority"
    # And Critical mean waiting should be below Low mean waiting.
    assert result.metrics["mean_queue_waiting_critical"] < result.metrics["mean_queue_waiting_low"]
