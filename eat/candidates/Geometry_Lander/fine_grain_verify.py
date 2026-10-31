#!/usr/bin/env python3
"""Fine-grained verification sweep around the winning candidate for Geometry Lander (Iteration 5)."""
from __future__ import annotations

import sys
from pathlib import Path

# Add Ansatz_Evolver to sys.path to reuse parallel_eval harness
REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))
sys.path.insert(0, str(REPO_EAT / "candidates" / "Ansatz_Evolver"))

from parallel_eval import run_parallel_sweep

configs: list[dict] = [
    # Reference champion
    {
        "name": "champ_ref_sx538.20_sy495.80_a195.335_A168.50_p2.20",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    # Micro pitch variations
    {
        "name": "a_195.330",
        "a_nm": 195.330, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    {
        "name": "a_195.340",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    # Micro A variations
    {
        "name": "A_168.40",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.40,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    {
        "name": "A_168.60",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.60,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.20,
    },
    # Micro sigma aspect variations
    {
        "name": "sx538.10_sy495.90",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.10, "sigmay_nm": 495.90, "p_power": 2.20,
    },
    {
        "name": "sx538.30_sy495.70",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.30, "sigmay_nm": 495.70, "p_power": 2.20,
    },
    {
        "name": "sx538.20_sy495.70",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.70, "p_power": 2.20,
    },
    # Micro p variations
    {
        "name": "p_2.198",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.198,
    },
    {
        "name": "p_2.202",
        "a_nm": 195.335, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.80, "p_power": 2.202,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs, max_workers=6)
