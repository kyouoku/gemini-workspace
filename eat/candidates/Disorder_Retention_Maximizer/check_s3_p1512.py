#!/usr/bin/env python3
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

cand = make_cavity(p=1.5120, r0_nm=39.20, sigma_d=502.0, A=182.0)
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
    print(f"Seed {s_idx}: Q={res['Q_ideal']:.1f}, drift={res['r_cm_nm']/a_eff:.4f}")
