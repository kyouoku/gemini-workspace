#!/usr/bin/env python3
"""Sweep A, p, r0, sigma_d to explore Q_retention, Q_robust, and r_cm/a."""
from __future__ import annotations

import math
import sys
from pathlib import Path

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
):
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
        "name": "cand",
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
    print("=== Sweep A at baseline r0=39.20, sd=502.0, p=1.521 ===")
    for A_val in [180.0, 181.0, 182.0, 182.5, 183.0, 183.5, 184.0, 185.0, 186.0, 187.0, 188.0, 189.0]:
        cand = make_cavity(A=A_val)
        res = predict(cand, n_mc=8)
        print(f"A={A_val:5.1f} | SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:6.1f}, Q_rob={res['Q_robust_sigma3']:6.1f}, "
              f"Q_ret={res['Q_retention']:.4f}, drift={res['cm_drift_over_a']:.4f}, max_ur={res['diagnostics']['max_ur_nm']:5.2f}")

    print("\n=== Sweep p at A=182.0, r0=39.20, sd=502.0 ===")
    for p_val in [1.500, 1.510, 1.515, 1.518, 1.520, 1.521, 1.523, 1.525, 1.530, 1.540]:
        cand = make_cavity(p=p_val)
        res = predict(cand, n_mc=8)
        print(f"p={p_val:5.3f} | SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:6.1f}, Q_rob={res['Q_robust_sigma3']:6.1f}, "
              f"Q_ret={res['Q_retention']:.4f}, drift={res['cm_drift_over_a']:.4f}, max_ur={res['diagnostics']['max_ur_nm']:5.2f}")

    print("\n=== High-resolution sd sweep around 502.0 for stability boundary ===")
    for sd_val in [501.5, 501.8, 502.0, 502.2, 502.4, 502.5, 502.6, 502.7, 503.0]:
        cand = make_cavity(sigma_d=sd_val)
        res = predict(cand, n_mc=8)
        print(f"sd={sd_val:5.1f} | SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:6.1f}, Q_rob={res['Q_robust_sigma3']:6.1f}, "
              f"Q_ret={res['Q_retention']:.4f}, drift={res['cm_drift_over_a']:.4f}")


if __name__ == "__main__":
    main()
