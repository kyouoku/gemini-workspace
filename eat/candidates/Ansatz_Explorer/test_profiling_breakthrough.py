#!/usr/bin/env python3
"""Test Profiling_Scientist breakthrough parameterization.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_profiling_cavity(
    a_nm: float = 188.5,
    r0_nm: float = 52.83,
    A_nm: float = 42.0,
    sigma_d_nm: float = 580.0,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
) -> dict:
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # u(r) = A * (r / sigma_d) * exp(-r^2 / (2 * sigma_d^2))
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-(r0 * r0) / (2.0 * sigma_d_nm * sigma_d_nm))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"profiling_a{a_nm}_r0{r0_nm}_A{A_nm}_sig{sigma_d_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def sweep_profiling():
    best_score = -1.0
    best_res = {}
    best_params = {}

    for a in [188.0, 188.5, 189.0, 189.5, 190.0]:
        r0 = round(a * 0.2803, 2)
        for A in [35.0, 38.0, 40.0, 42.0, 45.0, 48.0, 50.0]:
            for sig in [500.0, 540.0, 580.0, 620.0, 650.0]:
                d = make_profiling_cavity(a_nm=a, r0_nm=r0, A_nm=A, sigma_d_nm=sig)
                ok, msg, geom = official_eval.check_fabrication_gates(d)
                if not ok:
                    print(f"Fail gate: a={a}, r0={r0}, A={A}, sig={sig} -> {msg}")
                    continue
                score, m = official_eval.evaluate_surrogate(d, geom)
                if score > best_score:
                    best_score = score
                    best_res = m
                    best_params = {"a": a, "r0": r0, "A": A, "sig": sig}
                    print(f"*** NEW BEST *** SCORE: {score:.6f} | Q_ideal: {m['Q_ideal']:.1f} | Q_rob: {m['Q_robust_sigma3nm']:.1f} | Vm: {m['Vm_lambda_n3']:.3f} | w_min: {m['w_min_nm']:.1f} | params: {best_params}")

    print("\n================ FINAL BEST RESULT ================")
    print(f"SCORE: {best_score:.6f}")
    print("Params:", best_params)
    for k, v in best_res.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    sweep_profiling()
