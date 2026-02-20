"""
Rainwater reuse water-balance model.

Simple daily mass-balance for a rainwater harvesting tank supplying
non-potable demand, with overflow (spill) when the tank is full.
"""

import numpy as np


def reuse_water_balance(
        rainfall,
        A=100,
        C=0.9,
        demand=100,
        V_reuse=1000,
        dt=1
):
    """
    Daily water balance for the reuse function of a retention tank.

    Parameters
    ----------
    rainfall : array-like
        Daily rainfall [mm/day].
    A : float
        Effective contributing roof area [m^2].
    C : float
        Runoff coefficient [-].
    demand : float
        Daily non-potable water demand [L/day].
    V_reuse : float
        Tank storage capacity allocated to reuse [L].
    dt : float
        Timestep [days] (default 1).

    Returns
    -------
    reliability : float
        Volumetric reliability = total supplied / total demand (0-1).
    S : ndarray
        Storage time series [L], length n+1.
    X : ndarray
        Supplied water per timestep [L/day].
    spill : ndarray
        Overflow per timestep [L/day].
    """
    # Convert rainfall mm -> L
    R = rainfall / 1000 * A * C * 1000

    n = len(rainfall)
    S = np.zeros(n + 1)
    X = np.zeros(n)
    spill = np.zeros(n)

    for t in range(n):
        inflow = R[t]
        S_tent = S[t] + inflow - demand

        if S_tent >= V_reuse:
            spill[t] = S_tent - V_reuse
            S[t + 1] = V_reuse
            X[t] = demand
        elif S_tent >= 0:
            S[t + 1] = S_tent
            X[t] = demand
        else:
            S[t + 1] = 0
            X[t] = max(0, S[t] + inflow)

    reliability = np.sum(X) / (n * demand)

    return reliability, S, X, spill


def reuse_balance_from_inflow(
        inflow_L,
        demand_L_day,
        V_reuse_L
):
    """
    Reuse water balance driven by pre-computed inflow [L/day].

    Identical logic to reuse_water_balance but without rainfall conversion.

    Parameters
    ----------
    inflow_L : array-like
        Inflow per timestep [L/day].
    demand_L_day : float
        Daily non-potable demand [L/day].
    V_reuse_L : float
        Tank storage capacity [L].

    Returns
    -------
    reliability : float
        Volumetric reliability (0-1).
    S : ndarray
        Storage time series [L].
    X : ndarray
        Supplied water [L/day].
    spill : ndarray
        Overflow [L/day].
    """
    inflow_L = np.asarray(inflow_L, dtype=float)
    n = len(inflow_L)

    S = np.zeros(n + 1)
    X = np.zeros(n)
    spill = np.zeros(n)

    for t in range(n):
        available = S[t] + inflow_L[t]
        S_tent = available - demand_L_day

        if S_tent >= V_reuse_L:
            spill[t] = S_tent - V_reuse_L
            S[t + 1] = V_reuse_L
            X[t] = demand_L_day
        elif S_tent >= 0:
            S[t + 1] = S_tent
            X[t] = demand_L_day
        else:
            S[t + 1] = 0.0
            X[t] = max(0.0, available)

    reliability = X.sum() / (n * demand_L_day)

    return reliability, S, X, spill
