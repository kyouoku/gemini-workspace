#!/usr/bin/env python3
import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity_r(a_nm, r0_nm, t_nm, A_nm, sd, p, max_r_center):
    holes = []
    n_rings = int(max_r_center / a_nm) + 2
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r_center:
                continue
            if r0 > 1e-4:
                s = r0 / sd
                u = A_nm * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for A in [183.0, 185.0, 186.8, 188.0, 189.0]:
    for p in [1.50, 1.519, 1.53, 1.55]:
        d = make_cavity_r(197.0, 39.0, 150.0, A, 500.0, p, 1650.0)
        res = predict(d, n_mc=8)
        max_ur = res['diagnostics']['max_ur_nm']
        print(f"N={len(d['holes_nm'])}, A={A:5.1f}, p={p:.3f} | max_ur={max_ur:5.2f} | Q={res['Q_ideal']:6.1f}, Q_rob={res['Q_robust_sigma3']:6.1f}, ret={res['Q_retention']:.3f}, drift={res['cm_drift_over_a']:.4f}, SCORE={res['SCORE']:.6f}")
