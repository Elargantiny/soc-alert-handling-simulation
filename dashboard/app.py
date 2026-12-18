"""Streamlit dashboard for the SOC simulation, in the Intrux style.

Layout copied from the Intrux screenshot Youssef sent (2026-12-07):
dark navy page, purple sidebar header, left navigation
(Dashboard / Escalated Alerts / Incidents / SIEM Configuration /
User Management / My Profile), a top bar with Time Range and Refresh,
8 KPI cards with sparklines and a "vs 1st half" delta, and three charts
(Alerts by Severity, Escalations vs Total Alerts, Top Sources).

What is NOT copied from the screenshot: its numbers. The screenshot
shows example data (490 alerts, 26 Critical, Jun 9–11, sources like
auth-gateway-01). Every number here comes from the simulation run
below — baseline about 74 alerts in 8 hours, sources SIEM / Firewall /
IDS/IPS / EDR, time in simulation minutes. Two screenshot cards have
no exact equivalent in this simulation, so they are mapped honestly
and labelled in the caption:
- "Duplicate Alerts" -> "Correlated Alerts": raw alerts merged into
  incidents (raw alerts − incidents). 0 when correlation is off.
- "Other Dispositions" -> "Pending Alerts": alerts not completed
  when the run ended (0 in the stable baseline).

The 7 simulation sections from Phase E (Overview, System
Configuration, Queue Performance, Severity Analysis, Surge Analysis,
Correlation Analysis, Experiments & Optimization) are kept as tabs
under "Detailed analysis" on the Dashboard page.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow running as `streamlit run dashboard/app.py` from the project root.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from dashboard.components import (
    binned_counts,
    binned_merged,
    config_table_rows,
    count_by_severity,
    count_by_source,
    count_by_verdict,
    escalation_rate,
    filter_by_time_range,
    half_delta,
    is_unstable,
    severity_table,
    sla_table,
    waiting_by_severity_frame,
)
from dashboard.theme import DARK_CSS, LIGHT_CSS
from src.config import SimulationConfig
from src.engine import run_simulation
from src.experiments import (
    run_fp_experiment,
    run_policy_comparison,
    run_scenario,
    run_staffing_experiment,
    scenario_config,
    summarize_results,
)
from src.metrics import alerts_dataframe, incidents_dataframe
from src.optimization import evaluate_configurations
from src.visualization import (
    alerts_by_severity_over_time_chart,
    arrivals_over_time_chart,
    escalations_vs_total_chart,
    queue_length_chart,
    severity_distribution_chart,
    sparkline_chart,
    top_sources_chart,
    waiting_by_severity_chart,
)

st.set_page_config(page_title="Intrux — SOC Dashboard", layout="wide", page_icon="🛡️")

# --- Dark mode toggle (sidebar, bottom) ------------------------------------
if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = True
st.markdown(DARK_CSS if st.session_state["dark_mode"] else LIGHT_CSS, unsafe_allow_html=True)

# --- Sidebar: Intrux header + navigation ------------------------------------
st.sidebar.markdown(
    "<div style='background: linear-gradient(90deg, #6d28d9, #7c5cff); "
    "border-radius: 10px; padding: 12px 14px; margin-bottom: 12px;'>"
    "<span style='font-size: 1.4rem; font-weight: 700; color: white;'>🛡️ Intrux</span><br>"
    "<span style='font-size: 0.8rem; color: #ddd6fe;'>SOC Alert Handling &amp; Optimisation</span></div>",
    unsafe_allow_html=True,
)
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Escalated Alerts", "Incidents"],
    label_visibility="collapsed",
    key="intrux_nav",
)
st.sidebar.markdown("**SETTINGS**")
st.sidebar.markdown("---")

# --- Sidebar: simulation controls -------------------------------------------
st.sidebar.header("Simulation controls")
base = SimulationConfig.from_yaml(ROOT / "config" / "base.yaml")
duration = st.sidebar.slider("Duration (hours)", 1.0, 12.0, float(base.duration_hours), 0.5)
arrival = st.sidebar.slider("Arrival rate (alerts/hour)", 1.0, 30.0, float(base.arrival_rate), 0.5)
analysts = st.sidebar.slider("Analysts", 1, 5, int(base.analysts), 1)
policy = st.sidebar.selectbox(
    "Scheduling policy", ["FIFO", "PRIORITY"],
    index=0 if base.policy.value == "FIFO" else 1,
    help="Scenario A baseline is FIFO. Severity-priority is the Scenario D alternative.",
)
surge = st.sidebar.checkbox("Attack surge", value=False)
surge_mult = st.sidebar.slider("Surge multiplier (×)", 1.0, 5.0, float(base.surge_multiplier), 0.5) if surge else float(base.surge_multiplier)
surge_start = st.sidebar.slider("Surge start (min)", 0, 400, int(base.surge_start_min), 10) if surge else float(base.surge_start_min)
surge_dur = st.sidebar.slider("Surge duration (min)", 10, 180, int(base.surge_duration_min), 10) if surge else float(base.surge_duration_min)
correlation = st.sidebar.checkbox("Alert correlation", value=False)
corr_window = st.sidebar.slider("Correlation window (min)", 5, 30, int(base.correlation_window_min), 5) if correlation else float(base.correlation_window_min)
seed = st.sidebar.number_input("Random seed", value=1000, step=1)
replications = st.sidebar.slider("Replications (for comparison)", 1, 10, 3, 1)

config = base.copy_with(
    duration_hours=duration,
    arrival_rate=arrival,
    analysts=analysts,
    policy=policy,
    surge_enabled=surge,
    surge_multiplier=surge_mult,
    surge_start_min=surge_start,
    surge_duration_min=surge_dur,
    correlation_enabled=correlation,
    correlation_window_min=corr_window,
    seed=int(seed),
)
rho = config.theoretical_utilization()
if is_unstable(config):
    st.warning(f"⚠️ Unstable configuration: theoretical utilisation ρ = {rho:.2f} ≥ 1. The queue will grow. Expect pending alerts.")
else:
    st.sidebar.info(f"Theoretical utilisation ρ = {rho:.2f} (stable if < 1)")

if st.sidebar.button("Run simulation"):
    st.session_state["result"] = run_simulation(config, seed=int(seed))
    st.session_state["config"] = config
    st.session_state["last_refresh"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

# Auto-run the baseline once on first load, so every page has data.
if "result" not in st.session_state:
    st.session_state["result"] = run_simulation(config, seed=int(seed))
    st.session_state["config"] = config
    st.session_state["last_refresh"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

result = st.session_state.get("result")
cfg = st.session_state.get("config", config)
m = result.metrics

# --- Sidebar footer: user, dark mode, logout --------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("**Youssef Osama**  \nSolo student project")
st.session_state.setdefault("dark_mode_toggle", True)
if st.sidebar.checkbox("🌙 Dark Mode", key="dark_mode_toggle"):
    st.session_state["dark_mode"] = True
else:
    st.session_state["dark_mode"] = False
if st.sidebar.button("⎋ Logout"):
    st.sidebar.info("Single-user local project — there is no account to log out of.")

# --- Top bar: title, last refresh, time range, refresh -----------------------
top_title, top_refresh = st.columns([3, 2])
with top_title:
    st.title("Dashboard")
    st.caption(
        f"Last refresh: {st.session_state.get('last_refresh', '—')} · "
        f"Policy **{cfg.policy.value}**, analysts **{cfg.analysts}**, "
        f"arrival rate **{cfg.arrival_rate:.1f}/hour**, duration **{cfg.duration_hours:.0f} h**, seed **{int(seed)}**. "
        "Synthetic data only — all parameters are illustrative academic assumptions, not real SOC data."
    )
with top_refresh:
    time_range = st.selectbox(
        "Time Range", ["Full run", "First half", "Second half"],
        help="Filters the KPI cards and the three charts below to that part of the run. The performance summary underneath is always the full run.",
        key="time_range",
    )
    if st.button("↻ Refresh", key="refresh_btn"):
        st.session_state["result"] = run_simulation(cfg, seed=int(seed))
        st.session_state["last_refresh"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        st.rerun()

df_full = alerts_dataframe(result)
idf_full = incidents_dataframe(result)
df = filter_by_time_range(df_full, time_range, float(cfg.duration_hours))
idf = filter_by_time_range(idf_full, time_range, float(cfg.duration_hours))
bins = binned_counts(df, bin_minutes=30)
merged_series = binned_merged(df, idf, bin_minutes=30)

# --- Settings pages (from the sidebar selectbox) ------------------------------
# The main navigation radio above switches Dashboard / Escalated /
# Incidents; settings pages are opened from this selectbox so choosing
# one never hijacks the main navigation.
settings_choice = st.sidebar.selectbox(
    "Open settings page", ["—", "SIEM Configuration", "User Management", "My Profile"],
    key="settings_page_select",
)

if settings_choice == "SIEM Configuration":
    st.subheader("SIEM Configuration")
    st.write("Alert sources and severity mix used by this simulation run. These are the approved synthetic parameters, not a real SIEM.")
    st.dataframe(severity_table(cfg), use_container_width=True)
    st.dataframe(pd.DataFrame(config_table_rows(cfg)), use_container_width=True)
    st.stop()
elif settings_choice == "User Management":
    st.subheader("User Management")
    st.write("This is a solo university project — there is one user and no user accounts, roles, or permissions to manage.")
    st.dataframe(pd.DataFrame([{"User": "Youssef Osama", "Role": "Student (solo project)", "Access": "Full project"}]), use_container_width=True)
    st.stop()
elif settings_choice == "My Profile":
    st.subheader("My Profile")
    st.write("**Youssef Osama** — solo student, SOC Alert Handling and Resource Optimization Using Discrete-Event Simulation (Python + SimPy + Streamlit).")
    st.write(f"Current run: {cfg.analysts} analysts, {cfg.policy.value}, {cfg.arrival_rate:.1f} alerts/hour, seed {int(seed)}.")
    st.stop()

# --- Escalated Alerts page ----------------------------------------------------
if page == "Escalated Alerts":
    st.subheader("Escalated Alerts")
    esc = df_full[df_full["escalated"]]
    st.write(f"**{len(esc)}** escalated alerts in the full run (queue waiting over {cfg.escalation_wait_min:.0f} min).")
    st.dataframe(esc, use_container_width=True)
    st.stop()

# --- Incidents page -----------------------------------------------------------
if page == "Incidents":
    st.subheader("Incidents")
    st.write(f"**{len(idf_full)}** incidents in the full run (one incident per raw alert when correlation is off; fewer when correlation merges alerts).")
    st.dataframe(idf_full, use_container_width=True)
    st.stop()

# --- Dashboard page: Intrux KPI cards ----------------------------------------
sev_counts = count_by_severity(df)
verdicts = count_by_verdict(df)
n_completed_inc = int(idf[idf["status"] == "completed"].shape[0]) if not idf.empty else 0
esc_count = int(df["escalated"].sum()) if not df.empty else 0
esc_rate = (esc_count / n_completed_inc) if n_completed_inc else 0.0
merged_count = int(len(df) - len(idf))
pending_count = int((df["status"] != "completed").sum()) if not df.empty else 0

def _kpi(col, label, value, series, colour):
    col.metric(label, value, delta=half_delta([float(v) for v in series]))
    col.plotly_chart(sparkline_chart([float(v) for v in series], colour), use_container_width=True, key=f"spark_{label}")

# Row 1 — Total, Critical, High, Escalation Rate.
c1, c2, c3, c4 = st.columns(4)
_kpi(c1, "Total Alerts", f"{len(df)}", bins["total"].tolist() if not bins.empty else [0], "#7dd3fc")
_kpi(c2, "Critical Severity", f"{sev_counts['Critical']}", bins["critical"].tolist() if not bins.empty else [0], "#e5484d")
_kpi(c3, "High Severity", f"{sev_counts['High']}", bins["high"].tolist() if not bins.empty else [0], "#f76b15")
_kpi(c4, "Escalation Rate", f"{esc_rate:.1%}", bins["escalated"].tolist() if not bins.empty else [0], "#c084fc")
# Row 2 — Escalated, Correlated (merged), Benign (FP), Pending.
c1, c2, c3, c4 = st.columns(4)
_kpi(c1, "Escalated Alerts", f"{esc_count}", bins["escalated"].tolist() if not bins.empty else [0], "#e5484d")
_kpi(c2, "Correlated Alerts", f"{merged_count}", merged_series, "#f5d90a")
_kpi(c3, "Benign Activity", f"{verdicts['FP']}", bins["fp"].tolist() if not bins.empty else [0], "#3e63dd")
_kpi(c4, "Pending Alerts", f"{pending_count}", bins["pending"].tolist() if not bins.empty else [0], "#9aa3b8")
st.caption(
    "Cards show the selected Time Range; deltas compare the 2nd half of that range with the 1st half. "
    "“Correlated Alerts” is this simulation's honest stand-in for the screenshot's “Duplicate Alerts” "
    "(raw alerts merged into incidents — 0 when correlation is off). “Pending Alerts” stands in for "
    "“Other Dispositions”. The screenshot's numbers (490 alerts, Jun 9–11, auth-gateway-01) are example "
    "data and are not used here; sources here are SIEM, Firewall, IDS/IPS and EDR, and time is in simulation minutes."
)

# Row 3 — the three Intrux charts, side by side.
c1, c2, c3 = st.columns(3)
c1.plotly_chart(alerts_by_severity_over_time_chart(df), use_container_width=True, key="alerts_by_severity_time")
c2.plotly_chart(escalations_vs_total_chart(df), use_container_width=True, key="escalations_vs_total")
c3.plotly_chart(top_sources_chart(df), use_container_width=True, key="top_sources")

# Performance summary (full run, kept from the original Overview).
st.subheader("Performance summary — full run")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Mean queue waiting", f"{m['mean_queue_waiting']:.1f} min")
c2.metric("Mean response", f"{m['mean_response_time']:.1f} min")
c3.metric("Utilisation (to end time)", f"{m['utilization']:.1%}")
c4.metric("SLA violations", f"{m['sla_violations']} ({m['sla_violation_rate']:.1%})")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Critical waiting (mean)", f"{m['mean_queue_waiting_critical']:.1f} min")
c2.metric("Critical waiting (p95)", f"{m['p95_queue_waiting_critical']:.1f} min")
c3.metric("Throughput", f"{m['throughput_raw']:.1f} / hour")
c4.metric("FP busy share", f"{m['fp_busy_share']:.1%}")
st.write("**Definitions:** queue waiting = service start − queue submission (minutes); response = completion − arrival (minutes); utilisation = busy analyst-minutes / available analyst-minutes. Utilisation over the horizon is "
         f"{m['utilization_horizon']:.1%}. Escalation rate = escalated incidents / completed incidents.")
st.download_button("Download alert log (CSV)", df_full.to_csv(index=False), "alerts.csv", "text/csv", key="dl_alerts")
st.download_button("Download metrics (CSV)", pd.DataFrame([m]).to_csv(index=False), "metrics.csv", "text/csv", key="dl_metrics")

# --- Detailed analysis: the 7 Phase E tabs -----------------------------------
st.subheader("Detailed analysis")
tab_over, tab_config, tab_queue, tab_sev, tab_surge, tab_corr, tab_exp = st.tabs(
    ["Overview", "System Configuration", "Queue Performance", "Severity Analysis",
     "Surge Analysis", "Correlation Analysis", "Experiments & Optimization"]
)

with tab_over:
    st.write(f"Policy **{cfg.policy.value}**, analysts **{cfg.analysts}**, arrival rate **{cfg.arrival_rate:.1f}/hour**, duration **{cfg.duration_hours:.0f} h**, seed **{int(seed)}**. End time {m['end_time']:.1f} min (horizon + drain). All numbers below are from this simulation run — no example data.")
    st.write(f"Total alerts **{m['n_raw']}**, incidents **{m['n_incidents']}**, escalations **{m['escalations']}**, pending **{m['n_pending_raw']}**.")

with tab_config:
    st.subheader("System Configuration")
    st.write("These are the parameters of the run shown in the other tabs. All values are synthetic academic assumptions.")
    st.dataframe(pd.DataFrame(config_table_rows(cfg)), use_container_width=True)
    st.subheader("Severity, FP, service, and SLA")
    st.dataframe(severity_table(cfg), use_container_width=True)
    st.subheader("SLA thresholds")
    st.dataframe(sla_table(cfg), use_container_width=True)
    st.write("SLA is measured on analyst-queue waiting, not on total waiting including correlation delay (Phase 1 §10.4).")
    st.write(f"FP mean service is exactly half the TP mean per severity: {cfg.fp_service_is_half()}. "
             f"Theoretical utilisation ρ = {rho:.3f}. Stable if ρ < 1.")

with tab_queue:
    st.subheader("Queue Performance")
    st.plotly_chart(queue_length_chart(result.queue_series), use_container_width=True, key="queue_length_main")
    st.write(f"Mean queue length **{m['mean_queue_length']:.2f}** incidents, maximum **{m['max_queue_length']}** incidents. "
             f"Mean queue waiting **{m['mean_queue_waiting']:.1f} min**, mean total waiting (queue + correlation delay) **{m['mean_total_waiting']:.1f} min**.")
    st.plotly_chart(waiting_by_severity_chart(waiting_by_severity_frame(m)), use_container_width=True, key="waiting_by_severity")
    st.dataframe(waiting_by_severity_frame(m), use_container_width=True)

with tab_sev:
    st.subheader("Severity Analysis")
    st.plotly_chart(severity_distribution_chart(df_full), use_container_width=True, key="severity_distribution")
    st.plotly_chart(arrivals_over_time_chart(df_full), use_container_width=True, key="arrivals_over_time")
    st.dataframe(waiting_by_severity_frame(m), use_container_width=True)
    st.write(f"FP busy share: **{m['fp_busy_share']:.1%}** of analyst busy time was spent on false-positive incidents. "
             f"Overall FP rate in this run: {cfg.overall_fp_rate():.1%} (expected, from the config).")
    st.dataframe(df_full.head(200), use_container_width=True)

with tab_surge:
    st.subheader("Surge Analysis")
    st.write("Baseline (no surge) versus surge (2.5×, 120–180 min, surge severity mix), same seeds, few replications for speed in the dashboard. Final results use 30 replications — see `experiments/results/`.")
    if st.button("Compare baseline vs surge"):
        n = int(replications)
        cfg_base = cfg.copy_with(surge_enabled=False, correlation_enabled=False)
        cfg_surge = scenario_config(cfg, "B")
        res_base = run_scenario(cfg_base, n_replications=n, base_seed=int(seed))
        res_surge = run_scenario(cfg_surge, n_replications=n, base_seed=int(seed))
        sum_base = summarize_results(res_base)
        sum_surge = summarize_results(res_surge)
        st.write("**Baseline (no surge)**")
        st.dataframe(sum_base, use_container_width=True)
        st.write("**Surge**")
        st.dataframe(sum_surge, use_container_width=True)
        st.session_state["surge_base"] = sum_base
        st.session_state["surge_surge"] = sum_surge
    # Single-run queue chart for the current config, so the tab is never empty.
    # Key must differ from the Queue Performance tab: the same chart is drawn
    # twice, and newer Streamlit versions reject duplicate auto-generated IDs.
    st.plotly_chart(queue_length_chart(result.queue_series), use_container_width=True, key="queue_length_surge")
    st.write(f"Current run: surge enabled = {cfg.surge_enabled}, multiplier {cfg.surge_multiplier:.1f}×, "
             f"start {cfg.surge_start_min:.0f} min, duration {cfg.surge_duration_min:.0f} min, max queue {m['max_queue_length']}.")

with tab_corr:
    st.subheader("Correlation Analysis")
    st.write("Correlation off versus on (window 10 min, +2 min per child), same seeds. Correlation reduces the number of incidents in the analyst queue, but adds a correlation delay before submission — queue waiting and total waiting move in opposite directions.")
    if st.button("Compare correlation off vs on"):
        n = int(replications)
        cfg_off = cfg.copy_with(correlation_enabled=False)
        cfg_on = cfg.copy_with(correlation_enabled=True, correlation_window_min=10.0)
        res_off = run_scenario(cfg_off, n_replications=n, base_seed=int(seed))
        res_on = run_scenario(cfg_on, n_replications=n, base_seed=int(seed))
        st.write("**Correlation off**")
        st.dataframe(summarize_results(res_off), use_container_width=True)
        st.write("**Correlation on**")
        st.dataframe(summarize_results(res_on), use_container_width=True)
    st.write(f"Current run: correlation enabled = {cfg.correlation_enabled}, correlation ratio (incidents / raw alerts) **{m['correlation_ratio']:.3f}**, "
             f"mean correlation delay **{m['mean_correlation_delay']:.1f} min**, mean queue waiting **{m['mean_queue_waiting']:.1f} min**, "
             f"mean total waiting **{m['mean_total_waiting']:.1f} min**, mean response **{m['mean_response_time']:.1f} min**.")

with tab_exp:
    st.subheader("Experiments & Optimization")
    st.write("Cost model (synthetic $): salary = analysts × $30 × hours, plus $200 per SLA violation. Feasible means Critical waiting ≤ 15 min, SLA rate ≤ 5%, utilisation ≤ 85%, pending ≤ 2. The result is the best feasible configuration **among the tested alternatives**, not a proven global optimum.")
    if st.button("Compare staffing 1–5"):
        df_cmp = run_staffing_experiment(cfg, n_replications=int(replications), base_seed=int(seed))
        st.dataframe(df_cmp, use_container_width=True)
        st.session_state["comparison"] = df_cmp
    if st.button("Compare FIFO vs Priority (paired seeds)"):
        df_pol = run_policy_comparison(cfg, n_replications=int(replications), base_seed=int(seed))
        st.dataframe(df_pol, use_container_width=True)
        st.session_state["policy_comparison"] = df_pol
    if st.button("Run optimisation (1–5 analysts × FIFO/Priority)"):
        df_opt = evaluate_configurations(cfg, n_replications=int(replications), base_seed=int(seed))
        st.dataframe(df_opt, use_container_width=True)
        feasible = df_opt[df_opt["feasible"]]
        if not feasible.empty:
            best = feasible.iloc[0]
            st.success(f"Cheapest feasible: **{int(best['analysts'])} analysts, {best['policy']}** — mean total cost ${best['mean_total_cost']:.0f}.")
        else:
            st.warning("No feasible configuration among those tested.")
        st.session_state["optimization"] = df_opt
    if "comparison" in st.session_state:
        st.download_button("Download staffing comparison (CSV)", st.session_state["comparison"].to_csv(index=False), "staffing_comparison.csv", "text/csv")
    if "optimization" in st.session_state:
        st.download_button("Download optimisation (CSV)", st.session_state["optimization"].to_csv(index=False), "optimization.csv", "text/csv")
