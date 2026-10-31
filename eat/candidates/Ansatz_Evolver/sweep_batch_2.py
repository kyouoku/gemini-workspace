#!/usr/bin/env python3
"""Batch 2 Exploration: Aspect Ratio, Displacement Amplitude A, Pitch a, Super-ellipse q, and Curvature Modulation."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_CAND = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO_CAND))

from parallel_eval import run_parallel_sweep

configs_b2 = [
    # Reference baseline
    {"name": "ref_baseline_v2", "a_nm": 195.30, "r0_nm": 39.00, "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20},

    # 1. Aspect ratio fine tuning around 1.072 (holding p=2.20, A=168.5, a=195.30, r0=39.00)
    {"name": "aspect_sx536_sy498_r1.076", "sigmax_nm": 536.0, "sigmay_nm": 498.0},
    {"name": "aspect_sx537_sy497_r1.080", "sigmax_nm": 537.0, "sigmay_nm": 497.0},
    {"name": "aspect_sx538_sy496_r1.085", "sigmax_nm": 538.0, "sigmay_nm": 496.0},
    {"name": "aspect_sx539_sy495_r1.089", "sigmax_nm": 539.0, "sigmay_nm": 495.0},
    {"name": "aspect_sx534_sy500_r1.068", "sigmax_nm": 534.0, "sigmay_nm": 500.0},
    {"name": "aspect_sx537_sy499_r1.076", "sigmax_nm": 537.0, "sigmay_nm": 499.0},
    {"name": "aspect_sx535_sy497_r1.076", "sigmax_nm": 535.0, "sigmay_nm": 497.0},

    # 2. Amplitude A variations (with sx535, sy499, p=2.20, a=195.30, r0=39.00)
    {"name": "amp_A167.0", "A_nm": 167.0},
    {"name": "amp_A168.0", "A_nm": 168.0},
    {"name": "amp_A169.0", "A_nm": 169.0},
    {"name": "amp_A169.5", "A_nm": 169.5},
    {"name": "amp_A170.0", "A_nm": 170.0},
    {"name": "amp_A171.0", "A_nm": 171.0},

    # 3. Lattice pitch a fine tuning
    {"name": "pitch_a195.25", "a_nm": 195.25},
    {"name": "pitch_a195.35", "a_nm": 195.35},
    {"name": "pitch_a195.40", "a_nm": 195.40},

    # 4. Higher order super-ellipse q_ellipse
    {"name": "super_ellip_q1.98", "q_ellipse": 1.98},
    {"name": "super_ellip_q2.02", "q_ellipse": 2.02},

    # 5. Higher order quartic barrier c4 & polynomial beta
    {"name": "quartic_c4_0.005", "c4_power": 0.005},
    {"name": "quartic_c4_0.010", "c4_power": 0.010},
    {"name": "poly_beta_0.01", "beta_poly": 0.01},
    {"name": "poly_beta_neg0.01", "beta_poly": -0.01},
]

if __name__ == "__main__":
    results = run_parallel_sweep(configs_b2, max_workers=6)
