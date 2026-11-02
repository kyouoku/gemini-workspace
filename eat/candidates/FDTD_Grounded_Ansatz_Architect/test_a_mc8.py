import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.benchmark_final_ansatz import build_cavity_candidate

for Ac in [215.0, 218.0, 220.0, 222.0, 225.0, 228.0, 230.0]:
    c = build_cavity_candidate(A_cubic=Ac, R_c=1100.0, ellipticity=1.12, a_nm=193.95)
    res = s3.predict(c, n_mc=8)
    print(f"Ac={Ac:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.4f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} Q_rob={res['Q_robust_sigma3']:.1f}")
