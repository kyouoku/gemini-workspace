import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm, r0_nm, t_nm, A_nm, sigma_d, p, n_rings=12, max_radius_nm=2000.0):
    holes = []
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

print("Running baseline checks...")
# Check a few combinations
for a in [193.0, 193.8, 194.0, 195.0, 197.0]:
    for A in [50.0, 60.0, 70.0, 80.0, 100.0, 120.0]:
        design = make_cavity(a, 39.0, 150.0, A, 550.0, 2.2)
        res = surrogate_v3.predict(design, n_mc=2)
        q = res["Q_ideal"]
        vm = res["Vm_over_lambda_n_cubed"]
        score = res["SCORE"]
        max_ur = res["diagnostics"]["max_ur_nm"]
        print(f"a={a:.1f}, A={A:.1f} -> max_ur={max_ur:.2f}, Q={q:.1f}, Vm={vm:.4f}, SCORE={score:.6f}")
