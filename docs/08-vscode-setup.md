# Running the SOC project in VS Code

Youssef asked for this on 2026-12-07: the dashboard should look like the
Intrux screenshot he sent, and he will run it in VS Code (not from
PowerShell alone).

## 1. Open the project in VS Code

1. Extract the project ZIP (for example `SOC_Simulation_Project.zip`).
2. In VS Code: **File → Open Folder** → choose the `soc-simulation` folder.
3. Install the **Python** extension by Microsoft if VS Code asks for it
   (Extensions on the left → search `Python` → Install).

## 2. Pick the Python interpreter (the virtual environment)

The project already ships a ready-made VS Code setup in `.vscode/`:

- `.vscode/settings.json` points VS Code at
  `.venv\Scripts\python.exe` (the virtual environment inside the project).
- `.vscode/launch.json` adds two Run options (press **F5** and pick one):
  - **Streamlit: SOC Dashboard** — starts the dashboard.
  - **Python: Run tests** — runs the test suite.

If VS Code still asks which interpreter to use:

1. Press **Ctrl+Shift+P** → **Python: Select Interpreter**.
2. Choose the one ending in `soc-simulation\.venv\Scripts\python.exe`.

If you extracted a fresh copy and there is no `.venv` folder yet, create
it first in the VS Code terminal (**Terminal → New Terminal**, `` Ctrl+` ``):

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Run the dashboard

Press **F5** → **Streamlit: SOC Dashboard**, or type in the VS Code
terminal:

```powershell
python -m streamlit run dashboard/app.py
```

Your browser opens at `http://localhost:8501` with the Intrux-style
dashboard: sidebar navigation, Time Range + Refresh at the top, 8 KPI
cards with sparklines, and the three charts (Alerts by Severity,
Escalations vs Total Alerts, Top Sources).

Use `python -m streamlit ...`, not just `streamlit ...`. On your PC the
plain `streamlit` command was not found (PATH warning); `python -m`
works because it uses the Python you already installed the libraries
with.

## 4. Run the tests

Press **F5** → **Python: Run tests**, or in the terminal:

```powershell
python -m pytest -q
```

You should see **73 passed**.

## 5. What the dashboard shows (and what it does not)

The layout follows the Intrux screenshot Youssef sent, but the numbers
are from this simulation, not from the screenshot:

| Screenshot card | This dashboard | Why |
|---|---|---|
| Total Alerts 490 | Total alerts in the run (baseline: 74) | Real run, seed 1000 |
| Critical / High | Counts from the run | Real run |
| Escalation Rate | Escalated / completed incidents | Real run |
| Duplicate Alerts | **Correlated Alerts** (raw alerts − incidents) | The simulation has no duplicate-alert concept; correlation merging is the honest equivalent. 0 when correlation is off. |
| Benign Activity | False Positives | Real run |
| Other Dispositions | **Pending Alerts** | Alerts not finished when the run ended (0 in the stable baseline) |
| Top 5 Sources | Top Sources (4 bars) | Sources here are SIEM, Firewall, IDS/IPS, EDR — not auth-gateway-01 etc. |
| Jun 9–11 | Simulation minutes (0–480) | The run covers 8 simulated hours, not calendar days |

Deltas under each card compare the 2nd half of the selected Time Range
with the 1st half of the same run — no outside data is used.

## 6. Troubleshooting

- **`streamlit` is not recognized** → use `python -m streamlit run dashboard/app.py`.
- **Port 8501 already in use** (an old run is still open) → stop it with
  `Ctrl+C` in the terminal, or run on another port:
  `python -m streamlit run dashboard/app.py --server.port 8502`.
- **`StreamlitDuplicateElementId`** → fixed in this version: every chart
  has its own unique `key` in `dashboard/app.py`. If you see it again,
  tell Muse the exact line number.
- **Dashboard opens but shows an error page** → copy the last lines of
  the terminal and send them to Muse; do not edit `app.py` to guess.
