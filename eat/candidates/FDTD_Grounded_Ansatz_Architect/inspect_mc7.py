import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.benchmark_final_ansatz import build_cavity_candidate

c = build_cavity_candidate(A_cubic=225.0, R_c=1100.0, ellipticity=1.12, a_nm=193.95)
meta = s3.check_gates(c)[2]
coords = meta['coords']
radii = meta['radii']
t_nm = meta['t_nm']
a_eff = meta['a_eff_nm']

rng = np.random.default_rng(20261102)
for i in range(8):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    sol = s3.solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
    print(f"MC {i}: r_cm_nm={sol['r_cm_nm']:.2f}, r_cm/a={sol['r_cm_nm']/a_eff:.4f}, Vm={sol['Vm_over_lambda_n_cubed']:.4f}")
