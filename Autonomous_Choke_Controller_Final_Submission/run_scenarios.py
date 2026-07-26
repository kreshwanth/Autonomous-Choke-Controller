import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os
from simulator import OilWellSimulator
from mpc_controller import AutonomousChokeMPC

def run_simulation(scenario_name, initial_u, target_schedule, total_steps, output_dir="deliverables"):
    os.makedirs(output_dir, exist_ok=True)
    sim = OilWellSimulator(initial_choke=initial_u, seed=42)
    mpc = AutonomousChokeMPC(Hp=5, Hc=3, max_ramp=5.0)

    history = {
        'Time_hr': [],
        'Target_Q': [],
        'Q': [],
        'WHP': [],
        'FLP': [],
        'BHP': [],
        'Choke': [],
        'Delta_Choke': [],
        'WHP_min': [],
        'FLP_min': [],
        'BHP_min': []
    }

    print(f"\n================ Running {scenario_name} ================")
    
    # State variables
    u_curr = initial_u
    Q_curr, WHP_curr, FLP_curr, BHP_curr = sim.Q, sim.WHP, sim.FLP, sim.BHP

    for t in range(total_steps):
        # Determine target Q at current time step
        Q_target = target_schedule(t)

        # Compute optimal choke control action
        u_next, du, cost = mpc.compute_control(
            u_curr=u_curr,
            Q_curr=Q_curr,
            WHP_curr=WHP_curr,
            FLP_curr=FLP_curr,
            BHP_curr=BHP_curr,
            Q_target=Q_target
        )

        # Step simulator
        Q_next, WHP_next, FLP_next, BHP_next = sim.step(u_next, add_noise=True)

        # Record metrics
        history['Time_hr'].append(t)
        history['Target_Q'].append(Q_target)
        history['Q'].append(Q_next)
        history['WHP'].append(WHP_next)
        history['FLP'].append(FLP_next)
        history['BHP'].append(BHP_next)
        history['Choke'].append(u_next)
        history['Delta_Choke'].append(du)
        history['WHP_min'].append(mpc.limits['WHP_min'])
        history['FLP_min'].append(mpc.limits['FLP_min'])
        history['BHP_min'].append(mpc.limits['BHP_min'])

        # Update state
        u_curr = u_next
        Q_curr, WHP_curr, FLP_curr, BHP_curr = Q_next, WHP_next, FLP_next, BHP_next

    df_res = pd.DataFrame(history)

    # Plot Multi-panel Scenario Trends
    fig, axes = plt.subplots(4, 1, figsize=(12, 11), sharex=True)
    fig.suptitle(f"Autonomous Choke Control Performance - {scenario_name}", fontsize=14, fontweight='bold')

    # Plot 1: Flow Rate Tracking
    axes[0].plot(df_res['Time_hr'], df_res['Target_Q'], 'r--', linewidth=2.5, label='Target Oil Rate Q_target (bbl/hr)')
    axes[0].plot(df_res['Time_hr'], df_res['Q'], 'b-', linewidth=2, label='Actual Oil Rate Q (bbl/hr)')
    axes[0].set_ylabel('Oil Rate (bbl/hr)', fontweight='bold')
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].legend(loc='upper left')
    axes[0].set_title("Oil Production Target Tracking")

    # Plot 2: Wellhead & Flowline Pressures with Constraints
    axes[1].plot(df_res['Time_hr'], df_res['WHP'], 'g-', linewidth=2, label='Wellhead Pressure WHP (psi)')
    axes[1].axhline(mpc.limits['WHP_min'], color='g', linestyle=':', linewidth=2, label='Min Safe WHP Limit (215 psi)')
    axes[1].plot(df_res['Time_hr'], df_res['FLP'], 'm-', linewidth=2, label='Flowline Pressure FLP (psi)')
    axes[1].axhline(mpc.limits['FLP_min'], color='m', linestyle=':', linewidth=2, label='Min Safe FLP Limit (150 psi)')
    axes[1].set_ylabel('Pressure (psi)', fontweight='bold')
    axes[1].grid(True, linestyle='--', alpha=0.6)
    axes[1].legend(loc='upper right')
    axes[1].set_title("Surface Pressures & Safety Operating Limits")

    # Plot 3: Bottom Hole Pressure with Constraint
    axes[2].plot(df_res['Time_hr'], df_res['BHP'], 'c-', linewidth=2, label='Bottom Hole Pressure BHP (psi)')
    axes[2].axhline(mpc.limits['BHP_min'], color='c', linestyle=':', linewidth=2, label='Min Safe BHP Limit (2850 psi)')
    axes[2].set_ylabel('BHP (psi)', fontweight='bold')
    axes[2].grid(True, linestyle='--', alpha=0.6)
    axes[2].legend(loc='upper right')
    axes[2].set_title("Reservoir Drawdown (Bottom Hole Pressure)")

    # Plot 4: Choke Position & Ramp Rate
    axes[3].plot(df_res['Time_hr'], df_res['Choke'], 'k-', linewidth=2, label='Choke Position u (%)')
    axes[3].set_ylabel('Choke Position (%)', fontweight='bold')
    axes[3].set_xlabel('Time (hours)', fontweight='bold')
    axes[3].grid(True, linestyle='--', alpha=0.6)
    axes[3].legend(loc='upper left')
    axes[3].set_title("Manipulated Variable (Production Choke Opening)")

    plt.tight_layout()
    file_slug = scenario_name.lower().replace(" ", "_").replace("-", "_")
    plot_file = os.path.join(output_dir, f"{file_slug}_performance.png")
    csv_file = os.path.join(output_dir, f"{file_slug}_results.csv")
    
    plt.savefig(plot_file, dpi=300)
    plt.close()
    df_res.to_csv(csv_file, index=False)

    print(f"Results saved: {csv_file}")
    print(f"Plot saved: {plot_file}")

    return df_res

def run_all_scenarios():
    output_dir = "deliverables"

    # Scenario A: Startup to Target (Target = 120 bbl/hr)
    sched_a = lambda t: 120.0
    df_a = run_simulation("Scenario A - Startup to Target", initial_u=0.0, target_schedule=sched_a, total_steps=40, output_dir=output_dir)

    # Scenario B: Target Tracking (100 -> 150 -> 130 bbl/hr)
    def sched_b(t):
        if t < 25:
            return 100.0
        elif t < 55:
            return 150.0
        else:
            return 130.0
    df_b = run_simulation("Scenario B - Target Tracking", initial_u=33.5, target_schedule=sched_b, total_steps=80, output_dir=output_dir)

    # Scenario C: Infeasible Target (Request 220 bbl/hr -> Controller must cap flow safely)
    def sched_c(t):
        return 120.0 if t < 15 else 220.0
    df_c = run_simulation("Scenario C - Infeasible Target", initial_u=44.0, target_schedule=sched_c, total_steps=60, output_dir=output_dir)

    print("\nAll 3 Scenarios completed successfully!")

if __name__ == '__main__':
    run_all_scenarios()
