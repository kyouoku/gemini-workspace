#!/usr/bin/env python3
"""Second targeted parameter sweep for Geometry Lander Iteration 3."""
import sys
import math
import time
import json
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidates.Geometry_Lander.sweep_lander import build_candidate, eval_cand

if __name__ == "__main__":
    configs = [
        # Cand 1A: Slightly deeper & tighter core
        dict(
            name="cand1A_A1_50_s1y_235",
            A1_nm=50.0,
            sigma1x_nm=345.0,
            sigma1y_nm=235.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
        # Cand 1B: Tighter y (230 nm)
        dict(
            name="cand1B_s1y_230",
            A1_nm=48.0,
            sigma1x_nm=350.0,
            sigma1y_nm=230.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
        # Cand 1C: A1 = 50 nm with s1y = 240 nm
        dict(
            name="cand1C_A1_50_s1y_240",
            A1_nm=50.0,
            sigma1x_nm=350.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
        # Cand 1D: Cand 1 + r0 = 39.50 nm
        dict(
            name="cand1D_cand1_r39_5",
            A1_nm=48.0,
            sigma1x_nm=350.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=39.50,
        ),
        # Cand 1E: Cand 1 + A2 = 135 nm (gentler outer barrier)
        dict(
            name="cand1E_A2_135",
            A1_nm=48.0,
            sigma1x_nm=350.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=135.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
    ]

    results = []
    for cfg in configs:
        c = build_candidate(**cfg)
        sc, m = eval_cand(c)
        results.append((cfg["name"], sc, m))

    print("\n=== SUMMARY OF SWEEP 2 ===")
    for name, sc, m in sorted(results, key=lambda x: x[1], reverse=True):
        print(f"SCORE: {sc:.6f} | {name} | Vm={m.get('Vm_lambda_n3')} | Q={m.get('Q_ideal')} | Q0/Q1={m.get('Q0_over_Q1')} | w_min={m.get('w_min_nm')}")
