#!/usr/bin/env python3
"""Batch 3 Fine Polish: Synergistic Combination of Winning Dimensions."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_CAND = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_CAND))

from parallel_eval import run_parallel_sweep

configs_b3 = [
    # Top champion from Batch 2
    {
        "name": "b2_champ_sx538_sy496_a195.30",
        "a_nm": 195.30, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    # 1. Pitch synergy with sx538_sy496
    {
        "name": "syn_sx538_sy496_a195.35",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "syn_sx538_sy496_a195.33",
        "a_nm": 195.33, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "syn_sx538_sy496_a195.37",
        "a_nm": 195.37, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # 2. Aspect ratio sub-nm grid around sx538_sy496
    {
        "name": "aspect_sx537.5_sy496.5_a195.35",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 537.5, "sigmay_nm": 496.5, "p_power": 2.20,
    },
    {
        "name": "aspect_sx538.5_sy495.5_a195.35",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.5, "sigmay_nm": 495.5, "p_power": 2.20,
    },
    {
        "name": "aspect_sx538.0_sy496.5_a195.35",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.5, "p_power": 2.20,
    },
    {
        "name": "aspect_sx537.5_sy496.0_a195.35",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 537.5, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # 3. Exponent fine tuning around p=2.20
    {
        "name": "syn_sx538_sy496_a195.35_p2.195",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.195,
    },
    {
        "name": "syn_sx538_sy496_a195.35_p2.205",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.205,
    },

    # 4. Super-ellipse q synergy with winning aspect ratio
    {
        "name": "syn_sx538_sy496_a195.35_q1.98",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20, "q_ellipse": 1.98,
    },
    {
        "name": "syn_sx538_sy496_a195.35_q1.99",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20, "q_ellipse": 1.99,
    },

    # 5. Amplitude micro-tuning around A=168.5
    {
        "name": "syn_sx538_sy496_a195.35_A168.3",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.30,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
    {
        "name": "syn_sx538_sy496_a195.35_A168.7",
        "a_nm": 195.35, "r0_nm": 39.00, "A_nm": 168.70,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },

    # 6. Subtle hole radius fine tuning r0=39.05 with winning geometry
    {
        "name": "syn_sx538_sy496_a195.35_r39.05",
        "a_nm": 195.35, "r0_nm": 39.05, "A_nm": 168.50,
        "sigmax_nm": 538.0, "sigmay_nm": 496.0, "p_power": 2.20,
    },
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs_b3, max_workers=6)
