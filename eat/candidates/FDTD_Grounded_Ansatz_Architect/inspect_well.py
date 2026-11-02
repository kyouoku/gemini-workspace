import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import numpy as np
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.optimize_ansatz import build_candidate_variant

for A_try in [170.0, 190.0, 210.0, 225.0, 230.0]:
    for Rc_try in [700.0, 900.0, 1050.0, 1200.0]:
        c = build_candidate_variant(ansatz_type='cubic', R_c=Rc_try, ellipticity=1.00, A=A_try, a_nm=193.8)
        ok, _, meta = s3.check_gates(c)
        coords = meta['coords']
        radii = meta['radii']
        a_eff = meta['a_eff_nm']
        r_holes = np.hypot(coords[:, 0], coords[:, 1])
        max_hole_r = float(np.max(r_holes))
        mirror_inner_r = min(850.0, 0.45 * max_hole_r)
        mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_eff)

        sigma_p = max(280.0, 1.65 * a_eff)
        inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
        norm_g = 1.0 / (2.0 * np.pi * sigma_p * sigma_p)
        h_areas = np.pi * (radii ** 2)

        wx = np.exp(-((coords[:, 0:1] - s3._XS[None, :]) ** 2) * inv_2sig2)
        wy = np.exp(-((coords[:, 1:2] - s3._XS[None, :]) ** 2) * inv_2sig2)
        fill_grid = np.einsum('h,hx,hy->xy', h_areas * norm_g, wx, wy)
        mirror_mask = (s3._RR >= mirror_inner_r) & (s3._RR <= mirror_outer_r)
        mean_mirror_f = float(np.mean(fill_grid[mirror_mask]))

        pot_grid = np.where(
            s3._RR <= mirror_outer_r,
            18.0 * (fill_grid - mean_mirror_f),
            0.65 + 0.0025 * (s3._RR - mirror_outer_r),
        )

        mid = s3._NG // 2
        sol = s3.solve_physics_v3(coords, radii, meta['t_nm'], a_eff)
        print(f"A={A_try:5.1f} Rc={Rc_try:6.1f} | pot(0)={pot_grid[mid, mid]:.3f} min_pot={np.min(pot_grid):.3f} | mur={sol['max_ur_nm']:.2f} | r_cm={sol['r_cm_nm']:.2f} | Vm={sol['Vm_over_lambda_n_cubed']:.3f}")
