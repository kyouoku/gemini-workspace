import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

# Why did the mode delocalize in MC runs?
# In MC runs, 3nm disorder was added to hole positions and radii.
# Let's test various ideas:
# 1. Anisotropic envelope (e.g. sigma_x != sigma_y as in Iterations 4-11)
# 2. Footprint radius max_radius_nm (e.g. 1800, 1900, 2000, 2100, 2200)
# 3. Intermediate sink / taper
# 4. Hole radius r0 (38.0, 39.0, 40.0)

def make_cavity_gen(a_nm, r0_nm, t_nm, A_nm, sx, sy, p, max_r=2000.0, alpha_in=0.0, rs_in=700.0, ss_in=130.0):
    holes = []
    n_rings = int(max_r / a_nm) + 2
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r:
                continue
            if r0 > 1e-4:
                s = math.hypot(x0 / sx, y0 / sy)
                u = A_nm * s * math.exp(-(s ** p))
                if alpha_in != 0.0:
                    cos2_th = (x0 * x0) / (r0 * r0)
                    w_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                    u *= (1.0 + alpha_in * cos2_th * w_in)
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

print("=== Investigating Anisotropic Envelopes and Footprint ===")
for max_r in [1800.0, 1900.0, 2000.0, 2100.0, 2200.0]:
    for sx, sy in [(550.0, 550.0), (538.0, 493.0), (450.0, 400.0)]:
        d = make_cavity_gen(197.0, 39.0, 150.0, 165.0, sx, sy, 2.2, max_r=max_r)
        res = surrogate_v3.predict(d, n_mc=4)
        print(f"max_r={max_r}, sx={sx}, sy={sy} | max_ur={res['diagnostics']['max_ur_nm']:.2f} | Q={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, ret={res['Q_retention']:.3f} | drift={res['cm_drift_over_a']:.4f}, SCORE={res['SCORE']:.6f}")
