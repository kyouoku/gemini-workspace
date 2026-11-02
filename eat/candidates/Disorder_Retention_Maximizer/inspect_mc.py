#!/usr/bin/env python3
"""Inspect individual Monte Carlo seeds for A=182.0, 182.2, 182.4, etc."""
import math
import sys
from pathlib import Path

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3
import numpy as np

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm=197.00, r0_nm=39.20, t_nm=150.00, p=1.521, sigma_d=502.00, A=182.00, R_max_nm=1650.00, n_rings=12):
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

    return {
        "name": "cand",
        "ansatz_family": "Dual-Regime Peak-Q Super-Gaussian",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm, "r0_nm": r0_nm, "t_nm": t_nm, "p": p, "sigma_d": sigma_d, "A": A, "R_max_nm": R_max_nm, "n_holes": len(holes),
        },
    }

def inspect_seeds(A_val, r0_val=39.20, sd_val=502.0, p_val=1.521):
    cand = make_cavity(A=A_val, r0_nm=r0_val, sigma_d=sd_val, p=p_val)
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]
    nn_dists = meta["nn_dists"]

    ideal = solve_physics_v3(coords, radii, t_nm, a_eff, nn_dists=nn_dists)
    print(f"\n--- A={A_val}, r0={r0_val}, sd={sd_val}, p={p_val} ---")
    print(f"Ideal: Q={ideal['Q_ideal']:.1f}, Vm={ideal['Vm_over_lambda_n_cubed']:.4f}, max_ur={ideal['max_ur_nm']:.2f}")

    rng = np.random.default_rng(20261102)
    q_pert_list = []
    drift_list = []
    max_ur_list = []

    for seed_idx in range(8):
        p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        res_p = solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
        q_p = res_p["Q_ideal"]
        drift_p = res_p["r_cm_nm"] / max(1.0, a_eff)
        q_pert_list.append(q_p)
        drift_list.append(drift_p)
        max_ur_list.append(res_p["max_ur_nm"])
        print(f"  Seed {seed_idx}: Q={q_p:6.1f}, drift={drift_p:.4f}, max_ur={res_p['max_ur_nm']:.2f}, sig_env={res_p['sig_env_nm']:.1f}")

    q_sorted = sorted(q_pert_list)
    q_rob = q_sorted[1]
    print(f"Q_robust (2nd lowest): {q_rob:.1f}, Q_retention: {q_rob/ideal['Q_ideal']:.4f}, max drift: {max(drift_list):.4f}")

if __name__ == "__main__":
    for A in [181.8, 182.0, 182.1, 182.2, 182.3]:
        inspect_seeds(A)
