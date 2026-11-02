import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.test_three_families import build_adiabatic_cubic_taper

for A in [195.0, 200.0, 205.0, 210.0, 215.0, 220.0, 225.0, 230.0]:
    c = build_adiabatic_cubic_taper(A_cubic=A, R_c=1100.0, ellipticity=1.12)
    res = s3.predict(c, n_mc=4)
    print(f"A={A:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.4f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} Q_rob={res['Q_robust_sigma3']:.1f}")
