import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.optimize_ansatz import build_candidate_variant

for max_r in [1600.0, 1800.0, 2000.0, 2200.0, 2400.0, 2480.0]:
    for A_try in [170.0, 185.0, 195.0, 210.0, 225.0]:
        c = build_candidate_variant(ansatz_type='cubic', R_c=1050.0, ellipticity=1.00, A=A_try, a_nm=193.8, max_radius_nm=max_r)
        c['holes_nm'] = [h for h in c['holes_nm'] if np.hypot(h[0], h[1]) <= max_r]
        ok, viols, meta = s3.check_gates(c)
        if not ok:
            continue
        res = s3.predict(c, n_mc=8)
        print(f"max_r={max_r:4.0f} A={A_try:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.3f} Q_id={res['Q_ideal']:.1f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f}")
