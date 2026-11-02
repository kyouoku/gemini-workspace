#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, solve_physics_v3
from eat.candidate.cavity_design import build_cavity

cand = build_cavity()
ok, viols, meta = check_gates(cand)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

rng = np.random.default_rng(20261102)
for s_idx in range(8):
    p_c = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_r = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    if s_idx == 3:
        # Seed 3
        # Let's see what solve_physics_v3 does
        diff = p_c[:, None, :] - p_c[None, :, :]
        dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist_mat, np.inf)
        nn_dists = np.min(dist_mat, axis=1)
        from eat.evaluators.v3.surrogate_v3 import _fit_reference_lattice_vec, _NG, _XS, _XX, _YY, _DX, _RR, _NEG_LAP_2D, EPS_GAN, EPS_AIR, DELTA_EPS, K0, SQRT3, CUBIC_LAMBDA_N_NM3
        import scipy.sparse as sp
        import scipy.sparse.linalg as spla
        
        a_ref, ref_sites = _fit_reference_lattice_vec(p_c, nn_dists)
        r0_mean = float(np.mean(p_r))
        cell_area_hex = (SQRT3 / 2.0) * (a_ref ** 2)
        f_bulk = min(0.70, math.pi * (r0_mean ** 2) / cell_area_hex)
        sigma_p = max(280.0, 1.65 * a_ref)
        inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
        norm_g = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)
        h_areas = math.pi * (p_r ** 2)
        wx = np.exp(-((p_c[:, 0:1] - _XS[None, :]) ** 2) * inv_2sig2)
        wy = np.exp(-((p_c[:, 1:2] - _XS[None, :]) ** 2) * inv_2sig2)
        fill_grid = np.einsum("h,hx,hy->xy", h_areas * norm_g, wx, wy)
        fill_grid = np.clip(fill_grid, 0.0, 0.65)
        eps_grid = (1.0 - fill_grid) * EPS_GAN + fill_grid * EPS_AIR
        r_holes = np.hypot(p_c[:, 0], p_c[:, 1])
        max_hole_r = float(np.max(r_holes))
        mirror_inner_r = min(850.0, 0.45 * max_hole_r)
        mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_ref)
        mirror_mask = (_RR >= mirror_inner_r) & (_RR <= mirror_outer_r)
        mean_mirror_f = float(np.mean(fill_grid[mirror_mask]))
        pot_grid = np.where(
            _RR <= mirror_outer_r,
            18.0 * (fill_grid - mean_mirror_f),
            0.65 + 0.0025 * (_RR - mirror_outer_r),
        )
        alpha_kin = 2.40 * ((_DX / 180.0) ** 2)
        v_in = pot_grid[1:-1, 1:-1].ravel()
        h_mat = alpha_kin * _NEG_LAP_2D + sp.diags(v_in, 0, format="csr")
        evals, evecs = spla.eigsh(h_mat, k=3, which="SA", tol=1e-4)
        order = np.argsort(evals)
        psi0 = np.zeros((_NG, _NG), dtype=np.float64)
        psi0[1:-1, 1:-1] = evecs[:, order[0]].reshape(_NG - 2, _NG - 2)
        psi0 /= max(1e-12, float(np.linalg.norm(psi0)))
        cell_area = _DX * _DX
        amp2 = psi0 * psi0
        u_grid = eps_grid * amp2
        total_energy = float(np.sum(u_grid) * cell_area)
        x_cm = float(np.sum(_XX * u_grid) * cell_area / max(1e-12, total_energy))
        y_cm = float(np.sum(_YY * u_grid) * cell_area / max(1e-12, total_energy))

        # Boundary pert
        disp_vec = p_c - ref_sites
        r_ref = np.hypot(ref_sites[:, 0], ref_sites[:, 1])
        valid_r = r_ref > 1.0
        dr_rad = np.zeros(len(p_c), dtype=np.float64)
        dr_rad[valid_r] = (disp_vec[valid_r, 0] * ref_sites[valid_r, 0] + disp_vec[valid_r, 1] * ref_sites[valid_r, 1]) / r_ref[valid_r]
        core_w = np.exp(-((r_ref / (3.2 * a_ref)) ** 2))
        mean_rad_disp = float(np.sum(np.abs(dr_rad) * core_w) / max(1e-9, np.sum(core_w)))
        confine_ratio = min(0.35, mean_rad_disp / a_ref)
        w0_lat = a_ref * (2.60 - 3.20 * confine_ratio)
        w0_lat = max(1.35 * a_ref, min(3.20 * a_ref, w0_lat))
        xi_pol = 2.0 * EPS_AIR / (EPS_GAN + EPS_AIR)
        r2_ref = ref_sites[:, 0] ** 2 + ref_sites[:, 1] ** 2
        u2_0 = r2_ref / (w0_lat * w0_lat)
        i0_h = np.exp(-u2_0)
        grad_i0_x = -(2.0 * ref_sites[:, 0] / (w0_lat * w0_lat)) * i0_h
        grad_i0_y = -(2.0 * ref_sites[:, 1] / (w0_lat * w0_lat)) * i0_h
        dx_h = p_c[:, 0] - ref_sites[:, 0]
        dy_h = p_c[:, 1] - ref_sites[:, 1]
        dr_size = p_r - r0_mean
        du0_shift = -math.pi * (p_r ** 2) * (dx_h * grad_i0_x + dy_h * grad_i0_y)
        du0_rad = -2.0 * math.pi * p_r * dr_size * i0_h
        du0 = DELTA_EPS * xi_pol * (du0_shift + du0_rad)
        e_cell0 = cell_area_hex * ((1.0 - f_bulk) * EPS_GAN + f_bulk * EPS_AIR * xi_pol) * i0_h
        arg_w = np.clip((0.55 * du0 * cell_area_hex) / np.maximum(e_cell0, 1e-12), -3.5, 3.5)
        w_corr = e_cell0 * np.exp(-arg_w)
        w_tot = float(np.sum(w_corr))
        cx_p = float(np.sum(w_corr * p_c[:, 0]) / max(w_tot, 1e-9))
        cy_p = float(np.sum(w_corr * p_c[:, 1]) / max(w_tot, 1e-9))
        print(f"x_cm={x_cm:.2f}, y_cm={y_cm:.2f}, cx_p={cx_p:.2f}, cy_p={cy_p:.2f}")
        print(f"0.5*(x_cm+cx_p)={0.5*(x_cm+cx_p):.2f}, 0.5*(y_cm+cy_p)={0.5*(y_cm+cy_p):.2f}")
        print(f"r_cm = {math.hypot(0.5*(x_cm+cx_p), 0.5*(y_cm+cy_p)):.2f}")
