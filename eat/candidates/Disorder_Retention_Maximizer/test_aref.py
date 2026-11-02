#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3, _fit_reference_lattice_vec

def main():
    from eat.candidate.cavity_design import build_cavity
    cand = build_cavity()
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]

    rng = np.random.default_rng(20261102)
    for s_idx in range(8):
        p_c = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_r = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        res = solve_physics_v3(p_c, p_r, t_nm, a_eff)
        diff = p_c[:, None, :] - p_c[None, :, :]
        dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist_mat, np.inf)
        nn_dists = np.min(dist_mat, axis=1)
        a_ref, ref_sites = _fit_reference_lattice_vec(p_c, nn_dists)
        print(f"Seed {s_idx}: a_ref={a_ref:.3f}, r_cm={res['r_cm_nm']:.2f}, drift={res['r_cm_nm']/a_eff:.4f}")

if __name__ == "__main__":
    main()
