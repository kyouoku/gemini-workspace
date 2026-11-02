import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3
from sweep import make_cavity

def debug_seed4(A):
    cand = make_cavity(A=A, p=1.521, sigma_d=502.0)
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]

    rng = np.random.default_rng(20261102)
    for s_idx in range(5): # run up to seed 4
        p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        if s_idx == 4:
            res_p = solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
            print(f"=== A={A:.2f} Seed 4 Detail ===")
            for k, v in res_p.items():
                print(f"  {k}: {v}")

debug_seed4(182.00)
debug_seed4(182.01)
debug_seed4(182.02)
debug_seed4(182.03)
debug_seed4(182.04)
debug_seed4(182.05)
