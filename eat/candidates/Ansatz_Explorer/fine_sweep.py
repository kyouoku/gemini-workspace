#!/usr/bin/env python3
"""Fine sweep around radial Gaussian displacement ansatz.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(a_nm: float, r0_nm: float, A_nm: float, sigma_nm: float, power: float = 2.0) -> dict:
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > 2000.0:
                continue

            if r0 > 1e-4:
                dr = A_nm * (r0 / sigma_nm) * math.exp(-((r0 / sigma_nm) ** power))
                x = x0 + dr * (x0 / r0)
                y = y0 + dr * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"rad_a{a_nm}_r0{r0_nm}_A{A_nm}_sig{sigma_nm}_p{power}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def fine_sweep():
    best_score = -1.0
    best_metrics = {}
    best_params = {}

    for a in [192.0, 195.0, 198.0]:
        for r0 in [46.0, 48.0, 50.0, 52.0]:
            for A in [40.0, 50.0, 60.0]:
                for sig in [450.0, 500.0, 550.0]:
                    for p in [1.5, 2.0]:
                        d = make_cavity(a, r0, A, sig, p)
                        ok, msg, geom = official_eval.check_fabrication_gates(d)
                        if not ok:
                            continue
                        score, m = official_eval.evaluate_surrogate(d, geom)
                        if score > best_score:
                            best_score = score
                            best_metrics = m
                            best_params = {"a": a, "r0": r0, "A": A, "sig": sig, "p": p}
                            print(f"[BEST] SCORE={score:.6f} | Q_id={m['Q_ideal']:.1f} | Q_rob={m['Q_robust_sigma3nm']:.1f} | Vm={m['Vm_lambda_n3']:.3f} | dVm={m['dVm_rel_sigma3nm']:.3f} | drift={m['cm_drift_over_a']:.3f} | w_min={m['w_min_nm']:.1f} | {d['name']}")

    print("\n=== TOP RESULT ===")
    print("SCORE:", best_score)
    print("Params:", best_params)
    for k, v in best_metrics.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    fine_sweep()
