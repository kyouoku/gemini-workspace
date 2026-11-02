import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm, r0_nm, t_nm, A_nm, sigma_d, p):
    holes = []
    n_rings = 12
    max_radius_nm = 2000.0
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

print("=== Sweeping a in [196.0, 197.5] and max_ur near 73.2 nm ===")
# max_ur = A * s_max * exp(-s_max^p). For p=2.2, s_max = (1/p)^(1/p) = (1/2.2)^(1/2.2) = 0.4545^(0.4545) = 0.6978.
# u_max / A = 0.6978 * exp(-0.6978^2.2) = 0.6978 * exp(-0.4545) = 0.6978 * 0.6347 = 0.4429.
# So max_ur ~ 0.443 * A. To get max_ur = 73.2, A ~ 73.2 / 0.443 = 165.2 nm!

for a in [196.0, 196.5, 197.0, 197.5]:
    for A in [155.0, 160.0, 165.0, 166.0, 167.0, 170.0]:
        design = make_cavity(a, 39.0, 150.0, A, 550.0, 2.2)
        res = surrogate_v3.predict(design, n_mc=4)
        print(f"a={a:.1f}, A={A:.1f} | max_ur={res['diagnostics']['max_ur_nm']:.2f} | Q={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, Vm={res['Vm_over_lambda_n_cubed']:.4f}, cm_drift={res['cm_drift_over_a']:.4f}, SCORE={res['SCORE']:.6f}")
