# SOC Dashboard — Website version (no PowerShell, no Streamlit)

This is the same dashboard as the Streamlit app, as a single website file:
`soc-dashboard.html`. Just open it in a browser — nothing to install, nothing to run.

## How it is connected to the project code

- The **Experiments & Optimization** section uses the real Python/SimPy
  30-replication results from `experiments/results/` (base seed 1000):
  baseline waiting 8.07 min, surge 42.33 min, cheapest feasible
  2 analysts + Priority at $513. Those numbers are baked into the page.
- The **live run** in the browser now uses the same approved parameters as
  `config/base.yaml` and `src/config.py`: 9 alerts/hour, 2 analysts, FIFO,
  correlation **off** by default, lognormal service σ = 0.6 with TP means
  Critical 25 / High 18 / Medium 12 / Low 7 min and FP = ½ TP, FP
  probabilities Critical 0.15 / High 0.30 / Medium 0.50 / Low 0.65, sources
  SIEM 0.40 / Firewall 0.25 / IDS/IPS 0.20 / EDR 0.15, surge 2.5× at
  120–180 min with the surge severity mix, SLA 15/60/240/480 min,
  escalation = Critical TP or queue waiting > 60 min, 240-min drain.
  It is still a single replication, so its numbers differ from the
  30-replication Python results — use the Experiments section for
  discussion numbers.
- The Python code itself is unchanged in `src/`, `dashboard/app.py`
  (Streamlit version) and `tests/` (73 tests passed).

## Known limitations

- The live browser run is a **single replication**; the Python results
  are 30 replications. Do not quote single-run numbers as findings.
- The browser uses JavaScript random numbers, not NumPy, so the same
  seed does **not** reproduce the same Python run — only the same
  distributions and rules.
- Service time is drawn at service start in the Python engine, so
  FIFO-vs-Priority pairing is approximate common random numbers, not
  exact (see task 7 note in the project brief — not done here).
- Correlated incidents take the root alert's TP/FP verdict.
- All parameters are synthetic academic assumptions, not real SOC data.

## Run it from VS Code

Option 1 — double-click (easiest):
1. Open the `soc-simulation` folder in VS Code.
2. In the Explorer, double-click `soc-dashboard.html`.
   It opens in your browser. Done.

Option 2 — Live Server (recommended for the best view):
1. In VS Code, install the "Live Server" extension (once).
2. Right-click `soc-dashboard.html` → **Open with Live Server**.
   It opens at `http://127.0.0.1:5500/soc-dashboard.html`.

No terminal, no PowerShell, no `streamlit run` is needed for this file.
If you change the Python experiments, re-run them and update the
Experiments table in the page, or ask Muse to regenerate this file.

## The Streamlit version still works too

If you want the Python dashboard instead:
`python -m streamlit run dashboard/app.py`
