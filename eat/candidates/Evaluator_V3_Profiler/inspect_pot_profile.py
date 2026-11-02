import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm, r0_nm, t_nm, A_nm, sigma_d, p):
    holes = []
    n_rings = 12
    max_radius_nm = 2000.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A_nm * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

design = make_cavity(197.0, 39.0, 150.0, 160.0, 550.0, 2.2)
gate_ok, _, meta = surrogate_v3.check_gates(design)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

# Inspect ideal pot_grid along radius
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

# Profile pot_grid vs r
r_profile = []
for ir in range(0, 31):
    r_val = surrogate_v3._XS[30 + ir]
    pot_val = pot_grid[30 + ir, 30] # along x axis
    r_profile.append((r_val, pot_val))

print("Radius (nm) vs Potential V(r):")
for r_val, pot_val in r_profile[::2]:
    print(f"  r = {r_val:6.1f} nm : V = {pot_val:8.4f}")

# Find global minimum of pot_grid
min_idx = np.unravel_index(np.argmin(pot_grid), pot_grid.shape)
print(f"Global min at x={surrogate_v3._XS[min_idx[0]]:.1f}, y={surrogate_v3._XS[min_idx[1]]:.1f}, V={pot_grid[min_idx]:.4f}")
print(f"Center V={pot_grid[30, 30]:.4f}")
print(f"mirror_outer_r: {mirror_outer_r:.1f} nm")
