import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from inspect_drift import make_cavity

design = make_cavity(197.0, 39.0, 150.0, 160.0, 550.0, 2.2)
gate_ok, _, meta = surrogate_v3.check_gates(design)
coords = meta["coords"]
radii = meta["radii"]
t_nm = meta["t_nm"]
a_eff = meta["a_eff_nm"]

rng = np.random.default_rng(20261102)
for i in range(4):
    p_coords = coords + rng.normal(0.0, 3.0, size=coords.shape)
    p_radii = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 22.0, None)
    
    # Run PDE manually
    diff = p_coords[:, None, :] - p_coords[None, :, :]
    dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
    np.fill_diagonal(dist_mat, np.inf)
    nn_dists = np.min(dist_mat, axis=1)
    a_ref, ref_sites = surrogate_v3._fit_reference_lattice_vec(p_coords, nn_dists)
    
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

    # For each of the 3 eigenvectors, check centroid
    for m in range(3):
        psi = np.zeros((surrogate_v3._NG, surrogate_v3._NG), dtype=np.float64)
        psi[1:-1, 1:-1] = evecs[:, m].reshape(surrogate_v3._N_IN, surrogate_v3._N_IN)
        psi /= max(1e-12, float(np.linalg.norm(psi)))
        amp2 = psi * psi
        u_grid = eps_grid * amp2
        tot_e = float(np.sum(u_grid))
        xm = float(np.sum(surrogate_v3._XX * u_grid) / tot_e)
        ym = float(np.sum(surrogate_v3._YY * u_grid) / tot_e)
        rm = math.hypot(xm, ym)
        print(f"MC {i} mode {m}: eval = {evals[m]:.5f}, r_cm = {rm:.1f} nm (x={xm:.1f}, y={ym:.1f})")
