#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3, _fit_reference_lattice_vec
from eat.candidate.cavity_design import build_cavity

def make_cavity(A=182.0):
    d = build_cavity()
    # rebuild with A
    a_nm = 197.00
    r0_nm = 39.20
    t_nm = 150.00
    p = 1.521
    sigma_d = 502.00
    R_max_nm = 1650.00
    n_rings = 12
    SQRT3_2 = math.sqrt(3.0) / 2.0
    holes = []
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
    d["holes_nm"] = holes
    d["params"]["A"] = A
    return d

def inspect_seed4(A):
    cand = make_cavity(A)
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]

    rng = np.random.default_rng(20261102)
    for s_idx in range(5):
        p_c = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_r = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        if s_idx == 4:
            res = solve_physics_v3(p_c, p_r, t_nm, a_eff)
            print(f"A={A:.2f} Seed 4: Q={res['Q_ideal']:.2f}, max_ur={res['max_ur_nm']:.3f}, sig_env={res['sig_env_nm']:.2f}, "
                  f"rms_dis={res['rms_disorder_nm']:.3f}, lc_frac={res['fft_lc_frac']:.6f}, r_cm={res['r_cm_nm']:.2f}")

for A_val in np.linspace(181.95, 182.10, 16):
    inspect_seed4(A_val)
