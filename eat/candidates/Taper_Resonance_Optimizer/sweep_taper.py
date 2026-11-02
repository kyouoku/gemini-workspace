#!/usr/bin/env python3
"""Taper Resonance Parameter Sweep for EAT Iteration 13.
Explores (A, p) parameter space around Iteration 12 champion:
  a = 197.0 nm, r0 = 39.0 nm, t = 150.0 nm, sigma_d = 500.0 nm, R_max = 1650.0 nm
"""
import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(a_nm=197.0, r0_nm=39.0, t_nm=150.0, p=1.519, sigma_d=500.0, A=182.10, R_max_nm=1650.0, n_rings=12):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max_nm:
                continue

            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "name": f"taper_A{A:.2f}_p{p:.4f}",
        "ansatz_family": "Dual-Regime Peak-Q Super-Gaussian",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "p": p,
            "sigma_d": sigma_d,
            "A": A,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


def main():
    print("Testing Iteration 12 Baseline...")
    base_cand = make_cavity(A=182.10, p=1.519)
    base_res = predict(base_cand, n_mc=8)
    print(f"Base: Score={base_res['SCORE']:.6f}, Q_ideal={base_res['Q_ideal']:.1f}, "
          f"Q_robust={base_res['Q_robust_sigma3']:.1f}, Q_ret={base_res['Q_retention']:.4f}, "
          f"drift={base_res['cm_drift_over_a']:.4f}, max_ur={base_res['diagnostics']['max_ur_nm']:.2f}")

    p_vals = np.linspace(1.49, 1.55, 7) # 1.49, 1.50, 1.51, 1.52, 1.53, 1.54, 1.55
    A_vals = np.linspace(182.0, 191.0, 19) # step 0.5 nm

    results = []
    print(f"\nSweeping {len(p_vals) * len(A_vals)} configurations...")

    for p in p_vals:
        for A in A_vals:
            cand = make_cavity(A=A, p=p)
            res = predict(cand, n_mc=8)
            if not res["gate_ok"]:
                continue
            diag = res["diagnostics"]
            max_ur = diag["max_ur_nm"]
            score = res["SCORE"]
            q_ideal = res["Q_ideal"]
            q_robust = res["Q_robust_sigma3"]
            drift = res["cm_drift_over_a"]
            w_min = diag["w_min_nm"]
            results.append({
                "A": A,
                "p": p,
                "score": score,
                "q_ideal": q_ideal,
                "q_robust": q_robust,
                "q_ret": res["Q_retention"],
                "drift": drift,
                "max_ur": max_ur,
                "w_min": w_min,
                "dlam": res["delta_lambda_nm"],
                "q0_q1": res["Q0_over_Q1"],
                "gamma": res["Gamma_GaN"],
            })

    # Sort by score descending
    results.sort(key=lambda r: r["score"], reverse=True)

    print("\nTop 15 Candidates by SCORE:")
    print(f"{'A (nm)':>7} {'p':>7} {'SCORE':>9} {'Q_ideal':>9} {'Q_robust':>9} {'Q_ret':>7} {'max_ur':>7} {'drift':>7} {'w_min':>7}")
    for r in results[:15]:
        print(f"{r['A']:7.2f} {r['p']:7.4f} {r['score']:9.6f} {r['q_ideal']:9.1f} {r['q_robust']:9.1f} {r['q_ret']:7.4f} {r['max_ur']:7.2f} {r['drift']:7.4f} {r['w_min']:7.2f}")

    print("\nTop 10 Candidates by Q_ideal:")
    results_by_q = sorted(results, key=lambda r: r["q_ideal"], reverse=True)
    print(f"{'A (nm)':>7} {'p':>7} {'SCORE':>9} {'Q_ideal':>9} {'Q_robust':>9} {'Q_ret':>7} {'max_ur':>7} {'drift':>7} {'w_min':>7}")
    for r in results_by_q[:10]:
        print(f"{r['A']:7.2f} {r['p']:7.4f} {r['score']:9.6f} {r['q_ideal']:9.1f} {r['q_robust']:9.1f} {r['q_ret']:7.4f} {r['max_ur']:7.2f} {r['drift']:7.4f} {r['w_min']:7.2f}")


if __name__ == "__main__":
    main()
