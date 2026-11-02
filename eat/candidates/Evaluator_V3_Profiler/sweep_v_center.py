import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity_params(a_nm, r0_nm, t_nm, A_nm, sigma_d, p, max_radius_nm=2400.0):
    holes = []
    n_rings = 14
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

print("Sweeping sigma_d and p at a=197.0, A=165.0:")
for sigma_d in [300.0, 350.0, 400.0, 450.0, 500.0, 550.0, 600.0]:
    for p in [1.5, 1.8, 2.0, 2.2, 2.5]:
        d = make_cavity_params(197.0, 39.0, 150.0, 165.0, sigma_d, p)
        gate_ok, viol, meta = surrogate_v3.check_gates(d)
        if not gate_ok:
            continue
        coords = meta["coords"]
        radii = meta["radii"]
        a_ref, nn = surrogate_v3._fit_reference_lattice_vec(coords, meta["nn_dists"])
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

        v_center = pot_grid[30, 30]
        min_idx = np.unravel_index(np.argmin(pot_grid), pot_grid.shape)
        v_min = pot_grid[min_idx]
        r_min = np.hypot(surrogate_v3._XS[min_idx[0]], surrogate_v3._XS[min_idx[1]])
        is_center_min = (r_min < 150.0)

        # Let's also check max_ur and w_min
        disp_vec = coords - nn # approximate
        r_ref = np.hypot(coords[:, 0], coords[:, 1])
        u_max = np.max(np.hypot(coords[:, 0] - coords[0, 0], coords[:, 1] - coords[0, 1])) # placeholder
        res_quick = surrogate_v3.solve_physics_v3(coords, radii, meta["t_nm"], meta["a_eff_nm"])
        max_ur = res_quick["max_ur_nm"]

        if is_center_min:
            print(f"--> CENTER MIN! sd={sigma_d}, p={p} | V_ctr={v_center:.4f}, V_min={v_min:.4f}, r_min={r_min:.1f} | max_ur={max_ur:.2f}, Q_ideal={res_quick['Q_ideal']:.1f}, w_min={meta['w_min_nm']:.2f}")
        else:
            if p in [1.5, 2.2]:
                print(f"    sd={sigma_d}, p={p} | V_ctr={v_center:.4f}, V_min={v_min:.4f}, r_min={r_min:.1f} (PERIPHERAL) | max_ur={max_ur:.2f}")
