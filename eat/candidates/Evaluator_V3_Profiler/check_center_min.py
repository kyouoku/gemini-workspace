import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_larger_r import make_cavity_full

for A in [150.0, 180.0, 200.0, 220.0, 250.0, 280.0]:
    for sd in [500.0, 550.0, 600.0, 650.0]:
        for r0 in [35.0, 38.0, 39.0]:
            d = make_cavity_full(197.0, r0, 150.0, A, sd, 2.2, max_radius_nm=2000.0)
            gate_ok, viol, meta = surrogate_v3.check_gates(d)
            if not gate_ok:
                continue
            w_min = meta["w_min_nm"]
            
            # Check pot_grid at center
            coords = meta["coords"]
            radii = meta["radii"]
            a_ref, _ = surrogate_v3._fit_reference_lattice_vec(coords, meta["nn_dists"])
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
            v_ctr = pot_grid[30, 30]
            v_min = np.min(pot_grid)
            min_idx = np.unravel_index(np.argmin(pot_grid), pot_grid.shape)
            r_min = np.hypot(surrogate_v3._XS[min_idx[0]], surrogate_v3._XS[min_idx[1]])
            if r_min < 100:
                print(f"CENTER MIN! A={A}, sd={sd}, r0={r0} | w_min={w_min:.2f} nm | V_ctr={v_ctr:.4f}, V_min={v_min:.4f}")
            else:
                if A in [200.0, 250.0] and sd == 550.0 and r0 == 39.0:
                    print(f"Peripheral min: A={A}, sd={sd}, r0={r0} | w_min={w_min:.2f} nm | V_ctr={v_ctr:.4f}, V_min={v_min:.4f}, r_min={r_min:.1f}")
