import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity_full(a_nm, r0_nm, t_nm, A_nm, sigma_d, p, max_radius_nm=2400.0):
    holes = []
    n_rings = 14
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = r0 / sigma_d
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

print("Testing larger footprint R_max = 2400 nm (N_holes check):")
d = make_cavity_full(197.0, 39.0, 150.0, 160.0, 550.0, 2.2, max_radius_nm=2400.0)
gate_ok, viol, meta = surrogate_v3.check_gates(d)
print(f"Gate ok: {gate_ok}, N_holes: {meta.get('n_holes')}, max_outer_r: {meta.get('max_outer_r_nm')}")

res = surrogate_v3.predict(d, n_mc=4)
print(f"Results for R_max=2400:")
for k in ["Q_ideal", "Q_robust_sigma3", "Q_retention", "Vm_over_lambda_n_cubed", "cm_drift_over_a", "SCORE"]:
    print(f"  {k}: {res[k]}")
