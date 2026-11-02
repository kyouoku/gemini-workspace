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

design = make_cavity(197.0, 39.0, 150.0, 160.0, 550.0, 2.2)
gate_ok, _, meta = surrogate_v3.check_gates(design)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

ideal = surrogate_v3.solve_physics_v3(coords, radii, t_nm, a_eff)
print(f"Ideal: r_cm_nm = {ideal['r_cm_nm']:.2f}")

rng = np.random.default_rng(20261102)
for i in range(4):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    res_p = surrogate_v3.solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
    print(f"MC {i}: r_cm_nm = {res_p['r_cm_nm']:.2f}, cm_drift = {res_p['r_cm_nm']/a_eff:.4f}")
