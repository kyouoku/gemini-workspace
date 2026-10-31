#!/usr/bin/env python3
"""Peak polish check."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))
sys.path.insert(0, str(REPO_EAT / "candidates" / "Ansatz_Evolver"))

from parallel_eval import run_parallel_sweep

configs: list[dict] = [
    {
        "name": "a_195.340_sy495.60",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.60, "p_power": 2.20,
    },
    {
        "name": "a_195.340_sy495.65",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.65, "p_power": 2.20,
    },
    {
        "name": "a_195.340_sy495.75",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 495.75, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs, max_workers=3)
