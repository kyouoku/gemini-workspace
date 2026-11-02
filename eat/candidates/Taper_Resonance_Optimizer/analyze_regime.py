#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import predict

def analyze_regime():
    candidates = []
    # Grid of A and p in specified ranges
    A_vals = np.linspace(183.0, 189.5, 27)  # 0.25 nm steps
    p_vals = [1.49, 1.50, 1.51, 1.519, 1.525, 1.53, 1.535, 1.54, 1.545, 1.55]

    for p in p_vals:
        for A in A_vals:
            cand = make_cavity(A=A, p=p)
            res = predict(cand, n_mc=8)
            if not res["gate_ok"]:
                continue
            ur = res["diagnostics"]["max_ur_nm"]
            qi = res["Q_ideal"]
            drift = res["cm_drift_over_a"]
            if 71.8 <= ur <= 73.2 and qi >= 3500.0 and drift <= 0.40:
                candidates.append({
                    "A": A,
                    "p": p,
                    "max_ur": ur,
                    "Q_ideal": qi,
                    "Q_robust": res["Q_robust_sigma3"],
                    "Q_ret": res["Q_retention"],
                    "drift": drift,
                    "dVm_rel": res["dVm_rel_sigma3nm"],
                    "Vm": res["Vm_over_lambda_n_cubed"],
                    "Q0_Q1": res["Q0_over_Q1"],
                    "dlam": res["delta_lambda_nm"],
                    "Gamma": res["Gamma_GaN"],
                    "w_min": res["diagnostics"]["w_min_nm"],
                    "SCORE": res["SCORE"],
                })

    print(f"Total candidates in target window: {len(candidates)}")
    
    print("\n--- Top 10 by Q_ideal ---")
    by_q = sorted(candidates, key=lambda c: c["Q_ideal"], reverse=True)
    header = f"{'A':>6} {'p':>6} {'max_ur':>7} {'Q_ideal':>8} {'Q_rob':>7} {'Q_ret':>6} {'drift':>6} {'w_min':>6} {'SCORE':>9}"
    print(header)
    for c in by_q[:10]:
        print(f"{c['A']:6.2f} {c['p']:6.3f} {c['max_ur']:7.2f} {c['Q_ideal']:8.1f} {c['Q_robust']:7.1f} {c['Q_ret']:6.4f} {c['drift']:6.4f} {c['w_min']:6.2f} {c['SCORE']:9.6f}")

    print("\n--- Top 10 by SCORE ---")
    by_s = sorted(candidates, key=lambda c: c["SCORE"], reverse=True)
    print(header)
    for c in by_s[:10]:
        print(f"{c['A']:6.2f} {c['p']:6.3f} {c['max_ur']:7.2f} {c['Q_ideal']:8.1f} {c['Q_robust']:7.1f} {c['Q_ret']:6.4f} {c['drift']:6.4f} {c['w_min']:6.2f} {c['SCORE']:9.6f}")

    print("\n--- Top 10 by Q_robust ---")
    by_qr = sorted(candidates, key=lambda c: c["Q_robust"], reverse=True)
    print(header)
    for c in by_qr[:10]:
        print(f"{c['A']:6.2f} {c['p']:6.3f} {c['max_ur']:7.2f} {c['Q_ideal']:8.1f} {c['Q_robust']:7.1f} {c['Q_ret']:6.4f} {c['drift']:6.4f} {c['w_min']:6.2f} {c['SCORE']:9.6f}")

if __name__ == "__main__":
    analyze_regime()
