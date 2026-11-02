#!/usr/bin/env python3
"""Left Shoulder Resonance Tuner: Systematic Parameter Sweeps.
Evaluates the left-shoulder resonance window targeting max(u_r) in [69.8, 70.4] nm.
"""
import math
import sys
from pathlib import Path
import numpy as np

# Set paths
repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates, solve_physics_v3

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(a_nm=197.0, r0_nm=39.20, t_nm=150.0, p=1.521, sigma_d=502.0, A=182.0, R_max_nm=1650.0, n_rings=12):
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
        "name": f"left_shoulder_A{A:.2f}_p{p:.3f}_sd{sigma_d:.1f}",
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
    print("=== Left Shoulder Parameter Sweep ===")
    
    # Baseline check
    cand_base = make_cavity()
    res_base = predict(cand_base, n_mc=8, seed=20261102)
    print(f"Baseline: SCORE={res_base['SCORE']}, Q_ideal={res_base['Q_ideal']}, Q_robust={res_base['Q_robust_sigma3']}, "
          f"Q_ret={res_base['Q_retention']}, drift={res_base['cm_drift_over_a']}, max_ur={res_base['diagnostics']['max_ur_nm']}")

    # Let's explore max_ur for varying A, p, sigma_d
    A_vals = [182.0, 182.2, 182.4, 182.6, 182.8, 183.0, 183.2, 183.5]
    p_vals = [1.518, 1.519, 1.520, 1.521, 1.522, 1.523, 1.524]
    sd_vals = [500.5, 501.0, 501.5, 502.0, 502.5]

    results = []
    for sd in sd_vals:
        for p in p_vals:
            for A in A_vals:
                cand = make_cavity(A=A, p=p, sigma_d=sd)
                ok, viols, meta = check_gates(cand)
                if not ok:
                    continue
                res = predict(cand, n_mc=8, seed=20261102)
                max_ur = res['diagnostics']['max_ur_nm']
                score = res['SCORE']
                q_ideal = res['Q_ideal']
                q_robust = res['Q_robust_sigma3']
                q_ret = res['Q_retention']
                drift = res['cm_drift_over_a']
                w_min = res['diagnostics']['w_min_nm']
                
                results.append({
                    "A": A, "p": p, "sigma_d": sd, "sd": sd,
                    "max_ur": max_ur,
                    "score": score,
                    "q_ideal": q_ideal,
                    "q_robust": q_robust,
                    "q_ret": q_ret,
                    "drift": drift,
                    "w_min": w_min,
                    "dvm": res['dVm_rel_sigma3nm'],
                    "cand_params": cand["params"]
                })

    # Save results to json
    import json
    with open(Path(__file__).parent / "results.json", "w") as f:
        json.dump(results, f, indent=2)

    # Sort by score descending
    results.sort(key=lambda x: x["score"], reverse=True)

    print("\n--- Top 15 Candidates by Score ---")
    header = f"{'A (nm)':>7} {'p':>6} {'sd (nm)':>7} {'max_ur':>7} {'SCORE':>8} {'Q_ideal':>8} {'Q_robust':>8} {'Q_ret':>6} {'drift':>6} {'w_min':>6}"
    print(header)
    print("-" * len(header))
    for r in results[:15]:
        print(f"{r['A']:7.2f} {r['p']:6.3f} {r['sd']:7.1f} {r['max_ur']:7.2f} {r['score']:8.6f} {r['q_ideal']:8.2f} {r['q_robust']:8.2f} {r['q_ret']:6.4f} {r['drift']:6.4f} {r['w_min']:6.2f}")

    # Also filter by Q_ideal >= 2000 and drift <= 0.40 and q_ret >= 0.50
    filtered = [r for r in results if r['q_ideal'] >= 2000.0 and r['drift'] <= 0.40 and r['q_ret'] >= 0.50]
    filtered.sort(key=lambda x: x["score"], reverse=True)
    print(f"\n--- Candidates with Q_ideal >= 2000, drift <= 0.40, Q_ret >= 0.50 (Total: {len(filtered)}) ---")
    print(header)
    print("-" * len(header))
    for r in filtered[:15]:
        print(f"{r['A']:7.2f} {r['p']:6.3f} {r['sd']:7.1f} {r['max_ur']:7.2f} {r['score']:8.6f} {r['q_ideal']:8.2f} {r['q_robust']:8.2f} {r['q_ret']:6.4f} {r['drift']:6.4f} {r['w_min']:6.2f}")


if __name__ == "__main__":
    main()
