"""
Synthetic rainfall generator with controllable seasonality.

Generates daily rainfall series for a target Walsh-Lawler Seasonality Index (SI)
using a Markov chain wet/dry model coupled with Gamma-distributed intensities.

Reference
---------
Walsh, R.P.D. & Lawler, D.M. (1981). Rainfall seasonality: description,
spatial patterns and change through time. Weather, 36(7), 201-208.
"""

import numpy as np


# ============================================================
# 1. Walsh-Lawler Seasonality Index
# ============================================================
def seasonality_index(monthly):
    """Compute the Walsh-Lawler Seasonality Index (SI) from monthly totals."""
    P = np.sum(monthly)
    P_bar = P / 12
    return np.sum(np.abs(monthly - P_bar)) / P


# ============================================================
# 2. Generate monthly rainfall with sinusoidal seasonality
# ============================================================
def generate_monthly_rainfall(target_SI, annual_rain=800, tol=0.005, max_iter=200):
    """
    Generate a 12-month rainfall distribution matching a target SI
    using bisection on a sinusoidal profile.

    Parameters
    ----------
    target_SI : float
        Target Walsh-Lawler Seasonality Index (0-1.83).
    annual_rain : float
        Total annual rainfall [mm].
    tol : float
        Convergence tolerance on SI.
    max_iter : int
        Maximum bisection iterations.

    Returns
    -------
    monthly : ndarray (12,)
        Monthly rainfall totals [mm].
    SI : float
        Achieved Seasonality Index.
    """
    months = np.arange(12)
    P_bar = annual_rain / 12
    A_low, A_high = 0, annual_rain / 2

    for _ in range(max_iter):
        A = (A_low + A_high) / 2
        monthly = P_bar + A * np.sin(2 * np.pi * months / 12)
        monthly[monthly < 0] = 0.01

        SI = seasonality_index(monthly)

        if SI > target_SI:
            A_high = A
        else:
            A_low = A

        if abs(SI - target_SI) < tol:
            return monthly, SI

    raise RuntimeError(f"Could not converge to target SI = {target_SI}")


# ============================================================
# 3. Daily rainfall generation (Markov + Gamma)
# ============================================================
def generate_daily_from_monthly(monthly, n_years=20,
                                p01=0.25, p11=0.65,
                                gamma_k=0.8):
    """
    Disaggregate monthly totals into daily rainfall using a first-order
    Markov chain for wet/dry occurrence and Gamma-distributed intensities.

    Parameters
    ----------
    monthly : ndarray (12,)
        Monthly rainfall totals [mm].
    n_years : int
        Number of years to simulate.
    p01 : float
        Transition probability dry->wet.
    p11 : float
        Transition probability wet->wet.
    gamma_k : float
        Shape parameter of Gamma distribution for wet-day intensities.

    Returns
    -------
    rainfall : ndarray
        Daily rainfall series [mm/day].
    """
    days_per_month = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
    rainfall = []

    for _ in range(n_years):
        for m in range(12):
            ndays = days_per_month[m]
            monthly_total = monthly[m]

            # Markov chain for wet/dry
            wet = np.zeros(ndays)
            wet[0] = np.random.rand() < 0.3

            for d in range(1, ndays):
                if wet[d - 1] == 1:
                    wet[d] = np.random.rand() < p11
                else:
                    wet[d] = np.random.rand() < p01

            n_wet = int(np.sum(wet))
            if n_wet == 0:
                rainfall.extend([0] * ndays)
                continue

            # Gamma intensities
            k = gamma_k
            theta = (monthly_total / n_wet) / k
            intensities = np.random.gamma(k, theta, n_wet)

            daily = np.zeros(ndays)
            daily[wet == 1] = intensities
            rainfall.extend(daily)

    return np.array(rainfall)


# ============================================================
# 4. Wrapper: Generate full rainfall series for a given SI
# ============================================================
def generate_rainfall_with_SI(SI_target, annual_rain=800, years=20,
                              p01=0.25, p11=0.65, gamma_k=0.8):
    """
    Generate a synthetic daily rainfall series for a specified SI.

    Parameters
    ----------
    SI_target : float
        Target Seasonality Index.
    annual_rain : float
        Annual rainfall total [mm].
    years : int
        Simulation length [years].

    Returns
    -------
    monthly : ndarray (12,)
        Monthly rainfall distribution [mm].
    daily : ndarray
        Daily rainfall series [mm/day].
    achieved_SI : float
        Achieved Seasonality Index.
    """
    monthly, achieved_SI = generate_monthly_rainfall(SI_target, annual_rain)
    daily = generate_daily_from_monthly(monthly, n_years=years,
                                        p01=p01, p11=p11, gamma_k=gamma_k)
    return monthly, daily, achieved_SI
