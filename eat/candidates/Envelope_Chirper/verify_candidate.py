import json
import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity():
    a_nm = 197.0
    r0_nm = 38.50
    t_nm = 150.0
    max_radius_nm = 2000.0

    A_nm = 200.0
    sigma_d_nm = 650.0
    p_power = 2.2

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
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "super_gaussian_chirp_ansatz_v2",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Fabrication Gates: ok={ok}, msg={msg}")
assert ok, f"Gates failed: {msg}"

score, metrics = official_eval.evaluate_surrogate(cand, geom)
print(f"OFFICIAL SCORE: {score:.6f}")
print(json.dumps(metrics, indent=2))
