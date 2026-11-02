import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_aniso_pinning import make_cavity_gen

print("=== Testing steep core profiles (small sigma_d) to deepen V_center ===")
# For each (p, sigma_d), calculate A such that max_ur = 73.2 nm
# u_max / A = s_max * exp(-s_max^p) where s_max = (1/p)^(1/p)

results = []
for p in [1.5, 1.8, 2.0, 2.2, 2.5, 2.8]:
    s_max = (1.0 / p) ** (1.0 / p)
    ratio = s_max * math.exp(-(s_max ** p))
    A_target = 73.2 / ratio
    for sd in [280.0, 320.0, 360.0, 400.0, 450.0]:
        d = make_cavity_gen(197.0, 39.0, 150.0, A_target, sd, sd, p, max_r=1800.0)
        gate_ok, viol, meta = surrogate_v3.check_gates(d)
        if not gate_ok:
            continue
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
        
        # Now run predict with 4 MC runs to check drift
        res = surrogate_v3.predict(d, n_mc=4)
        q = res["Q_ideal"]
        q_rob = res["Q_robust_sigma3"]
        ret = res["Q_retention"]
        drift = res["cm_drift_over_a"]
        score = res["SCORE"]
        max_ur = res["diagnostics"]["max_ur_nm"]
        w_min = meta["w_min_nm"]
        results.append((score, p, sd, A_target, v_ctr, v_min, r_min, max_ur, q, q_rob, ret, drift, w_min))
        print(f"p={p:.1f}, sd={sd:.0f}, A={A_target:.1f} | V_ctr={v_ctr:.4f}, V_min={v_min:.4f}, r_min={r_min:.1f} | max_ur={max_ur:.2f}, w_min={w_min:.1f} | Q={q:.1f}, ret={ret:.3f}, drift={drift:.4f} | SCORE={score:.6f}")

print("\n--- TOP 5 CONFIGURATIONS BY SCORE ---")
results.sort(key=lambda x: x[0], reverse=True)
for row in results[:5]:
    print(f"SCORE={row[0]:.6f} | p={row[1]:.1f}, sd={row[2]:.0f}, A={row[3]:.1f} | Q={row[8]:.1f}, Q_rob={row[9]:.1f}, ret={row[10]:.3f}, drift={row[11]:.4f}, w_min={row[12]:.1f}")
