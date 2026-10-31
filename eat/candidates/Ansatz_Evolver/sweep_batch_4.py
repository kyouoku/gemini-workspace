#!/usr/bin/env python3
"""Batch 4 Peak Micro-Tuning: Refining the 0.314298 Champion."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_CAND = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_CAND))

from parallel_eval import run_parallel_sweep

configs_b4 = [
    # Top champion from Batch 3
    {
        "name": "b3_champ_sx538_sy496_a195.33_A168.50",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    # Micro-pitch around 195.33
    {
        "name": "micro_sx538_sy496_a195.31_A168.50",
        "a_nm": 195.31, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx538_sy496_a195.32_A168.50",
        "a_nm": 195.32, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx538_sy496_a195.34_A168.50",
        "a_nm": 195.34, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # Micro-amplitude with a=195.33
    {
        "name": "micro_sx538_sy496_a195.33_A168.30",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.30,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx538_sy496_a195.33_A168.40",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.40,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx538_sy496_a195.33_A168.60",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.60,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # Micro-amplitude with a=195.32
    {
        "name": "micro_sx538_sy496_a195.32_A168.30",
        "a_nm": 195.32, "r0_nm": 39.00, "A_nm": 168.30,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx538_sy496_a195.32_A168.40",
        "a_nm": 195.32, "r0_nm": 39.00, "A_nm": 168.40,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # Micro-aspect with a=195.33
    {
        "name": "micro_sx538.2_sy496.0_a195.33_A168.50",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.2, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "micro_sx537.8_sy496.0_a195.33_A168.50",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 537.8, "sigmay_nm": 496.0, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs_b4, max_workers=6)
