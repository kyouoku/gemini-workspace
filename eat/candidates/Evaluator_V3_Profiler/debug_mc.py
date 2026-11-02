import sys
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))
sys.path.insert(0, str(repo_root / "eat" / "candidate"))

import surrogate_v3
import cavity_design

cand = cavity_design.build_cavity()
gate_ok, _, meta = surrogate_v3.check_gates(cand)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

ideal = surrogate_v3.solve_physics_v3(coords, radii, t_nm, a_eff)
print(f"Ideal: r_cm_nm = {ideal['r_cm_nm']:.2f}, max_ur = {ideal['max_ur_nm']:.2f}")

rng = np.random.default_rng(20261102)
for i in range(8):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    res_p = surrogate_v3.solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
    print(f"MC {i}: r_cm_nm = {res_p['r_cm_nm']:.2f}, cm_drift_over_a = {res_p['r_cm_nm']/a_eff:.4f}, Q_ideal = {res_p['Q_ideal']:.2f}, Vm = {res_p['Vm_over_lambda_n_cubed']:.4f}")
