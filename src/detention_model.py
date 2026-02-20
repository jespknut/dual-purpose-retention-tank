"""
Stormwater detention model.

Simple reservoir routing model with a maximum controlled outflow rate (Q_max),
representing the detention function of an RTC-operated retention tank.
Overflow occurs when inflow exceeds both the controlled outflow capacity
and the available storage.
"""

import numpy as np


def detention_balance(
        inflow_L,
        V_det=2000,
        Q_max=3600
):
    """
    Detention reservoir model.

    Parameters
    ----------
    inflow_L : array-like
        Inflow per timestep [L/timestep].
    V_det : float
        Detention storage volume [L].
    Q_max : float
        Maximum allowed outflow per timestep [L/timestep].
        Example: 1 L/s with hourly steps -> 3600 L/h.

    Returns
    -------
    compliance : float
        Fraction of timesteps without overflow (0-1).
    S : ndarray
        Storage time series [L], length n+1.
    O : ndarray
        Outflow time series [L/timestep].
    overflow : ndarray
        Overflow time series [L/timestep].
    """
    inflow_L = np.asarray(inflow_L, dtype=float)
    n = len(inflow_L)

    S = np.zeros(n + 1)
    O = np.zeros(n)
    overflow = np.zeros(n)

    for t in range(n):
        available = S[t] + inflow_L[t]

        # Controlled outflow limited by Q_max
        O[t] = min(available, Q_max)

        # Overflow if volume exceeds storage + outflow capacity
        overflow[t] = max(0.0, available - Q_max - V_det)

        # Update storage
        S[t + 1] = min(V_det, available - O[t])

    violations = np.sum(overflow > 0)
    compliance = 1.0 - violations / n if n > 0 else 1.0

    return compliance, S, O, overflow
