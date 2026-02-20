# Dual-Purpose Retention Tank Design Framework

**Data and code repository** for:

> Knutsson, J. (2026). Sizing dual-purpose retention tanks using precipitation seasonality: A design framework for integrated reuse and stormwater control. *Urban Water Journal*.

## Overview

This repository contains the simulation code, synthetic climate data, and results needed to reproduce all figures and tables in the manuscript. The study develops a generalised design framework for retention tanks that serve both **rainwater reuse** and **stormwater detention** via Real-Time Control (RTC). The key innovation is expressing the required storage depth as a function of the Walsh–Lawler Seasonality Index (SI), enabling climate-transferable design.

## Repository structure

```
dual-purpose-retention-tank/
├── README.md
├── LICENSE
├── requirements.txt
├── src/                          # Source code
│   ├── rainfall_generator.py     # Synthetic rainfall (Markov-Gamma) with target SI
│   ├── reuse_model.py            # Rainwater reuse water-balance model
│   ├── detention_model.py        # Stormwater detention reservoir routing model
│   ├── batch_generate_climates.py  # Generate 40 synthetic climates (SI 0.1–0.9)
│   └── generate_figures.py       # Reproduce all manuscript figures (1–8)
├── data/
│   └── synthetic_climates/       # 40 synthetic 20-year daily rainfall series
│       ├── metadata.json         # Climate metadata (target/achieved SI)
│       ├── climate_00/           # SI ≈ 0.10 (equatorial-type, low seasonality)
│       │   ├── monthly_mm.csv
│       │   └── daily_mm.csv
│       ├── climate_01/ ... climate_39/
│       └── ...                   # SI ≈ 0.90 (monsoonal-type, high seasonality)
├── results/                      # Pre-computed results
│   ├── design_metrics.csv        # Required volumes for all climates & targets
│   ├── table1_coefficients.csv   # Fitted design equation coefficients (Table 1)
│   └── worked_examples.csv       # Worked examples for SI = 0.20, 0.50, 0.70
└── figures/                      # Publication figures (PNG + SVG)
    ├── Fig1_monthly_profiles.*
    ├── Fig2_reliability_curves.*
    ├── Fig3_compliance_curves.*
    ├── Fig4_dual_performance.*
    ├── Fig5_design_nomogram.*
    ├── Fig6_governing_regime.*
    ├── Fig7_regime_stacked.*
    └── Fig8_qmax_sensitivity.*
```

## Key models

### Rainfall generator (`rainfall_generator.py`)

Generates synthetic daily rainfall series for a prescribed Walsh–Lawler Seasonality Index. Uses bisection on a sinusoidal monthly profile to match the target SI, then disaggregates to daily resolution via a first-order Markov chain (wet/dry) with Gamma-distributed intensities.

### Reuse model (`reuse_model.py`)

Daily mass-balance model for the reuse function: roof runoff enters a storage tank, non-potable demand is withdrawn daily, and overflow (spill) occurs when the tank is full. Output: volumetric reliability (fraction of demand met).

### Detention model (`detention_model.py`)

Reservoir routing model for the detention function: inflow enters a storage tank, controlled outflow is limited to Q_max (representing an RTC valve/orifice), and overflow constitutes a compliance violation. Output: flow compliance (fraction of timesteps without overflow).

### Design framework (`generate_figures.py`)

Sweeps total tank volume across all 40 climates, extracts required volumes for reliability and compliance targets, and fits exponential design equations of the form:

```
v(mm) = a · exp(b · SI) + c
```

where *v* is the required storage depth normalised by effective catchment area, and *SI* is the Seasonality Index.

## Reproducing the results

### Requirements

```
pip install numpy pandas matplotlib scipy
```

### Step 1: Generate synthetic climates (optional — data included)

```bash
cd src/
python batch_generate_climates.py
```

This creates 40 synthetic 20-year daily rainfall series in `data/synthetic_climates/`. The pre-generated data is already included in the repository.

### Step 2: Generate all figures and tables

```bash
cd src/
python generate_figures.py
```

This produces Figures 1–8 (PNG + SVG) in `figures/` and design metric tables in `results/`.

## Design equations (Table 1)

The fitted exponential equations relate the required storage depth *v* (mm over A_eff) to the Seasonality Index for given performance targets. Coefficients are provided in `results/table1_coefficients.csv`.

| Target            | Equation form                          |
|-------------------|----------------------------------------|
| Rel ≥ 0.70        | v = a · exp(b · SI) + c               |
| Rel ≥ 0.80        | v = a · exp(b · SI) + c               |
| Rel ≥ 0.90        | v = a · exp(b · SI) + c               |
| Compl. ≥ 0.95     | v = a · exp(b · SI) + c               |
| Compl. ≥ 0.99     | v = a · exp(b · SI) + c               |

## Parameters

| Parameter    | Value        | Description                              |
|-------------|--------------|------------------------------------------|
| A_eff       | 100 m²       | Effective contributing catchment area     |
| C           | 0.9          | Runoff coefficient                        |
| P_annual    | 800 mm/yr    | Annual rainfall (all climates)            |
| D           | 150 L/day    | Non-potable demand per 100 m²            |
| Q_max       | 1000 L/day   | Reference outflow constraint (~1.15 L/s/ha) |
| n_years     | 20           | Simulation length                         |

## Data availability statement

All code, synthetic climate data, and pre-computed results needed to reproduce the findings of this study are publicly available in this repository. No proprietary or restricted-access data were used.

## License

MIT License — see [LICENSE](LICENSE).

## Citation

If you use this code or data, please cite:

```bibtex
@article{knutsson2026dual,
  author  = {Knutsson, Jesper},
  title   = {Sizing dual-purpose retention tanks using precipitation seasonality:
             A design framework for integrated reuse and stormwater control},
  journal = {Urban Water Journal},
  year    = {2026}
}
```

## Contact

Jesper Knutsson — jesper.knutsson@gmail.com
