#!/usr/bin/env python3
"""Disorder Retention & Centroid Drift Exploration Script.
Investigates co-tuning of r0, sigma_d, A, and p around Iteration 13 champion.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

# Ensure workspace root in path
workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(
    a_nm: float = 197.00,
    r0_nm: float = 39.20,
    t_nm: float = 150.00,
    p: float = 1.521,
    sigma_d: float = 502.00,
    A: float = 182.00,
    R_max_nm: float = 1650.00,
    n_rings: int = 12,
    name: str = "candidate",
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []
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
        "name": name,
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
    print("=== Baseline Check ===")
    base = make_cavity(name="baseline_iter13")
    ok, viols, meta = check_gates(base)
    print(f"Gates OK: {ok}, viols: {viols}, w_min: {meta.get('w_min_nm', 0):.2f} nm, N={len(base['holes_nm'])}")
    res = predict(base, n_mc=8)
    print(f"Base: SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, "
          f"Q_ret={res['Q_retention']:.4f}, r_cm/a={res['cm_drift_over_a']:.4f}, dVm={res['dVm_rel_sigma3nm']:.4f}, "
          f"max_ur={res['diagnostics']['max_ur_nm']:.2f}")

    # Sweep r0 and sigma_d
    r0_vals = [39.15, 39.18, 39.20, 39.22, 39.25, 39.28, 39.30]
    sd_vals = [501.0, 501.3, 501.6, 501.9, 502.0, 502.2, 502.5]

    print("\n=== Grid Sweep: r0 x sigma_d (A=182.0, p=1.521) ===")
    results = []
    for r0 in r0_vals:
        for sd in sd_vals:
            cand = make_cavity(r0_nm=r0, sigma_d=sd)
            res = predict(cand, n_mc=8)
            score = res['SCORE']
            q_id = res['Q_ideal']
            q_rob = res['Q_robust_sigma3']
            q_ret = res['Q_retention']
            drift = res['cm_drift_over_a']
            dvm = res['dVm_rel_sigma3nm']
            max_ur = res['diagnostics']['max_ur_nm']
            w_min = res['diagnostics']['w_min_nm']
            results.append((score, r0, sd, 182.0, 1.521, q_id, q_rob, q_ret, drift, dvm, max_ur, w_min))
            print(f"r0={r0:.2f}, sd={sd:.1f} | SCORE={score:.6f}, Q_id={q_id:.1f}, Q_rob={q_rob:.1f}, "
                  f"Q_ret={q_ret:.4f}, drift={drift:.4f}, dVm={dvm:.4f}, w_min={w_min:.2f}")

    results.sort(key=lambda x: x[0], reverse=True)
    print("\nTop 5 by SCORE:")
    for row in results[:5]:
        print(f"SCORE={row[0]:.6f} (r0={row[1]:.2f}, sd={row[2]:.1f}) | Q_rob={row[6]:.1f}, Q_ret={row[7]:.4f}, drift={row[8]:.4f}")

    results_drift = sorted(results, key=lambda x: x[8])
    print("\nTop 5 by Lowest Drift:")
    for row in results_drift[:5]:
        print(f"drift={row[8]:.4f} (r0={row[1]:.2f}, sd={row[2]:.1f}) | SCORE={row[0]:.6f}, Q_rob={row[6]:.1f}, Q_ret={row[7]:.4f}")


if __name__ == "__main__":
    main()
