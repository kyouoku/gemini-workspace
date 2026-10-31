#!/usr/bin/env python3
"""Peak polish check 8."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))
sys.path.insert(0, str(REPO_EAT / "candidates" / "Ansatz_Evolver"))

from parallel_eval import run_parallel_sweep

configs: list[dict] = [
    {
        "name": "a_195.340_sy493.60",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 493.60, "p_power": 2.20,
    },
    {
        "name": "a_195.340_sy493.40",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 493.40, "p_power": 2.20,
    },
    {
        "name": "a_195.340_sy493.30",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 493.30, "p_power": 2.20,
    },
    {
        "name": "a_195.340_sy493.10",
        "a_nm": 195.340, "r0_nm": 39.00, "t_nm": 150.0, "A_nm": 168.50,
        "sigmax_nm": 538.20, "sigmay_nm": 493.10, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs, max_workers=4)
