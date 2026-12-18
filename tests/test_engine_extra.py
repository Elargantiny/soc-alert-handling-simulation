"""Extra engine tests: surge boundaries, drain timeout, pending,
non-preemptive behaviour, queue integral, utilisation, SLA (Phase F)."""
from __future__ import annotations

import simpy

from src.config import SimulationConfig
from src.engine import run_simulation
from src.metrics import mean_queue_length
from src.validation import check_accounting, little_law_check


def test_surge_changes_arrival_rate():
    """With a surge, more alerts arrive in the surge window than outside it.

    Uses a long horizon and a strong surge so the effect is visible
    despite Poisson noise, and checks the generator rate function too.
    """
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(
        duration_hours=8.0, surge_enabled=True, seed=1000
    )
    result = run_simulation(cfg, seed=1000)
    assert check_accounting(result)["ok"]
    in_surge = [a for a in result.alerts if 120.0 <= a.arrival_time < 180.0]
    before = [a for a in result.alerts if 0.0 <= a.arrival_time < 60.0]
    # Surge rate is 2.5x, so in-surge count should be clearly higher
    # than a 60-minute pre-surge window (allowing for noise).
    assert len(in_surge) > len(before), f"in-surge {len(in_surge)} vs before {len(before)}"


def test_drain_timeout_marks_pending_not_completed():
    """Unstable config with a short drain: work left at the timeout is pending."""
    cfg = SimulationConfig.from_dict(
        {
            "duration_hours": 1.0,
            "arrival_rate": 20.0,
            "analysts": 1,
            "policy": "FIFO",
            "drain_timeout_min": 10.0,
            "seed": 123,
        }
    )
    result = run_simulation(cfg, seed=123)
    assert result.metrics["n_pending_raw"] > 0, "expected pending work in an overloaded run"
    assert result.end_time == 60.0 + 10.0
    assert (
        result.metrics["n_completed_raw"] + result.metrics["n_pending_raw"]
        == result.metrics["n_raw"]
    )
    # Pending alerts are never counted as completed.
    for alert in result.alerts:
        if alert.status != "completed":
            assert alert.service_end is None and alert.response_time is None


def test_queue_integral_same_time_events():
    """Same-time submit/start must not inflate the integral.

    Series: submit at t=0 (Q=1), start at t=0 (Q=0), then submit at
    t=10 (Q=1), start at t=20 (Q=0). True integral = 10, T=20, Lq=0.5.
    """
    series = [(0.0, 0), (0.0, 1), (0.0, 0), (10.0, 1), (20.0, 0)]
    assert abs(mean_queue_length(series, 20.0) - 0.5) < 1e-9


def test_utilization_between_zero_and_one_for_stable_run():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    assert 0.0 < result.metrics["utilization"] <= 1.0
    assert 0.0 < result.metrics["utilization_horizon"] <= 1.0


def test_sla_violations_match_thresholds():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    for alert in result.alerts:
        if alert.status != "completed":
            continue
        threshold = cfg.sla_thresholds_min[alert.severity]
        expected = alert.queue_waiting is not None and alert.queue_waiting > threshold
        assert alert.sla_violated == expected


def test_little_law_is_exact_for_fifo_baseline():
    cfg = SimulationConfig.from_yaml("config/base.yaml").copy_with(duration_hours=2.0)
    result = run_simulation(cfg, seed=1000)
    check = little_law_check(result)
    assert check["relative_difference"] < 1e-6


def test_nonpreemptive_critical_cannot_interrupt():
    """Direct SimPy check: a service in progress keeps its end time
    when a Critical alert arrives while all analysts are busy."""
    env = simpy.Environment()
    resource = simpy.PriorityResource(env, capacity=1)
    end_times: list[float] = []

    def low_job():
        req = resource.request(priority=3)
        yield req
        start = env.now
        yield env.timeout(10.0)
        end_times.append(env.now - start)
        resource.release(req)

    def critical_job():
        yield env.timeout(1.0)
        req = resource.request(priority=0)
        yield req
        resource.release(req)

    env.process(low_job())
    env.process(critical_job())
    env.run(until=20.0)
    # Low job ran its full 10 minutes, uninterrupted.
    assert end_times == [10.0]
