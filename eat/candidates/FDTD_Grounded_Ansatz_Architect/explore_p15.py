import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_p15_cand(a_nm=192.5, r0_nm=39.0, t_nm=150.0, p=1.50, sigma_d=500.0, A=160.0, R_max=1650.0):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max:
                continue
            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

for a_try in [191.0, 192.0, 192.5, 193.0]:
    for A_try in [155.0, 160.0, 165.0, 170.0, 175.0]:
        c = build_p15_cand(a_nm=a_try, A=A_try)
        ok, viols, meta = s3.check_gates(c)
        if not ok: continue
        a_ref, _ = s3._fit_reference_lattice_vec(meta['coords'], meta['nn_dists'])
        sol = s3.solve_physics_v3(meta['coords'], meta['radii'], meta['t_nm'], a_ref)
        mur = sol['max_ur_nm']
        vm = sol['Vm_over_lambda_n_cubed']
        if a_ref < 194.0 and mur < 66.0:
            res = s3.predict(c, n_mc=8)
            print(f"a={a_try:5.1f} A={A_try:5.1f} | a_ref={a_ref:.2f} mur={mur:.2f} | Vm={res['Vm_over_lambda_n_cubed']:.4f} drift={res['cm_drift_over_a']:.4f} dVm={res['dVm_rel_sigma3nm']:.4f} Q_id={res['Q_ideal']:.1f} SCORE={res['SCORE']:.6f}")
