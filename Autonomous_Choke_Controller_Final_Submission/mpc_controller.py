import numpy as np
from scipy.optimize import minimize

class AutonomousChokeMPC:
    """
    Model Predictive Controller for Autonomous Production Choke Control.
    Enforces choke position bounds [0-100%], ramp rate limits (+/- 5%/hr),
    and active safe operating pressure envelope constraints (WHP, FLP, BHP).
    """
    def __init__(self, Hp=5, Hc=3, max_ramp=5.0):
        self.Hp = Hp  # Prediction horizon (hours)
        self.Hc = Hc  # Control horizon (hours)
        self.max_ramp = max_ramp  # Maximum choke move per hour (%)

        # Internal control model parameters (identified from open-loop step test)
        self.K_Q = 1.84
        self.C_Q = 38.5
        self.tau_Q = 4.0

        self.K_WHP = -1.45
        self.C_WHP = 312.0
        self.tau_WHP = 4.5

        self.K_FLP = -0.96
        self.C_FLP = 217.0
        self.tau_FLP = 3.5

        self.K_BHP = -6.88
        self.C_BHP = 3345.0
        self.tau_BHP = 5.0

        # Safe Operating Envelope Limits
        self.limits = {
            'WHP_min': 215.0,
            'FLP_min': 150.0,
            'BHP_min': 2850.0,
            'u_min': 0.0,
            'u_max': 100.0
        }

    def predict_trajectory(self, u_curr, Q_curr, WHP_curr, FLP_curr, BHP_curr, delta_u_seq):
        """
        Predicts future states over prediction horizon Hp given a sequence of choke moves delta_u_seq.
        """
        Q_pred = np.zeros(self.Hp)
        WHP_pred = np.zeros(self.Hp)
        FLP_pred = np.zeros(self.Hp)
        BHP_pred = np.zeros(self.Hp)

        u_sim = u_curr
        Q_sim = Q_curr
        WHP_sim = WHP_curr
        FLP_sim = FLP_curr
        BHP_sim = BHP_curr

        dt = 1.0
        alpha_Q = dt / (self.tau_Q + dt)
        alpha_WHP = dt / (self.tau_WHP + dt)
        alpha_FLP = dt / (self.tau_FLP + dt)
        alpha_BHP = dt / (self.tau_BHP + dt)

        for k in range(self.Hp):
            # Apply choke move up to control horizon Hc, then hold choke position constant
            du = delta_u_seq[k] if k < len(delta_u_seq) else 0.0
            u_sim = np.clip(u_sim + du, self.limits['u_min'], self.limits['u_max'])

            # Compute steady-state targets for given choke position
            target_Q = self.C_Q + self.K_Q * u_sim
            target_WHP = self.C_WHP + self.K_WHP * u_sim
            target_FLP = self.C_FLP + self.K_FLP * u_sim
            target_BHP = self.C_BHP + self.K_BHP * u_sim

            # Discrete dynamic state updates
            Q_sim += alpha_Q * (target_Q - Q_sim)
            WHP_sim += alpha_WHP * (target_WHP - WHP_sim)
            FLP_sim += alpha_FLP * (target_FLP - FLP_sim)
            BHP_sim += alpha_BHP * (target_BHP - BHP_sim)

            Q_pred[k] = Q_sim
            WHP_pred[k] = WHP_sim
            FLP_pred[k] = FLP_sim
            BHP_pred[k] = BHP_sim

        return Q_pred, WHP_pred, FLP_pred, BHP_pred

    def compute_cost(self, delta_u_seq, u_curr, Q_curr, WHP_curr, FLP_curr, BHP_curr, Q_target):
        """
        Evaluates objective cost function including target tracking and hard constraint penalties.
        """
        Q_pred, WHP_pred, FLP_pred, BHP_pred = self.predict_trajectory(
            u_curr, Q_curr, WHP_curr, FLP_curr, BHP_curr, delta_u_seq
        )

        # 1. Production Target Tracking Cost
        w_track = 1.0
        cost_track = w_track * np.sum((Q_pred - Q_target) ** 2)

        # 2. Control Move Smoothness Penalty
        w_move = 0.5
        cost_move = w_move * np.sum(np.array(delta_u_seq) ** 2)

        # 3. Active Safety Pressure Envelope Violations (Hard quadratic penalty)
        w_penalty = 1e6
        viol_WHP = np.sum(np.maximum(0.0, self.limits['WHP_min'] - WHP_pred) ** 2)
        viol_FLP = np.sum(np.maximum(0.0, self.limits['FLP_min'] - FLP_pred) ** 2)
        viol_BHP = np.sum(np.maximum(0.0, self.limits['BHP_min'] - BHP_pred) ** 2)

        cost_safety = w_penalty * (viol_WHP + viol_FLP + viol_BHP)

        return cost_track + cost_move + cost_safety

    def compute_control(self, u_curr, Q_curr, WHP_curr, FLP_curr, BHP_curr, Q_target):
        """
        Determines optimal choke move (delta_u) for the current control interval using candidate optimization.
        """
        # Discrete Candidate Move Grid search (Brute-force optimization as permitted by problem statement)
        candidate_moves = np.linspace(-self.max_ramp, self.max_ramp, 21) # [-5.0, -4.5, ..., +5.0]
        
        best_cost = float('inf')
        best_du = 0.0

        for du1 in candidate_moves:
            # Check physical choke boundaries
            if not (0.0 <= u_curr + du1 <= 100.0):
                continue
                
            for du2 in candidate_moves:
                if not (0.0 <= u_curr + du1 + du2 <= 100.0):
                    continue
                
                delta_u_seq = [du1, du2, 0.0]
                cost = self.compute_cost(
                    delta_u_seq, u_curr, Q_curr, WHP_curr, FLP_curr, BHP_curr, Q_target
                )

                if cost < best_cost:
                    best_cost = cost
                    best_du = du1

        # Calculate final next choke position
        u_next = np.clip(u_curr + best_du, 0.0, 100.0)
        return u_next, best_du, best_cost

if __name__ == '__main__':
    mpc = AutonomousChokeMPC()
    u_next, du, cost = mpc.compute_control(u_curr=30.0, Q_curr=90.0, WHP_curr=268.0, FLP_curr=188.0, BHP_curr=3100.0, Q_target=120.0)
    print(f"Current Choke: 30.0% -> Next Choke: {u_next:.2f}% (move: {du:+.2f}%), Cost: {cost:.2f}")
