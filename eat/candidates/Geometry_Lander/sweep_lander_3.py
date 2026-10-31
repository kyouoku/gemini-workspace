#!/usr/bin/env python3
"""Third targeted fine-tuning sweep for Geometry Lander Iteration 3."""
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
        # Cand 1_ref1: A1=47, s1x=355, s1y=245
        dict(
            name="cand1_ref1",
            A1_nm=47.0,
            sigma1x_nm=355.0,
            sigma1y_nm=245.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
        # Cand 1_ref2: p2=3.6 with cand1
        dict(
            name="cand1_ref2_p2_3_6",
            A1_nm=48.0,
            sigma1x_nm=350.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.6,
            r0_nm=38.70,
        ),
        # Cand 1_ref3: s1x=355 with cand1
        dict(
            name="cand1_ref3_s1x_355",
            A1_nm=48.0,
            sigma1x_nm=355.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=140.0,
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

    print("\n=== SUMMARY OF SWEEP 3 ===")
    for name, sc, m in sorted(results, key=lambda x: x[1], reverse=True):
        print(f"SCORE: {sc:.6f} | {name} | Vm={m.get('Vm_lambda_n3')} | Q={m.get('Q_ideal')} | Q0/Q1={m.get('Q0_over_Q1')} | w_min={m.get('w_min_nm')}")
