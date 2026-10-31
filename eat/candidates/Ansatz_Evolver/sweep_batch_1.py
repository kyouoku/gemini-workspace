#!/usr/bin/env python3
"""Batch 1 Exploration: Curvature Exponent p, Hole Radius r0, and Formulation Mode."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_CAND = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_CAND))

from parallel_eval import run_parallel_sweep

configs = [
    # Reference landed
    {"name": "ref_landed_p2.20_r39.00", "p_power": 2.20, "r0_nm": 39.00},

    # 1. Curvature exponent p variations at r0=39.00
    {"name": "p_var_p2.15_r39.00", "p_power": 2.15, "r0_nm": 39.00},
    {"name": "p_var_p2.18_r39.00", "p_power": 2.18, "r0_nm": 39.00},
    {"name": "p_var_p2.22_r39.00", "p_power": 2.22, "r0_nm": 39.00},
    {"name": "p_var_p2.25_r39.00", "p_power": 2.25, "r0_nm": 39.00},
    {"name": "p_var_p2.28_r39.00", "p_power": 2.28, "r0_nm": 39.00},
    {"name": "p_var_p2.30_r39.00", "p_power": 2.30, "r0_nm": 39.00},

    # 2. Hole radius r0 variations at p=2.20
    {"name": "r0_var_p2.20_r39.25", "p_power": 2.20, "r0_nm": 39.25},
    {"name": "r0_var_p2.20_r39.50", "p_power": 2.20, "r0_nm": 39.50},
    {"name": "r0_var_p2.20_r39.75", "p_power": 2.20, "r0_nm": 39.75},
    {"name": "r0_var_p2.20_r40.00", "p_power": 2.20, "r0_nm": 40.00},

    # 3. Synergy of p and r0
    {"name": "synergy_p2.22_r39.30", "p_power": 2.22, "r0_nm": 39.30},
    {"name": "synergy_p2.25_r39.30", "p_power": 2.25, "r0_nm": 39.30},
    {"name": "synergy_p2.25_r39.50", "p_power": 2.25, "r0_nm": 39.50},

    # 4. Elliptic displacement vector vs radial
    {"name": "form_ellip_disp_p2.20_r39.00", "p_power": 2.20, "r0_nm": 39.00, "disp_mode": "elliptic"},
    {"name": "form_ellip_disp_p2.25_r39.30", "p_power": 2.25, "r0_nm": 39.30, "disp_mode": "elliptic"},
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs, max_workers=6)
