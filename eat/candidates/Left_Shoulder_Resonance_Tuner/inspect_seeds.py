import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3
from sweep import make_cavity

def inspect_seeds(A, p=1.521, sd=502.0):
    cand = make_cavity(A=A, p=p, sigma_d=sd)
    ok, viols, meta = check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff = meta["a_eff_nm"]
    nn_dists = meta["nn_dists"]
    
    ideal = solve_physics_v3(coords, radii, t_nm, a_eff, nn_dists=nn_dists)
    print(f"\n=== Inspection for A={A:.2f}, p={p:.3f}, sd={sd:.1f} ===")
    print(f"Ideal: Q={ideal['Q_ideal']:.2f}, max_ur={ideal['max_ur_nm']:.2f}, r_cm={ideal['r_cm_nm']:.2f}, Vm={ideal['Vm_over_lambda_n_cubed']:.4f}")
    
    rng = np.random.default_rng(20261102)
    q_pert_list = []
    max_ur_list = []
    cm_drift_list = []
    for s_idx in range(8):
        p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
        p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
        res_p = solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
        q_pert_list.append(res_p["Q_ideal"])
        max_ur_list.append(res_p["max_ur_nm"])
        cm_drift_list.append(res_p["r_cm_nm"] / a_eff)
        print(f"  Seed {s_idx}: Q={res_p['Q_ideal']:7.2f}, max_ur={res_p['max_ur_nm']:5.2f}, drift={res_p['r_cm_nm'] / a_eff:.4f}")

    sorted_q = sorted(q_pert_list)
    print(f"Sorted Q: {[round(q, 1) for q in sorted_q]}")
    print(f"Q_robust (index 1): {sorted_q[1]:.2f}")

inspect_seeds(182.00)
inspect_seeds(182.05)
inspect_seeds(182.10)
inspect_seeds(182.15)
inspect_seeds(182.20)
