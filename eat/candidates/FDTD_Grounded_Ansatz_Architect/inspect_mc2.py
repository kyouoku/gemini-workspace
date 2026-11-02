import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.optimize_ansatz import build_candidate_variant

c = build_candidate_variant(ansatz_type='cubic', R_c=1200.0, ellipticity=1.00, A=170.0, a_nm=193.8)
gate_ok, _, meta = s3.check_gates(c)
coords = meta['coords']
radii = meta['radii']
a_eff = meta['a_eff_nm']

rng = np.random.default_rng(20261102)
# Let's inspect MC 2
for i in range(8):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    res_p = s3.solve_physics_v3(p_coords, p_radii, meta['t_nm'], a_eff)
    print(f"MC {i}: r_cm_nm={res_p['r_cm_nm']:.2f}, Vm={res_p['Vm_over_lambda_n_cubed']:.3f}, Vm_pde={res_p['Vm_pde_norm']:.3f}, Vm_pert={res_p['Vm_pert_norm']:.3f}")
