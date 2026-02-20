#!/usr/bin/env python3
"""
Generate 40 synthetic climate series spanning SI = 0.1 to 0.9.

Each climate is saved as:
  data/synthetic_climates/climate_XX/monthly_mm.csv
  data/synthetic_climates/climate_XX/daily_mm.csv

A metadata file (metadata.json) records the target and achieved SI
for each climate.

Usage
-----
    python src/batch_generate_climates.py
"""

import numpy as np
import os
import json
from rainfall_generator import generate_rainfall_with_SI

# ============================================================
# SETTINGS
# ============================================================
N_CLIMATES = 40
SI_MIN, SI_MAX = 0.1, 0.9
YEARS = 20
ANNUAL_RAIN = 800  # mm/year

# Output relative to repo root
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "synthetic_climates")

# ============================================================
# MAIN
# ============================================================

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    SI_values = np.linspace(SI_MIN, SI_MAX, N_CLIMATES)
    metadata = []

    for i, SI_target in enumerate(SI_values):
        print(f"Generating climate {i + 1}/{N_CLIMATES} with SI target = {SI_target:.3f}")

        monthly, daily, SI_achieved = generate_rainfall_with_SI(
            SI_target,
            annual_rain=ANNUAL_RAIN,
            years=YEARS
        )

        climate_id = f"climate_{i:02d}"
        folder = os.path.join(OUTPUT_DIR, climate_id)
        os.makedirs(folder, exist_ok=True)

        np.savetxt(os.path.join(folder, "monthly_mm.csv"), monthly, delimiter=",")
        np.savetxt(os.path.join(folder, "daily_mm.csv"), daily, delimiter=",")

        metadata.append({
            "id": climate_id,
            "SI_target": float(SI_target),
            "SI_achieved": float(SI_achieved),
            "annual_rain_mm": ANNUAL_RAIN,
            "years": YEARS,
            "n_days": int(len(daily))
        })

    with open(os.path.join(OUTPUT_DIR, "metadata.json"), "w") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nCompleted generation of {N_CLIMATES} synthetic climates.")
    print(f"Output saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
