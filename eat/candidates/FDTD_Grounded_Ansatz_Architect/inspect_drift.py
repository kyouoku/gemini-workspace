import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import math
import numpy as np
import eat.evaluators.v3.surrogate_v3 as surrogate_v3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.explore_ansatz import make_cand_super_gaussian

cand = make_cand_super_gaussian(A_core=145.0)
gate_ok, _, meta = surrogate_v3.check_gates(cand)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

def detailed_solve(p_coords, p_radii, t_nm, a_eff):
    diff = p_coords[:, None, :] - p_coords[None, :, :]
    dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
    np.fill_diagonal(dist_mat, np.inf)
    nn_dists = np.min(dist_mat, axis=1)

    a_ref, ref_sites = surrogate_v3._fit_reference_lattice_vec(p_coords, nn_dists)
    r0_mean = float(np.mean(p_radii))
    cell_area_hex = (surrogate_v3.SQRT3 / 2.0) * (a_ref ** 2)
    f_bulk = min(0.70, math.pi * (r0_mean ** 2) / cell_area_hex)

    sigma_p = max(280.0, 1.65 * a_ref)
    inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
    norm_g = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)
    h_areas = math.pi * (p_radii ** 2)

    wx = np.exp(-((p_coords[:, 0:1] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
    wy = np.exp(-((p_coords[:, 1:2] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
    fill_grid = np.einsum("h,hx,hy->xy", h_areas * norm_g, wx, wy)
    fill_grid = np.clip(fill_grid, 0.0, 0.65)
    eps_grid = (1.0 - fill_grid) * surrogate_v3.EPS_GAN + fill_grid * surrogate_v3.EPS_AIR

    r_holes = np.hypot(p_coords[:, 0], p_coords[:, 1])
    max_hole_r = float(np.max(r_holes)) if len(r_holes) > 0 else 1800.0
    mirror_inner_r = min(850.0, 0.45 * max_hole_r)
    mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_ref)

    mirror_mask = (surrogate_v3._RR >= mirror_inner_r) & (surrogate_v3._RR <= mirror_outer_r)
    mean_mirror_f = float(np.mean(fill_grid[mirror_mask])) if np.any(mirror_mask) else f_bulk

    pot_grid = np.where(
        surrogate_v3._RR <= mirror_outer_r,
        18.0 * (fill_grid - mean_mirror_f),
        0.65 + 0.0025 * (surrogate_v3._RR - mirror_outer_r),
    )

    alpha_kin = 2.40 * ((surrogate_v3._DX / 180.0) ** 2)
    v_in = pot_grid[1:-1, 1:-1].ravel()
    h_mat = alpha_kin * surrogate_v3._NEG_LAP_2D + surrogate_v3.sp.diags(v_in, 0, format="csr")

    evals, evecs = surrogate_v3.spla.eigsh(h_mat, k=3, which="SA", tol=1e-4)
    order = np.argsort(evals)
    evals = evals[order]
    evecs = evecs[:, order]

    psi0 = np.zeros((surrogate_v3._NG, surrogate_v3._NG), dtype=np.float64)
    psi0[1:-1, 1:-1] = evecs[:, 0].reshape(surrogate_v3._N_IN, surrogate_v3._N_IN)
    psi0 /= max(1e-12, float(np.linalg.norm(psi0)))

    cell_area = surrogate_v3._DX * surrogate_v3._DX
    amp2 = psi0 * psi0
    u_grid = eps_grid * amp2
    total_energy = float(np.sum(u_grid) * cell_area)

    x_cm = float(np.sum(surrogate_v3._XX * u_grid) * cell_area / max(1e-12, total_energy))
    y_cm = float(np.sum(surrogate_v3._YY * u_grid) * cell_area / max(1e-12, total_energy))

    # Boundary pert
    disp_vec = p_coords - ref_sites
    r_ref = np.hypot(ref_sites[:, 0], ref_sites[:, 1])
    valid_r = r_ref > 1.0
    dr_rad = np.zeros(len(p_coords), dtype=np.float64)
    dr_tan = np.zeros(len(p_coords), dtype=np.float64)
    dr_rad[valid_r] = (disp_vec[valid_r, 0] * ref_sites[valid_r, 0] + disp_vec[valid_r, 1] * ref_sites[valid_r, 1]) / r_ref[valid_r]
    dr_tan[valid_r] = (-disp_vec[valid_r, 0] * ref_sites[valid_r, 1] + disp_vec[valid_r, 1] * ref_sites[valid_r, 0]) / r_ref[valid_r]
    core_w = np.exp(-((r_ref / (3.2 * a_ref)) ** 2))
    mean_rad_disp = float(np.sum(np.abs(dr_rad) * core_w) / max(1e-9, np.sum(core_w)))

    confine_ratio = min(0.35, mean_rad_disp / a_ref)
    w0_lat = a_ref * (2.60 - 3.20 * confine_ratio)
    w0_lat = max(1.35 * a_ref, min(3.20 * a_ref, w0_lat))

    xi_pol = 2.0 * surrogate_v3.EPS_AIR / (surrogate_v3.EPS_GAN + surrogate_v3.EPS_AIR)
    r2_ref = ref_sites[:, 0] ** 2 + ref_sites[:, 1] ** 2
    u2_0 = r2_ref / (w0_lat * w0_lat)
    i0_h = np.exp(-u2_0)
    grad_i0_x = -(2.0 * ref_sites[:, 0] / (w0_lat * w0_lat)) * i0_h
    grad_i0_y = -(2.0 * ref_sites[:, 1] / (w0_lat * w0_lat)) * i0_h

    dx_h = p_coords[:, 0] - ref_sites[:, 0]
    dy_h = p_coords[:, 1] - ref_sites[:, 1]
    dr_size = p_radii - r0_mean

    du0_shift = -math.pi * (p_radii ** 2) * (dx_h * grad_i0_x + dy_h * grad_i0_y)
    du0_rad = -2.0 * math.pi * p_radii * dr_size * i0_h
    du0 = surrogate_v3.DELTA_EPS * xi_pol * (du0_shift + du0_rad)
    e_cell0 = cell_area_hex * ((1.0 - f_bulk) * surrogate_v3.EPS_GAN + f_bulk * surrogate_v3.EPS_AIR * xi_pol) * i0_h

    arg_w = np.clip((0.55 * du0 * cell_area_hex) / np.maximum(e_cell0, 1e-12), -3.5, 3.5)
    w_corr = e_cell0 * np.exp(-arg_w)
    w_tot = float(np.sum(w_corr))
    cx_p = float(np.sum(w_corr * p_coords[:, 0]) / max(w_tot, 1e-9))
    cy_p = float(np.sum(w_corr * p_coords[:, 1]) / max(w_tot, 1e-9))

    return x_cm, y_cm, cx_p, cy_p, evals

x_cm, y_cm, cx_p, cy_p, evals = detailed_solve(coords, radii, t_nm, a_eff)
print(f"IDEAL: x_cm={x_cm:.2f}, y_cm={y_cm:.2f}, cx_p={cx_p:.2f}, cy_p={cy_p:.2f}")

rng = np.random.default_rng(20261102)
for i in range(2):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    x_cm, y_cm, cx_p, cy_p, evals = detailed_solve(p_coords, p_radii, t_nm, a_eff)
    print(f"Pert {i}: x_cm={x_cm:.2f}, y_cm={y_cm:.2f}, cx_p={cx_p:.2f}, cy_p={cy_p:.2f}")
