#!/usr/bin/env python3
"""Full verification of winning candidate for Geometry Lander Iteration 3."""
import sys
import math
import time
import json
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_winning_cavity():
    a_nm = 197.0
    r0_nm = 38.70
    t_nm = 150.0
    max_radius_nm = 2000.0

    # Winning tuned anisotropic bichromatic parameters
    A1_nm = 48.0
    sigma1x_nm = 350.0
    sigma1y_nm = 240.0
    p1_power = 2.0

    A2_nm = 140.0
    sigma2_nm = 650.0
    p2_power = 3.60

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
                # Elliptical normalized coordinate for inner core well
                s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                u1 = A1_nm * s1 * math.exp(-(s1 ** p1_power))

                # Circular coordinate for outer matching barrier
                s2 = r0 / sigma2_nm
                u2 = A2_nm * s2 * math.exp(-(s2 ** p2_power))

                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "aniso_bichromatic_core_v2_tuned",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

if __name__ == "__main__":
    cand = build_winning_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Fabrication Gates: ok={ok}, msg={msg}")
    if not ok:
        print("FAIL!")
        sys.exit(1)

    print("Geometric metadata:")
    for k, v in geom.items():
        print(f"  {k}: {v}")

    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent)
    t1 = time.time()
    print(f"\nEvaluation completed in {t1-t0:.2f}s")
    print(f"OFFICIAL SCORE: {score:.6f}")
    print(json.dumps(metrics, indent=2))
