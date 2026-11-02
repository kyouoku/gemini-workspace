import sys
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))
sys.path.insert(0, str(repo_root / "eat" / "candidate"))

import surrogate_v3
import cavity_design

cand = cavity_design.build_cavity()
gate_ok, _, meta = surrogate_v3.check_gates(cand)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

rng = np.random.default_rng(20261102)
p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)

# Let's inspect internal solve_physics_v3 step by step
nn_dists = None
if nn_dists is None:
    diff = p_coords[:, None, :] - p_coords[None, :, :]
    dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
    np.fill_diagonal(dist_mat, np.inf)
    nn_dists = np.min(dist_mat, axis=1)

a_ref, ref_sites = surrogate_v3._fit_reference_lattice_vec(p_coords, nn_dists)
print(f"a_ref: {a_ref:.4f}")

# PDE solve
sigma_p = max(280.0, 1.65 * a_ref)
inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
norm_g = 1.0 / (2.0 * np.pi * sigma_p * sigma_p)
h_areas = np.pi * (p_radii ** 2)

wx = np.exp(-((p_coords[:, 0:1] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
wy = np.exp(-((p_coords[:, 1:2] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
fill_grid = np.einsum("h,hx,hy->xy", h_areas * norm_g, wx, wy)
fill_grid = np.clip(fill_grid, 0.0, 0.65)
eps_grid = (1.0 - fill_grid) * surrogate_v3.EPS_GAN + fill_grid * surrogate_v3.EPS_AIR

r_holes = np.hypot(p_coords[:, 0], p_coords[:, 1])
max_hole_r = float(np.max(r_holes))
mirror_inner_r = min(850.0, 0.45 * max_hole_r)
mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_ref)

mirror_mask = (surrogate_v3._RR >= mirror_inner_r) & (surrogate_v3._RR <= mirror_outer_r)
f_bulk = min(0.70, np.pi * (np.mean(p_radii) ** 2) / ((surrogate_v3.SQRT3 / 2.0) * (a_ref ** 2)))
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
print(f"PDE x_cm: {x_cm:.2f}, y_cm: {y_cm:.2f}, hypot: {np.hypot(x_cm, y_cm):.2f}")
print(f"PDE evals: {evals}")

# Check where max of amp2 is
idx_max = np.unravel_index(np.argmax(amp2), amp2.shape)
print(f"psi0 peak at grid [{idx_max[0]}, {idx_max[1]}]: x = {surrogate_v3._XS[idx_max[0]]:.1f}, y = {surrogate_v3._XS[idx_max[1]]:.1f}")

# Check min of pot_grid
idx_pot_min = np.unravel_index(np.argmin(pot_grid), pot_grid.shape)
print(f"pot_grid min at grid [{idx_pot_min[0]}, {idx_pot_min[1]}]: x = {surrogate_v3._XS[idx_pot_min[0]]:.1f}, y = {surrogate_v3._XS[idx_pot_min[1]]:.1f}, val = {pot_grid[idx_pot_min]:.4f}")
print(f"pot_grid at center [30, 30]: val = {pot_grid[30, 30]:.4f}")

# Also check cx_p, cy_p
confine_ratio = min(0.35, np.sum(np.abs(p_coords - ref_sites)) / len(p_coords) / a_ref) # approximate
w0_lat = a_ref * (2.60 - 3.20 * confine_ratio)
xi_pol = 2.0 * surrogate_v3.EPS_AIR / (surrogate_v3.EPS_GAN + surrogate_v3.EPS_AIR)
r2_ref = ref_sites[:, 0] ** 2 + ref_sites[:, 1] ** 2
u2_0 = r2_ref / (w0_lat * w0_lat)
i0_h = np.exp(-u2_0)
grad_i0_x = -(2.0 * ref_sites[:, 0] / (w0_lat * w0_lat)) * i0_h
grad_i0_y = -(2.0 * ref_sites[:, 1] / (w0_lat * w0_lat)) * i0_h
dx_h = p_coords[:, 0] - ref_sites[:, 0]
dy_h = p_coords[:, 1] - ref_sites[:, 1]
dr_size = p_radii - np.mean(p_radii)
du0_shift = -np.pi * (p_radii ** 2) * (dx_h * grad_i0_x + dy_h * grad_i0_y)
du0_rad = -2.0 * np.pi * p_radii * dr_size * i0_h
du0 = surrogate_v3.DELTA_EPS * xi_pol * (du0_shift + du0_rad)
cell_area_hex = (surrogate_v3.SQRT3 / 2.0) * (a_ref ** 2)
e_cell0 = cell_area_hex * ((1.0 - f_bulk) * surrogate_v3.EPS_GAN + f_bulk * surrogate_v3.EPS_AIR * xi_pol) * i0_h
arg_w = np.clip((0.55 * du0 * cell_area_hex) / np.maximum(e_cell0, 1e-12), -3.5, 3.5)
w_corr = e_cell0 * np.exp(-arg_w)
w_tot = float(np.sum(w_corr))
cx_p = float(np.sum(w_corr * p_coords[:, 0]) / max(w_tot, 1e-9))
cy_p = float(np.sum(w_corr * p_coords[:, 1]) / max(w_tot, 1e-9))
print(f"Pert cx_p: {cx_p:.2f}, cy_p: {cy_p:.2f}, hypot: {np.hypot(cx_p, cy_p):.2f}")
