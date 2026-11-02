import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.test_three_families import build_adiabatic_cubic_taper

for Rc in [600.0, 700.0, 750.0, 800.0, 850.0, 950.0]:
    for A in [150.0, 175.0, 190.0, 210.0, 225.0]:
        c = build_adiabatic_cubic_taper(A_cubic=A, R_c=Rc, ellipticity=1.12)
        ok, _, meta = s3.check_gates(c)
        sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], meta['a_eff_nm'])
        res = s3.predict(c, n_mc=4)
        print(f"Rc={Rc:5.0f} A={A:5.1f} | SCORE={res['SCORE']:.6f} Vm={res['Vm_over_lambda_n_cubed']:.3f} Q_id={res['Q_ideal']:5.1f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} mur={sol['max_ur_nm']:.2f}")
