import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.test_three_families import build_adiabatic_cubic_taper

c = build_adiabatic_cubic_taper(A_cubic=210.0, R_c=1100.0, ellipticity=1.12)
ok, _, meta = s3.check_gates(c)
coords = meta['coords']
radii = meta['radii']
t_nm = meta['t_nm']
a_eff = meta['a_eff_nm']

rng = np.random.default_rng(20261102)
for i in range(16):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    res_p = s3.solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
    print(f"MC {i:2d}: r_cm/a = {res_p['r_cm_nm']/a_eff:.4f} | Vm = {res_p['Vm_over_lambda_n_cubed']:.4f} | mur = {res_p['max_ur_nm']:.2f}")
