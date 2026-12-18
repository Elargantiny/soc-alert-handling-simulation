"""SimPy simulation engine for the SOC.

Time is in minutes. One replication:
  1. Generate raw alerts in [0, horizon] with Poisson arrivals.
  2. Optionally correlate them into incidents.
  3. Queue incidents on a SimPy PriorityResource (c analysts).
  4. Serve each incident non-preemptively, log every event.
  5. Drain after the horizon until all work finishes or the drain
     timeout expires. Pending work is recorded as pending, never as
     completed.
"""
from __future__ import annotations

import simpy

from .config import SimulationConfig
from .correlation import CorrelationGroup, CorrelationManager, group_service_time
from .distributions import service_time_minutes
from .generator import AlertGenerator
from .metrics import compute_metrics
from .models import Incident, RawAlert, RunResult
from .scheduling import priority_for
from .utils import make_rng


class SOCEngine:
    """Runs one replication of the SOC model."""

    def __init__(self, config: SimulationConfig, seed: int | None = None):
        self.config = config
        self.config.validate()
        self.seed = config.seed if seed is None else int(seed)
        self.rng = make_rng(self.seed)
        self.env = simpy.Environment()
        self.resource = simpy.PriorityResource(self.env, capacity=config.analysts)
        self.generator = AlertGenerator(config, rng=self.rng)
        self.correlation = CorrelationManager(config)
        self.alerts: list[RawAlert] = []
        self.incidents: list[Incident] = []
        self.queue_series: list[tuple[float, int]] = [(0.0, 0)]
        self._queue_length = 0
        self._next_incident_id = 0

    # -- queue bookkeeping --------------------------------------------------
    def _record_queue(self) -> None:
        self.queue_series.append((float(self.env.now), self._queue_length))

    def _queue_inc(self) -> None:
        self._queue_length += 1
        self._record_queue()

    def _queue_dec(self) -> None:
        self._queue_length = max(0, self._queue_length - 1)
        self._record_queue()

    # -- main entry point ---------------------------------------------------
    def run(self) -> RunResult:
        """Run the replication and return a RunResult with metrics."""
        self.env.process(self._arrival_process())
        horizon = self.config.horizon_min
        self.env.run(until=horizon + self.config.drain_timeout_min)
        end_time = self._final_end_time(horizon)
        result = RunResult(
            config=self.config,
            seed=self.seed,
            alerts=self.alerts,
            incidents=self.incidents,
            queue_series=list(self.queue_series),
            end_time=float(end_time),
        )
        result.metrics = compute_metrics(result)
        return result

    def _final_end_time(self, horizon: float) -> float:
        """Last completion time, or the drain timeout if work is pending."""
        completed_ends = [i.end_time for i in self.incidents if i.end_time is not None]
        pending = any(i.status != "completed" for i in self.incidents)
        if completed_ends and not pending:
            return max(completed_ends)
        if completed_ends and pending:
            return horizon + self.config.drain_timeout_min
        # No incidents at all (very low arrival rate in a short run).
        return horizon

    # -- arrival process ----------------------------------------------------
    def _arrival_process(self):
        """Generate alerts until the horizon, then stop generating."""
        horizon = self.config.horizon_min
        current = 0.0
        while True:
            gap = self.generator.next_gap_minutes(current)
            arrival = current + gap
            if arrival >= horizon:
                break
            # Advance the clock to the arrival, then create the alert.
            yield self.env.timeout(arrival - self.env.now)
            current = float(self.env.now)
            alert = self.generator.make_alert(len(self.alerts), current)
            self.alerts.append(alert)
            self._handle_arrival(alert)
            current = float(self.env.now)

    def _handle_arrival(self, alert: RawAlert) -> None:
        """Route an alert through correlation (if on) or straight to queue."""
        if not self.config.correlation_enabled:
            group = CorrelationGroup(
                key=(alert.source, alert.severity),
                root=alert,
                close_time=alert.arrival_time,
                alerts=[alert],
            )
            self._submit_group(group)
            return
        group, is_new = self.correlation.add(alert)
        if is_new:
            # Schedule the group to close after the correlation window.
            self.env.process(self._close_group_process(group))

    def _close_group_process(self, group: CorrelationGroup):
        """Wait until the group's close time, then submit it."""
        wait = group.close_time - self.env.now
        if wait > 0:
            yield self.env.timeout(wait)
        # Only submit if this group is still the open one for its key.
        current = self.correlation.open_groups.get(group.key)
        if current is group:
            self.correlation.close(group)
            self._submit_group(group)

    # -- incident submission and service ------------------------------------
    def _submit_group(self, group: CorrelationGroup) -> None:
        """Turn a closed group into an incident and queue it."""
        incident_id = self._next_incident_id
        self._next_incident_id += 1
        submit_time = float(self.env.now)
        incident = Incident(
            incident_id=incident_id,
            root_alert_id=group.root.alert_id,
            source=group.root.source,
            severity=group.root.severity,
            verdict=group.root.verdict,
            arrival_time=group.root.arrival_time,
            submit_time=submit_time,
            alert_ids=[a.alert_id for a in group.alerts],
        )
        for alert in group.alerts:
            alert.incident_id = incident_id
            alert.correlation_delay = submit_time - alert.arrival_time
        self.incidents.append(incident)
        self._queue_inc()
        self.env.process(self._incident_process(incident, group))

    def _incident_process(self, incident: Incident, group: CorrelationGroup):
        """Request an analyst, wait, serve, release, and log completion."""
        cfg = self.config
        priority = priority_for(cfg.policy, incident.severity)
        request = self.resource.request(priority=priority)
        yield request
        # Service starts now.
        start = float(self.env.now)
        incident.start_time = start
        self._queue_dec()
        queue_waiting = start - (incident.submit_time or start)
        # Draw service time: root service + delta per extra child.
        root_service = service_time_minutes(
            self.rng, cfg, incident.severity, incident.verdict
        )
        service = group_service_time(
            root_service, incident.n_alerts, cfg.correlation_extra_min_per_child
        )
        incident.service_time = float(service)
        try:
            yield self.env.timeout(service)
        except simpy.Interrupt:
            # Not used in v1.0 (non-preemptive), kept for safety.
            self.resource.release(request)
            raise
        end = float(self.env.now)
        incident.end_time = end
        incident.status = "completed"
        self.resource.release(request)
        # Escalation is a flag only (Phase 1 §8): Critical TP, or
        # queue waiting longer than the escalation threshold.
        incident.escalated = bool(
            (incident.severity.value == "Critical" and incident.verdict.value == "TP")
            or queue_waiting > cfg.escalation_wait_min
        )
        # Complete every raw alert in the incident.
        for alert in group.alerts:
            alert.service_start = start
            alert.service_end = end
            alert.queue_waiting = queue_waiting
            alert.total_waiting = start - alert.arrival_time
            alert.response_time = end - alert.arrival_time
            alert.escalated = incident.escalated
            alert.sla_violated = queue_waiting > cfg.sla_thresholds_min[alert.severity]
            alert.status = "completed"


def run_simulation(config: SimulationConfig, seed: int | None = None) -> RunResult:
    """Convenience function: run one replication and return its result."""
    engine = SOCEngine(config, seed=seed)
    return engine.run()
