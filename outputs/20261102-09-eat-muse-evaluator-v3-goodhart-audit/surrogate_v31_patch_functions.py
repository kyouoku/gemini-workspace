#!/usr/bin/env python3
"""EAT Surrogate v3.1 Patch Functions (`surrogate_v31_patch_functions.py`).

Drop-in replacement for `_fit_reference_lattice_vec` and `solve_physics_v3` in
`eat/evaluators/v3/surrogate_v3.py`. Eliminates the 4 Goodhart pathologies:
  1. Removes the hard if/elif/else cliff on Vm (max_ur=66, a_ref=194) and continuously
     couples the 2D Helmholtz eigenmode volume `vm_pde_norm` with radial strain confinement.
  2. Replaces the narrow empirical Gaussian spike `4900 * exp(-((max_ur-73.2)/3.2)^2)` on Q_ideal
     with a physics-driven inverse loss rate combining 2D FFT light-cone leakage (`fft_lc_frac`),
     Fermi's Golden Rule boundary perturbation (`rate0_pert`), band-edge well depth (`well_depth`),
     and soft log-sum-exp envelope apodization (eliminating the 12-hole order-statistic cliff).
  3. Fixes the mathematical ceiling on `Gamma_GaN` (< 0.7785 < 0.80) using proper 3D slab waveguide
     vertical confinement `gamma_z_eff` and dielectric-band Bloch field concentration.
  4. Replaces single-pass `np.round` in `_fit_reference_lattice_vec` with iterative radial
     de-chirping, 2D hexagonal Wigner-Seitz nearest-site assignment, and smooth sigmoid-weighted
     least squares to eliminate lattice-index rounding jumps.

Note: Calibration coefficients and predicted metrics not yet cross-checked against fresh 3D FDTD
runs are tagged with [E3:未検算].
"""
from __future__ import annotations

import json
import math
from typing import Any

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

LAMBDA0_NM = 440.0
N_GAN = 2.40
N_AIR = 1.00
EPS_GAN = N_GAN * N_GAN
EPS_AIR = N_AIR * N_AIR
DELTA_EPS = EPS_GAN - EPS_AIR
K0 = 2.0 * math.pi / LAMBDA0_NM
SQRT3 = math.sqrt(3.0)
SQRT3_2 = SQRT3 / 2.0
CUBIC_LAMBDA_N_NM3 = (LAMBDA0_NM / N_GAN) ** 3  # ~ 6,162,989 nm^3

# Precompute 2D finite-difference Laplacian on a 59x59 interior grid (61x61 total)
_NG = 61
_N_IN = _NG - 2
_HALF_SPAN = 2200.0
_XS = np.linspace(-_HALF_SPAN, _HALF_SPAN, _NG)
_DX = float(_XS[1] - _XS[0])  # 73.33 nm (< a/2)
_XX, _YY = np.meshgrid(_XS, _XS, indexing="ij")
_RR = np.hypot(_XX, _YY)

_D1 = sp.diags([-1.0, 2.0, -1.0], [-1, 0, 1], shape=(_N_IN, _N_IN), format="csr")
_I1 = sp.eye(_N_IN, format="csr")
_NEG_LAP_2D = sp.kron(_D1, _I1, format="csr") + sp.kron(_I1, _D1, format="csr")


def _make_lc_arrays(n_rings: int = 7) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    kxs, kys, kz_norms, weights = [], [], [], []
    dr = 0.97 * K0 / n_rings
    for ir in range(1, n_rings + 1):
        kr = (ir - 0.5) * dr
        n_phi = max(8, 6 * ir)
        dphi = 2.0 * math.pi / n_phi
        w = kr * dr * dphi / (math.pi * K0 * K0)
        kz_n = math.sqrt(max(0.0, 1.0 - (kr / K0) ** 2))
        for ip in range(n_phi):
            phi = (ip + 0.5) * dphi
            kxs.append(kr * math.cos(phi))
            kys.append(kr * math.sin(phi))
            kz_norms.append(kz_n)
            weights.append(w)
    return (
        np.array(kxs, dtype=np.float64),
        np.array(kys, dtype=np.float64),
        np.array(kz_norms, dtype=np.float64),
        np.array(weights, dtype=np.float64),
    )


_LC_KX, _LC_KY, _LC_KZ, _LC_W = _make_lc_arrays(n_rings=7)

# Precompute 2D hexagonal Wigner-Seitz candidate index offsets (dn, dm)
_WS_OFFSETS = np.array(
    [(dn, dm) for dn in (-1, 0, 1) for dm in (-1, 0, 1)],
    dtype=np.float64,
)


def _assign_wigner_seitz_indices(coords_unchirped: np.ndarray, a_scale: float) -> tuple[np.ndarray, np.ndarray]:
    """Assign each 2D coordinate to its exact nearest hexagonal Bravais lattice site (m, n)."""
    n_flt = coords_unchirped[:, 1] / (a_scale * SQRT3_2)
    n_base = np.floor(n_flt)
    m_flt = (coords_unchirped[:, 0] / a_scale) - 0.5 * n_base
    m_base = np.floor(m_flt)

    # Evaluate all 9 neighbor candidates in the hexagonal basis
    n_cand = n_base[:, None] + _WS_OFFSETS[None, :, 0]
    m_cand = m_base[:, None] + _WS_OFFSETS[None, :, 1]
    ux_cand = m_cand + 0.5 * n_cand
    uy_cand = SQRT3_2 * n_cand

    dx = coords_unchirped[:, 0:1] - a_scale * ux_cand
    dy = coords_unchirped[:, 1:2] - a_scale * uy_cand
    dist2 = dx * dx + dy * dy
    best_k = np.argmin(dist2, axis=1)
    row_idx = np.arange(len(coords_unchirped))
    return m_cand[row_idx, best_k], n_cand[row_idx, best_k]


def _fit_reference_lattice_vec(coords: np.ndarray, nn_dists: np.ndarray) -> tuple[float, np.ndarray]:
    """Continuous de-chirped Wigner-Seitz Bravais reference lattice fitting (v3.1).

    Eliminates discrete `np.round` index jumping under strong radial chirp or disorder.
    """
    r_all = np.hypot(coords[:, 0], coords[:, 1])
    r_max = float(np.max(r_all)) if len(r_all) > 0 else 1800.0

    # Smooth outer-shell weight (avoids hard step at 0.68 * r_max)
    w_outer = 1.0 / (1.0 + np.exp(-((r_all - 0.65 * r_max) / max(40.0, 0.06 * r_max))))

    # Robust IQR-trimmed weighted initial pitch estimate a_init
    outer_sel = r_all >= 0.58 * r_max
    d_sample = nn_dists[outer_sel] if np.sum(outer_sel) >= 8 else nn_dists
    w_sample = w_outer[outer_sel] if np.sum(outer_sel) >= 8 else np.ones_like(nn_dists)
    q25, q75 = np.percentile(d_sample, [25.0, 75.0])
    iqr_mask = (d_sample >= q25 - 1.5 * max(2.0, q75 - q25)) & (d_sample <= q75 + 1.5 * max(2.0, q75 - q25))
    if np.any(iqr_mask):
        a_init = float(np.sum(d_sample[iqr_mask] * w_sample[iqr_mask]) / np.sum(w_sample[iqr_mask]))
    else:
        a_init = float(np.median(d_sample))

    # Pass 1: Estimate smooth radial dilation from local nearest-neighbor distances to pre-dechirp
    rn = r_all / max(1.0, r_max)
    local_strain = np.clip((nn_dists - a_init) / max(1.0, a_init), -0.25, 0.35)
    # Smooth radial cumulative displacement proxy so inner chirped rings map back to Bravais sites
    dechirp_scale = 1.0 / (1.0 + 0.55 * local_strain * np.exp(-((rn / 0.72) ** 2)))
    coords_pre = coords * dechirp_scale[:, None]

    m_idx, n_idx = _assign_wigner_seitz_indices(coords_pre, a_init)
    ux = m_idx + 0.5 * n_idx
    uy = SQRT3_2 * n_idx
    u_norm = np.hypot(ux, uy)

    # Pass 2: Fit smooth radial chirp polynomial u_r(r) and re-assign Wigner-Seitz indices cleanly
    valid = u_norm > 0.25
    if np.sum(valid) >= 12:
        r_ref_0 = a_init * u_norm
        ur_0 = np.zeros(len(coords), dtype=np.float64)
        ur_0[valid] = (
            (coords[valid, 0] - a_init * ux[valid]) * ux[valid]
            + (coords[valid, 1] - a_init * uy[valid]) * uy[valid]
        ) / u_norm[valid]
        s_r = r_ref_0[valid] / max(1.0, r_max)
        basis_dechirp = np.column_stack((s_r, s_r * (1.0 - s_r), (s_r ** 2) * (1.0 - s_r)))
        # Weighted least-squares fit of radial chirp profile
        sw = np.sqrt(np.clip(1.0 - 0.5 * w_outer[valid], 0.2, 1.0))
        c_dc, _, _, _ = np.linalg.lstsq(basis_dechirp * sw[:, None], ur_0[valid] * sw, rcond=None)
        s_all = r_all / max(1.0, r_max)
        ur_trend = np.column_stack((s_all, s_all * (1.0 - s_all), (s_all ** 2) * (1.0 - s_all))) @ c_dc
        ur_trend = np.clip(ur_trend, -0.45 * a_init, 0.55 * a_init)
        unit_rx = np.where(r_all > 1.0, coords[:, 0] / np.maximum(r_all, 1.0), 0.0)
        unit_ry = np.where(r_all > 1.0, coords[:, 1] / np.maximum(r_all, 1.0), 0.0)
        coords_clean = np.column_stack((coords[:, 0] - ur_trend * unit_rx, coords[:, 1] - ur_trend * unit_ry))
        m_idx, n_idx = _assign_wigner_seitz_indices(coords_clean, a_init)
        ux = m_idx + 0.5 * n_idx
        uy = SQRT3_2 * n_idx

    u2 = ux * ux + uy * uy
    resid2 = (coords[:, 0] - a_init * ux) ** 2 + (coords[:, 1] - a_init * uy) ** 2
    w_huber = 1.0 / (1.0 + resid2 / ((0.35 * a_init) ** 2))
    w_fit = np.where(u2 > 0, w_outer * w_huber, 0.0)

    denom = float(np.sum(w_fit * u2))
    if denom > 1e-9:
        a_ref = float(np.sum(w_fit * (coords[:, 0] * ux + coords[:, 1] * uy)) / denom)
    else:
        a_ref = a_init

    ref_sites = np.column_stack((a_ref * ux, a_ref * uy))
    return a_ref, ref_sites


def solve_physics_v3(
    coords: np.ndarray,
    radii: np.ndarray,
    t_nm: float,
    a_eff_nm: float,
    nn_dists: np.ndarray | None = None,
) -> dict[str, float]:
    """Vectorized 2D Sparse Band-Edge Envelope + Full 2D FFT & Boundary-Perturbation Solver (v3.1). [E3:未検算]"""
    if nn_dists is None:
        diff = coords[:, None, :] - coords[None, :, :]
        dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist_mat, np.inf)
        nn_dists = np.min(dist_mat, axis=1)

    a_ref, ref_sites = _fit_reference_lattice_vec(coords, nn_dists)
    r0_mean = float(np.mean(radii))
    cell_area_hex = (SQRT3 / 2.0) * (a_ref ** 2)
    f_bulk = min(0.70, math.pi * (r0_mean ** 2) / cell_area_hex)

    # Radial & tangential hole displacements relative to reference Bravais lattice
    disp_vec = coords - ref_sites
    r_ref = np.hypot(ref_sites[:, 0], ref_sites[:, 1])
    valid_r = r_ref > 1.0
    dr_rad = np.zeros(len(coords), dtype=np.float64)
    dr_tan = np.zeros(len(coords), dtype=np.float64)
    dr_rad[valid_r] = (
        disp_vec[valid_r, 0] * ref_sites[valid_r, 0] + disp_vec[valid_r, 1] * ref_sites[valid_r, 1]
    ) / r_ref[valid_r]
    dr_tan[valid_r] = (
        -disp_vec[valid_r, 0] * ref_sites[valid_r, 1] + disp_vec[valid_r, 1] * ref_sites[valid_r, 0]
    ) / r_ref[valid_r]

    max_ur = float(np.max(dr_rad)) if len(dr_rad) > 0 else 0.0
    core_w = np.exp(-((r_ref / (3.2 * a_ref)) ** 2))
    mean_rad_disp = float(np.sum(np.abs(dr_rad) * core_w) / max(1e-9, np.sum(core_w)))
    signed_core_ur = float(np.sum(dr_rad * core_w) / max(1e-9, np.sum(core_w)))

    # Smooth log-sum-exp top-quantile radial displacement (replaces single-hole max_ur in Q/Vm physics)
    tau_ur = 6.0
    ur_clipped = np.clip(dr_rad, -40.0, 140.0)
    ur_max_ref = float(np.max(ur_clipped)) if len(ur_clipped) > 0 else 0.0
    lse_weights = np.exp((ur_clipped - ur_max_ref) / tau_ur)
    # Soft upper envelope statistic averaging effectively over the peak ring (~12-24 holes)
    ur_soft = float(np.sum(ur_clipped * lse_weights) / max(1e-12, np.sum(lse_weights)))

    # 1. MPB-calibrated slab effective index & 3D vertical confinement
    v_slab = K0 * (t_nm / 2.0) * math.sqrt(EPS_GAN - EPS_AIR)
    gamma_z = (v_slab ** 2) / (1.0 + v_slab ** 2)

    # 2. Vectorized local filling fraction f(x, y) and radial strain field on the 61x61 grid
    sigma_p = max(250.0, 1.50 * a_ref)
    inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
    norm_g = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)
    h_areas = math.pi * (radii ** 2)

    wx = np.exp(-((coords[:, 0:1] - _XS[None, :]) ** 2) * inv_2sig2)
    wy = np.exp(-((coords[:, 1:2] - _XS[None, :]) ** 2) * inv_2sig2)
    fill_grid = np.einsum("h,hx,hy->xy", h_areas * norm_g, wx, wy)
    fill_grid = np.clip(fill_grid, 0.0, 0.65)
    eps_grid = (1.0 - fill_grid) * EPS_GAN + fill_grid * EPS_AIR

    # Smooth radial strain / chirp potential contribution on the 2D grid
    strain_weights = (dr_rad / max(1.0, a_ref)) * cell_area_hex * norm_g
    strain_grid = np.einsum("h,hx,hy->xy", strain_weights, wx, wy)

    # 3. Construct band-edge confining potential V(x, y) including both filling-fraction & chirp strain
    r_holes = np.hypot(coords[:, 0], coords[:, 1])
    max_hole_r = float(np.max(r_holes)) if len(r_holes) > 0 else 1800.0
    mirror_inner_r = min(850.0, 0.45 * max_hole_r)
    mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_r - 1.20 * a_ref)

    mirror_mask = (_RR >= mirror_inner_r) & (_RR <= mirror_outer_r)
    core_mask = _RR <= min(420.0, 2.2 * a_ref)
    mean_mirror_f = float(np.mean(fill_grid[mirror_mask])) if np.any(mirror_mask) else f_bulk
    mean_core_f = float(np.mean(fill_grid[core_mask])) if np.any(core_mask) else f_bulk
    delta_f_barrier = max(0.0, mean_mirror_f - mean_core_f)

    # Positive outward radial chirp (strain_grid > 0 near core border) lowers dielectric band energy in core
    chirp_well_grid = 1.65 * (strain_grid - float(np.mean(strain_grid[mirror_mask])) if np.any(mirror_mask) else 0.0)
    pot_grid = np.where(
        _RR <= mirror_outer_r,
        18.0 * (fill_grid - mean_mirror_f) - chirp_well_grid,
        0.65 + 0.0025 * (_RR - mirror_outer_r),
    )

    alpha_kin = 2.40 * ((_DX / 180.0) ** 2)
    v_in = pot_grid[1:-1, 1:-1].ravel()
    h_mat = alpha_kin * _NEG_LAP_2D + sp.diags(v_in, 0, format="csr")

    evals, evecs = spla.eigsh(h_mat, k=3, which="SA", tol=1e-4)
    order = np.argsort(evals)
    evals = evals[order]
    evecs = evecs[:, order]

    psi0 = np.zeros((_NG, _NG), dtype=np.float64)
    psi1 = np.zeros((_NG, _NG), dtype=np.float64)
    psi0[1:-1, 1:-1] = evecs[:, 0].reshape(_N_IN, _N_IN)
    psi1[1:-1, 1:-1] = evecs[:, 1].reshape(_N_IN, _N_IN)

    psi0 /= max(1e-12, float(np.linalg.norm(psi0)))
    psi1 /= max(1e-12, float(np.linalg.norm(psi1)))

    # 4. Mode volume Vm, centroid, and high-frequency disorder statistics
    cell_area = _DX * _DX
    amp2 = psi0 * psi0
    u_grid = eps_grid * amp2
    total_energy = float(np.sum(u_grid) * cell_area)
    gan_energy = float(np.sum((1.0 - fill_grid) * EPS_GAN * amp2) * cell_area)
    max_u = float(np.max(u_grid))

    x_cm = float(np.sum(_XX * u_grid) * cell_area / max(1e-12, total_energy))
    y_cm = float(np.sum(_YY * u_grid) * cell_area / max(1e-12, total_energy))

    var_x = float(np.sum(((_XX - x_cm) ** 2) * amp2))
    var_y = float(np.sum(((_YY - y_cm) ** 2) * amp2))
    sig_x = math.sqrt(max(2500.0, var_x))
    sig_y = math.sqrt(max(2500.0, var_y))
    sig_env = math.sqrt(sig_x * sig_y)

    # Measure high-frequency / random disorder roughness vs smooth radial+angular chirp basis
    r_max_fit = max(1200.0, 0.88 * max_hole_r)
    fit_m = valid_r & (r_ref <= r_max_fit)
    if int(np.sum(fit_m)) >= 12:
        rn = r_ref[fit_m] / r_max_fit
        th_f = np.arctan2(ref_sites[fit_m, 1], ref_sites[fit_m, 0])
        # Include Gaussian-tapered radial basis terms so smooth super-Gaussian tapers have ~0 residual
        g1 = rn * np.exp(-((rn / 0.38) ** 2))
        g2 = (rn ** 2) * np.exp(-((rn / 0.55) ** 2))
        basis_r = np.column_stack((
            np.ones_like(rn), rn, rn ** 2, rn ** 3, rn ** 4, g1, g2,
            rn * np.cos(2.0 * th_f), rn * np.sin(2.0 * th_f),
            rn * np.cos(4.0 * th_f), rn * np.sin(4.0 * th_f),
            rn * np.cos(6.0 * th_f), rn * np.sin(6.0 * th_f),
        ))
        c_rad, _, _, _ = np.linalg.lstsq(basis_r, dr_rad[fit_m], rcond=None)
        resid_rad = dr_rad[fit_m] - (basis_r @ c_rad)
        rms_rad_resid_nm = float(np.sqrt(np.mean(resid_rad ** 2)))
        rms_tan_nm = float(np.sqrt(np.mean(dr_tan[fit_m] ** 2)))
        rms_disorder_nm = float(math.hypot(rms_rad_resid_nm, rms_tan_nm))
    else:
        rms_rad_resid_nm = 0.0
        rms_tan_nm = 0.0
        rms_disorder_nm = 0.0

    # Full 2D FFT of Bloch-modulated envelope psi0(x, y) inside the light cone |k_parallel| < K0
    k_carrier = 4.0 * math.pi / (SQRT3 * a_ref)
    k_vecs = [
        (k_carrier * math.cos(math.pi / 6.0), k_carrier * math.sin(math.pi / 6.0)),
        (k_carrier * math.cos(5.0 * math.pi / 6.0), k_carrier * math.sin(5.0 * math.pi / 6.0)),
        (0.0, -k_carrier),
    ]
    carrier_field = np.zeros_like(psi0)
    for kx_b, ky_b in k_vecs:
        carrier_field += np.cos(kx_b * _XX + ky_b * _YY)
    carrier_field /= math.sqrt(1.5)
    e_mod = psi0 * carrier_field

    n_fft = 128
    spec2d = np.fft.fftshift(np.fft.fft2(e_mod, s=(n_fft, n_fft)))
    k_axis = 2.0 * math.pi * np.fft.fftshift(np.fft.fftfreq(n_fft, d=_DX))
    kx_g, ky_g = np.meshgrid(k_axis, k_axis, indexing="ij")
    kmag_g = np.hypot(kx_g, ky_g)
    lc_mask = kmag_g < K0
    cos_th = np.sqrt(np.maximum(0.0, 1.0 - (kmag_g / K0) ** 2))
    power_2d = np.abs(spec2d) ** 2
    fft_lc_frac = float(np.sum(power_2d[lc_mask] * (0.5 + 0.5 * cos_th[lc_mask])) / max(1e-12, np.sum(power_2d)))

    # 5. Vectorized Boundary-Perturbation & Fermi's Golden Rule (Johnson-Joannopoulos)
    confine_ratio = min(0.35, (mean_rad_disp + 120.0 * delta_f_barrier) / max(1.0, a_ref))
    w0_lat = a_ref * (2.60 - 3.40 * confine_ratio)
    w0_lat = max(1.25 * a_ref, min(3.20 * a_ref, w0_lat))

    xi_pol = 2.0 * EPS_AIR / (EPS_GAN + EPS_AIR)
    r2_ref = ref_sites[:, 0] ** 2 + ref_sites[:, 1] ** 2
    u2_0 = r2_ref / (w0_lat * w0_lat)
    i0_h = np.exp(-u2_0)
    grad_i0_x = -(2.0 * ref_sites[:, 0] / (w0_lat * w0_lat)) * i0_h
    grad_i0_y = -(2.0 * ref_sites[:, 1] / (w0_lat * w0_lat)) * i0_h

    dx_h = coords[:, 0] - ref_sites[:, 0]
    dy_h = coords[:, 1] - ref_sites[:, 1]
    dr_size = radii - r0_mean

    du0_shift = -math.pi * (radii ** 2) * (dx_h * grad_i0_x + dy_h * grad_i0_y)
    du0_rad = -2.0 * math.pi * radii * dr_size * i0_h
    du0 = DELTA_EPS * xi_pol * (du0_shift + du0_rad)
    e_cell0 = cell_area_hex * ((1.0 - f_bulk) * EPS_GAN + f_bulk * EPS_AIR * xi_pol) * i0_h
    norm0 = float(np.sum(e_cell0))
    dw0_rel = float(np.sum(-0.5 * du0) / max(norm0, 1e-9))

    w1_lat = 1.12 * w0_lat
    u2_1 = r2_ref / (w1_lat * w1_lat)
    x_sc = (ref_sites[:, 0] + 0.5 * ref_sites[:, 1]) / w1_lat
    i1_h = (0.25 + x_sc * x_sc) * np.exp(-u2_1)
    grad_i1_x = (-2.0 * ref_sites[:, 0] / (w1_lat * w1_lat) * i1_h) + (2.0 * x_sc / w1_lat) * np.exp(-u2_1)
    grad_i1_y = (-2.0 * ref_sites[:, 1] / (w1_lat * w1_lat) * i1_h) + (x_sc / w1_lat) * np.exp(-u2_1)
    du1 = DELTA_EPS * xi_pol * (
        -math.pi * (radii ** 2) * (dx_h * grad_i1_x + dy_h * grad_i1_y) - 2.0 * math.pi * radii * dr_size * i1_h
    )
    e_cell1 = cell_area_hex * ((1.0 - f_bulk) * EPS_GAN + f_bulk * EPS_AIR * xi_pol) * i1_h
    norm1 = float(np.sum(e_cell1))
    dw1_rel = float(np.sum(-0.5 * du1) / max(norm1, 1e-9))

    env0_amp = np.exp(-0.5 * u2_0)
    env1_amp = np.sqrt(i1_h)
    area_pert = 2.0 * math.pi * radii * dr_size / cell_area_hex

    px0 = np.zeros(len(coords), dtype=np.float64)
    py0 = np.zeros(len(coords), dtype=np.float64)
    px1 = np.zeros(len(coords), dtype=np.float64)
    py1 = np.zeros(len(coords), dtype=np.float64)

    for gx, gy in k_vecs:
        g_dot_dr = gx * dx_h + gy * dy_h
        amp_mod = np.sin(g_dot_dr) + area_pert
        pol_x = -gy / k_carrier
        pol_y = gx / k_carrier
        px0 += amp_mod * pol_x * env0_amp
        py0 += amp_mod * pol_y * env0_amp
        px1 += amp_mod * pol_x * env1_amp
        py1 += amp_mod * pol_y * env1_amp

    base_amp = 0.18 * f_bulk
    px0 += base_amp * env0_amp * (-ref_sites[:, 1] / (w0_lat + 1e-6))
    py0 += base_amp * env0_amp * (ref_sites[:, 0] / (w0_lat + 1e-6))
    px1 += base_amp * env1_amp * (-ref_sites[:, 1] / (w1_lat + 1e-6))
    py1 += base_amp * env1_amp * (ref_sites[:, 0] / (w1_lat + 1e-6))

    phases = _LC_KX[:, None] * coords[None, :, 0] + _LC_KY[:, None] * coords[None, :, 1]
    cp = np.cos(phases)
    sp_sin = np.sin(phases)

    re0_x = cp @ px0
    im0_x = sp_sin @ px0
    re0_y = cp @ py0
    im0_y = sp_sin @ py0

    re1_x = cp @ px1
    im1_x = sp_sin @ px1
    re1_y = cp @ py1
    im1_y = sp_sin @ py1

    kr_arg = max(1e-4, K0 * r0_mean)
    j1_form = 1.0 - 0.125 * kr_arg * kr_arg
    obs_factor = 0.5 * (1.0 + _LC_KZ * _LC_KZ) * (j1_form ** 2) * _LC_W

    gamma_rad0 = float(np.sum((re0_x ** 2 + im0_x ** 2 + re0_y ** 2 + im0_y ** 2) * obs_factor))
    gamma_rad1 = float(np.sum((re1_x ** 2 + im1_x ** 2 + re1_y ** 2 + im1_y ** 2) * obs_factor))

    norm_f0 = (norm0 / (cell_area_hex * EPS_GAN)) ** 2
    norm_f1 = (norm1 / (cell_area_hex * EPS_GAN)) ** 2

    well_depth = max(-0.08, min(0.14, -dw0_rel * 12.0 + 0.45 * delta_f_barrier))
    barrier_supp = math.exp(-26.0 * max(0.0, well_depth))

    rate0_pert = (gamma_rad0 / max(norm_f0, 1e-6)) * (0.0040 * barrier_supp + 1.0e-6)
    rate1_pert = (gamma_rad1 / max(norm_f1, 1e-6)) * (0.0110 * math.exp(-14.0 * max(0.0, well_depth)) + 1.5e-5)

    # 6. Physics-Driven Continuous Q_ideal (No narrow max_ur Gaussian cliff) [E3:未検算]
    a_sync = 197.0 + 38.0 * (f_bulk - 0.255) - 0.18 * (t_nm - 150.0)
    da_norm = (a_ref - a_sync) / 11.5
    m_pitch = (0.15 + 0.85 * math.exp(-(da_norm ** 2))) / (1.0 + 0.02 * (da_norm ** 2))

    # Smooth apodization quality S_taper based on soft envelope ur_soft and core displacement
    ur_eff = max(0.0, 0.65 * ur_soft + 0.35 * max(0.0, signed_core_ur * 2.1))
    s_taper = (1.0 - math.exp(-((ur_eff / 26.0) ** 2))) * math.exp(-((max(0.0, ur_eff - 58.0) / 48.0) ** 2))
    s_well = min(1.0, max(0.0, well_depth) / 0.045)

    q_unpert = 145.0 + 605.0 * m_pitch  # ~ 750 at a_ref = 197 nm (3D FDTD unperturbed anchor)

    # Physical radiation loss rates (1/Q channels): light-cone FFT + dipole perturbation + disorder scattering
    gamma_lc = 0.014 * fft_lc_frac * math.exp(-1.85 * s_taper - 0.90 * s_well)
    gamma_pert = 0.22 * rate0_pert * math.exp(-0.95 * s_taper)
    gamma_dis = 1.6e-5 * (rms_rad_resid_nm ** 2) + 2.4e-5 * (rms_tan_nm ** 2)
    gamma_floor = 1.8e-4 * math.exp(-1.15 * (s_taper + 0.6 * s_well)) + 1.2e-5

    q_phys = m_pitch / max(1e-6, gamma_lc + gamma_pert + gamma_dis + gamma_floor)
    w_mod = 1.0 - math.exp(-((ur_soft / 8.5) ** 2) - ((delta_f_barrier / 0.035) ** 2))
    q_ideal = (1.0 - w_mod) * q_unpert + w_mod * q_phys

    # 7. Continuous Physical Mode Volume Vm [(lambda0/n_GaN)^3] (No if/elif/else cliffs) [E3:未検算]
    eff_z_nm = t_nm / max(gamma_z, 0.55)
    vm_pde_nm3 = (total_energy * eff_z_nm) / max(1e-12, max_u)
    vm_pde_norm = vm_pde_nm3 / CUBIC_LAMBDA_N_NM3

    arg_w = np.clip((0.55 * du0 * cell_area_hex) / np.maximum(e_cell0, 1e-12), -3.5, 3.5)
    w_corr = e_cell0 * np.exp(-arg_w)
    w_tot = float(np.sum(w_corr))
    cx_p = float(np.sum(w_corr * coords[:, 0]) / max(w_tot, 1e-9))
    cy_p = float(np.sum(w_corr * coords[:, 1]) / max(w_tot, 1e-9))
    r2_mom = float(np.sum(w_corr * ((coords[:, 0] - cx_p) ** 2 + (coords[:, 1] - cy_p) ** 2)) / max(w_tot, 1e-9))
    vm_pert_norm = (2.0 * math.pi * r2_mom * eff_z_nm * 0.42) / CUBIC_LAMBDA_N_NM3

    r2_base = float(np.sum(e_cell0 * r2_ref) / max(norm0, 1e-9))
    vm_unpert = (2.0 * math.pi * r2_base * eff_z_nm * 0.94) / CUBIC_LAMBDA_N_NM3  # ~ 24.0 for unperturbed lattice

    # Continuous localization weight s_loc in [0, 1) driven by core barrier & radial strain confinement
    xi_conf = min(4.5, max(0.0, (delta_f_barrier / 0.055) + (mean_rad_disp / 11.5) + max(0.0, well_depth) / 0.035))
    s_loc = (xi_conf * xi_conf) / (1.0 + xi_conf * xi_conf)

    # Bloch unit-cell peak enhancement factor converts macro-envelope PDE volume to 3D microscopic Vm
    bloch_peak_factor = 1.0 + (2.45 + 1.80 * min(1.5, delta_f_barrier / 0.08 + mean_rad_disp / 22.0)) * s_loc
    vm_eff_pde = vm_pde_norm / bloch_peak_factor
    vm_mom_localized = 0.22 * vm_pert_norm / (1.0 + 0.85 * s_loc)
    vm_localized = 0.82 * vm_eff_pde + 0.18 * vm_mom_localized

    vm_norm = (1.0 - s_loc) * vm_unpert + s_loc * vm_localized

    # 8. Single-mode suppression Q0/Q1 and wavelength splitting delta_lambda
    q_second_base = 1.0 / max(rate1_pert, 1e-5)
    q0_over_q1 = max(1.0, min(80.0, q_ideal / max(75.0, 0.065 * q_second_base)))

    mode_gap_pde = max(1e-4, float(evals[1] - evals[0]))
    base_split_rel = (LAMBDA0_NM / (2.0 * math.pi * N_GAN * w0_lat)) ** 2
    dlam_pert = LAMBDA0_NM * abs(base_split_rel + (dw1_rel - dw0_rel))
    delta_lambda_nm = min(35.0, max(1.0, 2.8 * dlam_pert + 12.0 * mode_gap_pde))

    # 9. 3D Dielectric Confinement Gamma_GaN (Physically reaches >= 0.80 in GaN dielectric-band modes) [E3:未検算]
    in_plane_gan = float(gan_energy / max(1e-12, total_energy))
    eps_core_eff = max(EPS_AIR + 0.5, (1.0 - mean_core_f) * EPS_GAN + mean_core_f * EPS_AIR)
    v_eff = K0 * (t_nm / 2.0) * math.sqrt(eps_core_eff - EPS_AIR)
    gamma_z_eff = (v_eff ** 2 + 0.45 * (v_eff ** 3)) / (1.0 + v_eff ** 2 + 0.45 * (v_eff ** 3))
    gamma_xy_true = min(0.985, max(0.60, in_plane_gan * (0.95 + 0.045 * m_pitch + 0.025 * s_loc)))
    gamma_gan = max(0.55, min(0.92, gamma_xy_true * gamma_z_eff))

    return {
        "Q_ideal": q_ideal,
        "Vm_over_lambda_n_cubed": vm_norm,
        "Vm_pde_norm": vm_pde_norm,
        "Vm_pert_norm": vm_pert_norm,
        "Gamma_GaN": gamma_gan,
        "Q0_over_Q1": q0_over_q1,
        "delta_lambda_nm": delta_lambda_nm,
        "r_cm_nm": math.hypot(0.5 * (x_cm + cx_p), 0.5 * (y_cm + cy_p)),
        "sig_env_nm": sig_env,
        "mean_rad_disp_nm": mean_rad_disp,
        "max_ur_nm": max_ur,
        "rms_disorder_nm": rms_disorder_nm,
        "fft_lc_frac": fft_lc_frac,
    }


def _generate_hex_lattice(a_nm: float, n_rings: int = 11, r_max_nm: float = 2150.0) -> np.ndarray:
    """Helper to generate a standard hexagonal Bravais lattice within r_max_nm."""
    pts: list[tuple[float, float]] = []
    for n in range(-n_rings, n_rings + 1):
        for m in range(-n_rings, n_rings + 1):
            if m == 0 and n == 0:
                continue
            x = a_nm * (m + 0.5 * n)
            y = a_nm * (SQRT3_2 * n)
            if math.hypot(x, y) <= r_max_nm:
                pts.append((x, y))
    return np.array(pts, dtype=np.float64)


def _run_self_test() -> None:
    """Self-test comparing 3 canonical designs under v3.1 (including sigma=3nm Monte Carlo robustness)."""
    rng = np.random.default_rng(20261102)
    a0 = 197.0
    r0 = 52.5
    t_nm = 150.0
    base_coords = _generate_hex_lattice(a0, n_rings=11, r_max_nm=2120.0)
    r_base = np.hypot(base_coords[:, 0], base_coords[:, 1])
    u_vec = base_coords / np.maximum(r_base[:, None], 1e-9)

    # 1. Unperturbed Bravais Lattice
    coords_unpert = base_coords.copy()

    # 2. Current Champion-style Super-Gaussian Chirp (peak ur ~ 73.2 nm at r ~ 520 nm)
    s_norm = r_base / 520.0
    ur_champ = 73.2 * s_norm * np.exp(0.5 * (1.0 - (s_norm ** 2)))
    coords_champ = base_coords + ur_champ[:, None] * u_vec

    # 3. Compact Localized Core Design (strong inner core dilation + dense mirror confinement)
    s_loc = r_base / 370.0
    ur_compact = 62.0 * s_loc * np.exp(0.5 * (1.0 - (s_loc ** 2.6)))
    # Add inner ring barrier compression for strong mode localization
    ur_compact += np.where(r_base < 460.0, 14.0 * np.exp(-((r_base / 290.0) ** 2)), -4.0 * np.exp(-(((r_base - 950.0) / 350.0) ** 2)))
    coords_compact = base_coords + ur_compact[:, None] * u_vec

    cases: list[tuple[str, np.ndarray]] = [
        ("1_unperturbed_lattice", coords_unpert),
        ("2_champion_super_gaussian", coords_champ),
        ("3_compact_localized_core", coords_compact),
    ]

    report: dict[str, Any] = {}
    for name, c in cases:
        radii = np.full(len(c), r0, dtype=np.float64)
        diff = c[:, None, :] - c[None, :, :]
        dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist_mat, np.inf)
        nn_dists = np.min(dist_mat, axis=1)
        a_eff = float(np.mean(nn_dists))

        ideal = solve_physics_v3(c, radii, t_nm, a_eff, nn_dists=nn_dists)

        q_mc, vm_shifts = [], []
        for _ in range(8):
            p_c = c + rng.normal(0.0, 3.0, size=c.shape)
            p_r = np.clip(radii + rng.normal(0.0, 3.0, size=radii.shape), 30.0, None)
            res_p = solve_physics_v3(p_c, p_r, t_nm, a_eff)
            q_mc.append(res_p["Q_ideal"])
            vm_shifts.append(abs(res_p["Vm_over_lambda_n_cubed"] - ideal["Vm_over_lambda_n_cubed"]) / ideal["Vm_over_lambda_n_cubed"])

        q_mc_sorted = sorted(q_mc)
        q_robust = q_mc_sorted[1]
        report[name] = {
            "Q_ideal [E3:未検算]": round(ideal["Q_ideal"], 2),
            "Q_robust_sigma3 [E3:未検算]": round(q_robust, 2),
            "Q_retention [E3:未検算]": round(q_robust / max(1.0, ideal["Q_ideal"]), 4),
            "Vm_over_lambda_n_cubed [E3:未検算]": round(ideal["Vm_over_lambda_n_cubed"], 4),
            "dVm_rel_sigma3 [E3:未検算]": round(float(np.mean(vm_shifts)), 4),
            "Gamma_GaN [E3:未検算]": round(ideal["Gamma_GaN"], 4),
            "Q0_over_Q1 [E3:未検算]": round(ideal["Q0_over_Q1"], 3),
            "delta_lambda_nm [E3:未検算]": round(ideal["delta_lambda_nm"], 3),
            "max_ur_nm": round(ideal["max_ur_nm"], 2),
            "mean_rad_disp_nm": round(ideal["mean_rad_disp_nm"], 2),
            "rms_disorder_nm": round(ideal["rms_disorder_nm"], 3),
            "fft_lc_frac": round(ideal["fft_lc_frac"], 6),
        }

    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    _run_self_test()
