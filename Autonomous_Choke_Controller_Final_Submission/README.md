# Autonomous Production Choke Controller

An interactive Model Predictive Control (MPC) prototype for a single naturally flowing oil well. The controller automatically selects a safe production-choke position to track an oil-rate target while monitoring wellhead pressure (WHP), flowline pressure (FLP), bottom-hole pressure (BHP), and a maximum choke ramp rate.

## Live demo

Open **`standalone_dashboard.html`** in Chrome or Microsoft Edge.

The dashboard shows:

- The current choke opening and real-time oil-flow value.
- A separate **oil rate + choke opening** chart.
- A separate **pressure safety** chart for WHP, FLP, and BHP.
- Scenario buttons, a manual target slider, pause/resume, and reset controls.

### Demonstration scenarios

| Scenario | What it demonstrates |
|---|---|
| A — Startup to Target | The controller gradually moves the well to a 120 bbl/hr target. |
| B — Target Tracking | The target changes from 100 to 150 to 130 bbl/hr during operation. |
| C — Infeasible Target | A 220 bbl/hr request is unsafe, so the controller caps production at the highest safe rate. |

## How the controller works

At every one-hour control interval, the MPC:

1. Reads the current oil flow, WHP, FLP, BHP, and choke opening.
2. Predicts future well behaviour for permitted choke movements.
3. Rejects a movement if it would violate a pressure limit.
4. Limits each choke adjustment to **±5% per hour**.
5. Chooses the safe movement that best tracks the requested oil-rate target.

If the target is not safely achievable, the controller settles at the maximum safe production rate rather than forcing unsafe well conditions.

## Safety envelope

| Variable | Constraint |
|---|---|
| Production choke | 0–100% |
| Choke ramp rate | Maximum ±5% per hour |
| WHP | Minimum 215 psi |
| FLP | Minimum 150 psi |
| BHP | Minimum 2850 psi |

## Run the Python simulation

### Requirements

- Python 3.10 or later

Install packages:

```powershell
python -m pip install numpy pandas matplotlib scipy
```

Run all three scenarios:

```powershell
python run_scenarios.py
```

The command writes performance charts and result CSV files to the `deliverables/` folder.

## Project files

```text
standalone_dashboard.html                 Interactive browser-based live demo
mpc_controller.py                         Constrained MPC decision logic
simulator.py                              Simplified naturally flowing well simulator
run_scenarios.py                          Runs and plots all assessment scenarios
step_test.py                              Open-loop choke step-test analysis
Autonomous_Production_Choke_Control.ipynb Notebook walkthrough
deliverables/                             Generated plots and scenario result files
web_app/                                  Supporting web-app source files
Autonomous_Choke_Control_Presentation.*   Submission presentation
```

## Important limitation

This is a simulation prototype developed from supplied/synthetic process behaviour. It is not for direct field use. A production deployment would require a validated well model, approved operating limits, independent safety systems, and operator authorization.
