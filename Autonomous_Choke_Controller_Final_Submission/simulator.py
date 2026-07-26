import numpy as np
import pandas as pd

class OilWellSimulator:
    """
    Simulator representing a single naturally flowing oil well with a single production choke.
    Implements dynamic first-order process response with process noise grounded on empirical 
    oilfield data provided by Honeywell / HirePro.
    
    State Variables:
        u       : Choke opening (%) [0 - 100]
        Q       : Oil flow rate (bbl/hr)
        WHP     : Wellhead pressure (psi)
        FLP     : Flowline pressure (psi)
        BHP     : Bottom hole pressure (psi)
        WHT     : Wellhead temperature (deg F) [Informational]
        AP      : Annulus pressure (psi) [Informational]
    """
    def __init__(self, initial_choke=30.0, seed=42):
        np.random.seed(seed)
        self.u = float(initial_choke)
        
        # Calculate initial steady-state values
        self.Q_ss = self._calc_Q_ss(self.u)
        self.WHP_ss = self._calc_WHP_ss(self.u)
        self.FLP_ss = self._calc_FLP_ss(self.u)
        self.BHP_ss = self._calc_BHP_ss(self.u)
        
        # Dynamic states initialized to steady state
        self.Q = self.Q_ss
        self.WHP = self.WHP_ss
        self.FLP = self.FLP_ss
        self.BHP = self.BHP_ss
        
        # Time constants (in hours / steps)
        self.tau_Q = 4.0
        self.tau_WHP = 4.5
        self.tau_FLP = 3.5
        self.tau_BHP = 5.0

        # Safe Operating Limits (Constraints)
        self.limits = {
            'u_min': 0.0, 'u_max': 100.0,
            'max_ramp': 5.0,  # % per control interval (1 hr)
            'WHP_min': 215.0, 'WHP_max': 400.0,
            'FLP_min': 150.0, 'FLP_max': 250.0,
            'BHP_min': 2850.0, 'BHP_max': 3300.0
        }

    def _calc_Q_ss(self, u):
        # Steady state flow rate: ~93 bbl/hr at 30%, ~158 bbl/hr at 65%
        # Q_ss = 38.5 + 1.84 * u
        return 38.5 + 1.84 * u

    def _calc_WHP_ss(self, u):
        # WHP drops with choke: ~268 psi at 30%, ~217 psi at 65%
        # WHP_ss = 312.0 - 1.45 * u
        return 312.0 - 1.45 * u

    def _calc_FLP_ss(self, u):
        # FLP drops with choke opening: ~188 psi at 30%, ~154 psi at 65%
        # FLP_ss = 217.0 - 0.96 * u
        return 217.0 - 0.96 * u

    def _calc_BHP_ss(self, u):
        # BHP drops with drawdown: ~3135 psi at 30%, ~2890 psi at 65%
        # BHP_ss = 3345.0 - 6.88 * u
        return 3345.0 - 6.88 * u

    def reset(self, initial_choke=30.0):
        self.u = float(initial_choke)
        self.Q_ss = self._calc_Q_ss(self.u)
        self.WHP_ss = self._calc_WHP_ss(self.u)
        self.FLP_ss = self._calc_FLP_ss(self.u)
        self.BHP_ss = self._calc_BHP_ss(self.u)
        self.Q = self.Q_ss
        self.WHP = self.WHP_ss
        self.FLP = self.FLP_ss
        self.BHP = self.BHP_ss
        return self.get_state()

    def step(self, choke_position, add_noise=True):
        """
        Executes one control step (1 hour).
        choke_position: requested choke position (%)
        Returns: Q, WHP, FLP, BHP
        """
        # Clamp requested choke to physical bounds [0, 100]
        new_u = np.clip(choke_position, self.limits['u_min'], self.limits['u_max'])
        
        # Enforce ramp limit dynamically in simulator as safety backstop
        delta_u = np.clip(new_u - self.u, -self.limits['max_ramp'], self.limits['max_ramp'])
        self.u = self.u + delta_u

        # Target steady states
        target_Q = self._calc_Q_ss(self.u)
        target_WHP = self._calc_WHP_ss(self.u)
        target_FLP = self._calc_FLP_ss(self.u)
        target_BHP = self._calc_BHP_ss(self.u)

        # First order discrete lag response (dt = 1 hr)
        dt = 1.0
        alpha_Q = dt / (self.tau_Q + dt)
        alpha_WHP = dt / (self.tau_WHP + dt)
        alpha_FLP = dt / (self.tau_FLP + dt)
        alpha_BHP = dt / (self.tau_BHP + dt)

        self.Q += alpha_Q * (target_Q - self.Q)
        self.WHP += alpha_WHP * (target_WHP - self.WHP)
        self.FLP += alpha_FLP * (target_FLP - self.FLP)
        self.BHP += alpha_BHP * (target_BHP - self.BHP)

        # Process noise matching real well turbulence
        if add_noise:
            self.Q_obs = self.Q + np.random.normal(0, 0.45)
            self.WHP_obs = self.WHP + np.random.normal(0, 0.6)
            self.FLP_obs = self.FLP + np.random.normal(0, 0.4)
            self.BHP_obs = self.BHP + np.random.normal(0, 2.5)
        else:
            self.Q_obs, self.WHP_obs, self.FLP_obs, self.BHP_obs = self.Q, self.WHP, self.FLP, self.BHP

        # Informational variables (WHT, AP)
        self.WHT = 145.0 + 0.15 * self.u + np.random.normal(0, 0.2)
        self.AP = 450.0 - 0.05 * self.u + np.random.normal(0, 0.5)

        return self.Q_obs, self.WHP_obs, self.FLP_obs, self.BHP_obs

    def get_state(self):
        return {
            'u': self.u,
            'Q': self.Q,
            'WHP': self.WHP,
            'FLP': self.FLP,
            'BHP': self.BHP
        }

if __name__ == '__main__':
    sim = OilWellSimulator(initial_choke=30.0)
    print("Simulator Initialized successfully:", sim.get_state())
    q, whp, flp, bhp = sim.step(35.0)
    print(f"Step to 35% -> Q: {q:.2f}, WHP: {whp:.2f}, FLP: {flp:.2f}, BHP: {bhp:.2f}")
