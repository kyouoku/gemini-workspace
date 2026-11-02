import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_larger_r import make_cavity_full

d = make_cavity_full(197.0, 39.0, 150.0, 160.0, 550.0, 2.2, max_radius_nm=2400.0)
gate_ok, viol, meta = surrogate_v3.check_gates(d)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

rng = np.random.default_rng(20261102)
for i in range(4):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    res_p = surrogate_v3.solve_physics_v3(p_coords, p_radii, t_nm, a_eff)
    print(f"MC {i}: r_cm_nm = {res_p['r_cm_nm']:.2f}")

# Look at pot_grid
diff = coords[:, None, :] - coords[None, :, :]
dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
np.fill_diagonal(dist_mat, np.inf)
nn_dists = np.min(dist_mat, axis=1)
a_ref, ref_sites = surrogate_v3._fit_reference_lattice_vec(coords, nn_dists)

sigma_p = max(280.0, 1.65 * a_ref)
inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
norm_g = 1.0 / (2.0 * np.pi * sigma_p * sigma_p)
h_areas = np.pi * (radii ** 2)

wx = np.exp(-((coords[:, 0:1] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
wy = np.exp(-((coords[:, 1:2] - surrogate_v3._XS[None, :]) ** 2) * inv_2sig2)
fill_grid = np.einsum("h,hx,hy->xy", h_areas * norm_g, wx, wy)
fill_grid = np.clip(fill_grid, 0.0, 0.65)

r_holes = np.hypot(coords[:, 0], coords[:, 1])
max_hole_r = float(np.max(r_holes))
mirror_inner_r = min(850.0, 0.45 * max_hole_r)
mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_ref)

mirror_mask = (surrogate_v3._RR >= mirror_inner_r) & (surrogate_v3._RR <= mirror_outer_r)
f_bulk = min(0.70, np.pi * (np.mean(radii) ** 2) / ((surrogate_v3.SQRT3 / 2.0) * (a_ref ** 2)))
mean_mirror_f = float(np.mean(fill_grid[mirror_mask])) if np.any(mirror_mask) else f_bulk

pot_grid = np.where(
    surrogate_v3._RR <= mirror_outer_r,
    18.0 * (fill_grid - mean_mirror_f),
    0.65 + 0.0025 * (surrogate_v3._RR - mirror_outer_r),
)

min_idx = np.unravel_index(np.argmin(pot_grid), pot_grid.shape)
print(f"mirror_inner_r: {mirror_inner_r:.1f}, mirror_outer_r: {mirror_outer_r:.1f}")
print(f"Global min at x={surrogate_v3._XS[min_idx[0]]:.1f}, y={surrogate_v3._XS[min_idx[1]]:.1f}, V={pot_grid[min_idx]:.4f}")
print(f"Center V={pot_grid[30, 30]:.4f}")
print(f"V at mirror_outer_r: V={pot_grid[int(mirror_outer_r/73.33)+30, 30]:.4f}")
