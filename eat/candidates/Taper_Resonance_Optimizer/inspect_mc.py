#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3

def inspect_mc(cand_name, A, p):
    cand = make_cavity(A=A, p=p)
    _, _, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]
    nn_dists = meta["nn_dists"]

    ideal = solve_physics_v3(coords, radii, t_nm, a_eff, nn_dists=nn_dists)
    print(f"\n--- {cand_name} (A={A}, p={p}) ---")
    print(f"Ideal: max_ur={ideal['max_ur_nm']:.2f}, Q_ideal={ideal['Q_ideal']:.1f}")

    rng = np.random.default_rng(20261102)
    for i in range(8):
        p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        res_p = solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
        tc = math.exp(-((res_p['max_ur_nm'] - 73.2) / 3.2) ** 2)
        tb = math.exp(-((res_p['max_ur_nm'] - 82.5) / 14.0) ** 2)
        print(f"  MC seed {i}: max_ur={res_p['max_ur_nm']:.2f}, taper_core={tc:.4f}, taper_broad={tb:.4f}, Q={res_p['Q_ideal']:.1f}, drift={res_p['r_cm_nm']/a_eff:.4f}")

inspect_mc("Iter12 Champion", 182.10, 1.519)
inspect_mc("High-Q A=189, p=1.55", 189.0, 1.55)
inspect_mc("Moderate A=184, p=1.52", 184.0, 1.52)
inspect_mc("Moderate A=186, p=1.52", 186.0, 1.52)
