#!/usr/bin/env python3
"""Batch 5 Ultra-Peak: Final Polish on the 0.314334 Champion."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_CAND = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_CAND))

from parallel_eval import run_parallel_sweep

configs_b5 = [
    # Reference champion from Batch 4
    {
        "name": "b4_champ_sx538.2_sy496.0_a195.33",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.2, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "ultra_sx538.2_sy496.0_a195.335",
        "a_nm": 195.335, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.2, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "ultra_sx538.2_sy496.0_a195.340",
        "a_nm": 195.340, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.2, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "ultra_sx538.4_sy496.0_a195.335",
        "a_nm": 195.335, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.4, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "ultra_sx538.4_sy495.8_a195.335",
        "a_nm": 195.335, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.4, "sigmay_nm": 495.8, "p_power": 2.20,
    },
    {
        "name": "ultra_sx538.2_sy495.8_a195.335",
        "a_nm": 195.335, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.2, "sigmay_nm": 495.8, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs_b5, max_workers=6)
