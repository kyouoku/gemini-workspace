import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.test_three_families import build_adiabatic_cubic_taper

c = build_adiabatic_cubic_taper(A_cubic=225.0, R_c=1100.0, ellipticity=1.12, a_nm=193.95)
ok, viols, meta = s3.check_gates(c)
coords = meta['coords']
radii = meta['radii']
t_nm = meta['t_nm']
a_eff = meta['a_eff_nm']

sol = s3.solve_physics_v3(coords, radii, t_nm, a_eff)
print("mur:", sol['max_ur_nm'])
print("Vm:", sol['Vm_over_lambda_n_cubed'])
print("Q_ideal:", sol['Q_ideal'])
print("fft_lc_frac:", sol['fft_lc_frac'])
print("r_cm:", sol['r_cm_nm'])
