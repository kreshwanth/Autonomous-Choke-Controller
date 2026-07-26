import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def analyze_step_test(csv_path="Autonomous_Choke_Control_Simulated_Dataset.csv", output_dir="deliverables"):
    os.makedirs(output_dir, exist_ok=True)
    df = pd.read_csv(csv_path)

    print("=== Open-Loop Step-Test Data Summary ===")
    print(f"Total time steps: {len(df)} hours")
    print(df.head())

    # Detect step changes in Choke_pct
    df['Choke_diff'] = df['Choke_pct'].diff().fillna(0)
    step_indices = df[df['Choke_diff'] != 0].index.tolist()
    
    print("\nDetected Choke Step Changes at time steps:")
    for idx in step_indices:
        prev_u = df.loc[idx-1, 'Choke_pct'] if idx > 0 else df.loc[idx, 'Choke_pct']
        curr_u = df.loc[idx, 'Choke_pct']
        t = df.loc[idx, 'Time_hr']
        print(f"  Time = {t} hr (Step {idx}): Choke changed from {prev_u}% to {curr_u}%")

    # Fit Linear Dynamic & Steady-State Gain Models
    # State equation: y_k = alpha * y_{k-1} + (1 - alpha) * (K * u_k + C)
    # Or linear regression for steady state: y_ss = K * u + C
    
    # Extract steady state points (last 5 steps before each step change)
    ss_points = []
    change_points = step_indices + [len(df)]
    for i in range(len(change_points)-1):
        end_idx = change_points[i+1] - 1
        ss_slice = df.iloc[max(0, end_idx-4):end_idx+1]
        ss_points.append(ss_slice.mean(numeric_only=True))
    
    ss_df = pd.DataFrame(ss_points)
    print("\n=== Identified Steady-State Relationships ===")
    
    models = {}
    for var in ['OilRate_bbl_hr', 'WHP_psi', 'FLP_psi', 'BHP_psi']:
        slope, intercept = np.polyfit(ss_df['Choke_pct'], ss_df[var], 1)
        models[var] = {'Gain_K': slope, 'Intercept_C': intercept}
        print(f"  {var}: Gain K = {slope:+.4f}, Intercept = {intercept:+.2f}")

    # Plot Open Loop Step Response
    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    fig.suptitle("Open-Loop Step-Test Response (Dataset Analysis)", fontsize=14, fontweight='bold')

    axes[0].plot(df['Time_hr'], df['Choke_pct'], 'b-', linewidth=2, label='Choke Position (%)')
    axes[0].set_ylabel('Choke (%)')
    axes[0].grid(True, linestyle='--', alpha=0.6)
    axes[0].legend(loc='upper right')

    axes[1].plot(df['Time_hr'], df['OilRate_bbl_hr'], 'g-', linewidth=2, label='Oil Flow Rate Q (bbl/hr)')
    axes[1].set_ylabel('Oil Flow (bbl/hr)')
    axes[1].grid(True, linestyle='--', alpha=0.6)
    axes[1].legend(loc='upper right')

    axes[2].plot(df['Time_hr'], df['WHP_psi'], 'r-', linewidth=2, label='Wellhead Pressure WHP (psi)')
    axes[2].plot(df['Time_hr'], df['FLP_psi'], 'm-', linewidth=2, label='Flowline Pressure FLP (psi)')
    axes[2].set_ylabel('Pressure (psi)')
    axes[2].grid(True, linestyle='--', alpha=0.6)
    axes[2].legend(loc='upper right')

    axes[3].plot(df['Time_hr'], df['BHP_psi'], 'c-', linewidth=2, label='Bottom Hole Pressure BHP (psi)')
    axes[3].set_ylabel('BHP (psi)')
    axes[3].set_xlabel('Time (hours)')
    axes[3].grid(True, linestyle='--', alpha=0.6)
    axes[3].legend(loc='upper right')

    plt.tight_layout()
    plot_path = os.path.join(output_dir, "open_loop_step_test.png")
    plt.savefig(plot_path, dpi=300)
    plt.close()
    print(f"\nStep-test plot saved to: {plot_path}")

    return models, df

if __name__ == '__main__':
    models, df = analyze_step_test()
