import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
from eat.evaluators.v3.surrogate_v3 import predict, solve_physics_v3, check_gates

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cand_super_gaussian(a_nm=193.5, r0_nm=39.2, t_nm=150.0, A_core=140.0, sigmax=520.0, sigmay=480.0, p_core=2.2):
    holes = []
    n_rings = 11
    max_radius_nm = 2000.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u = A_core * s * math.exp(-(s ** p_core))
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

for A in [100.0, 120.0, 130.0, 140.0, 145.0, 150.0]:
    cand = make_cand_super_gaussian(A_core=A)
    res = predict(cand, n_mc=4)
    diag = res.get("diagnostics", {})
    print(f"A={A:5.1f} | SCORE: {res.get('SCORE'):.6f} | Vm: {res.get('Vm_over_lambda_n_cubed'):.4f} | Q_id: {res.get('Q_ideal'):.1f} | Q_rob: {res.get('Q_robust_sigma3'):.1f} | drift: {res.get('cm_drift_over_a'):.4f} | max_ur: {diag.get('max_ur_nm'):.2f} | w_min: {diag.get('w_min_nm'):.2f}")
