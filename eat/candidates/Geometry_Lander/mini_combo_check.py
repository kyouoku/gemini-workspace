#!/usr/bin/env python3
"""Mini combo check around 0.314365."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))
sys.path.insert(0, str(REPO_EAT / "candidates" / "Ansatz_Evolver"))

from parallel_eval import run_parallel_sweep

configs: list[dict] = [
    # Top 1 from previous sweep
    {
        "name": "a_195.340_sy495.80",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    # Combo with sy495.70
    {
        "name": "a_195.340_sy495.70",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.70, "p_power": 2.20,
    },
    # Micro pitch a=195.345
    {
        "name": "a_195.345_sy495.80",
        "a_nm": 195.345, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs, max_workers=3)
