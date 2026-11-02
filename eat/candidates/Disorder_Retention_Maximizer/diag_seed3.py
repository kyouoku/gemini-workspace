#!/usr/bin/env python3
"""Detailed diagnostic of Seed 3 in surrogate_v3."""
import math
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3, _XS, _XX, _YY, _DX

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm=197.00, r0_nm=39.20, t_nm=150.00, p=1.521, sigma_d=502.00, A=182.00, R_max_nm=1650.00):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max_nm:
                continue

            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "name": "cand",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

def analyze_seed3(cand):
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]
    nn_dists = meta["nn_dists"]

    rng = np.random.default_rng(20261102)
    for s_idx in range(4):
        p_c = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_r = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        if s_idx == 3:
            # This is seed 3!
            # Let's inspect solve_physics_v3 step by step
            res = solve_physics_v3(p_c, p_r, t_nm, a_eff)
            print(f"Seed 3 results: r_cm={res['r_cm_nm']:.2f} nm, drift={res['r_cm_nm']/a_eff:.4f}")
            print(f"Diagnostics: Q={res['Q_ideal']:.1f}, sig_env={res['sig_env_nm']:.1f}, mean_rad_disp={res['mean_rad_disp_nm']:.2f}")

if __name__ == "__main__":
    analyze_seed3(make_cavity())
