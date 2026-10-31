#!/usr/bin/env python3
"""E1: 2D Finite-Difference Frequency-Domain (FDFD) Surrogate Evaluator for GaN 440nm Cavity.

Solves the 2D scalar Helmholtz eigenvalue problem on a coarse Cartesian grid using the
effective index method (TE0 slab waveguide) and shifted inverse/polynomial power iteration.
Strictly uses Python standard library only. Does not apply any reward shaping.
"""
from __future__ import annotations

import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Any

# ==============================================================================
# Physical & Numerical Constants (with units)
# ==============================================================================
LAMBDA0_NM: float = 440.0            # Free-space target wavelength [nm]
N_GAN: float = 2.40                  # GaN refractive index at 440 nm [-]
N_AIR: float = 1.00                  # Air refractive index [-]
K0_NM_INV: float = 2.0 * math.pi / LAMBDA0_NM  # Free-space wavenumber [nm^-1]

GRID_DELTA_NM: float = 25.0          # FDFD coarse grid spacing [nm] (20-25 nm range)
GRID_HALF_EXTENT_NM: float = 950.0   # Half-width of active eigenmode domain [nm]
SUBPIXEL_SAMPLES: int = 4            # Sub-pixel sampling per axis for dielectric smoothing [-]

MAX_ITER_MODE0: int = 90             # Max iterations for fundamental mode [-]
MAX_ITER_MODE1: int = 90             # Max iterations for second mode [-]
CONVERGENCE_TOL: float = 1e-6        # Relative eigenvalue convergence tolerance [-]

ROBUST_SIGMA_NM: float = 3.0         # Gaussian disorder std-dev for positions & radius [nm]
ROBUST_NUM_SEEDS: int = 8            # Number of Monte Carlo realizations [-]
DEFAULT_RANDOM_SEED: int = 104201    # Default independent RNG seed [-]

# Fabrication Gate Constants
GATE_MIN_DIAMETER_NM: float = 60.0   # Minimum hole diameter 2*r0 [nm]
GATE_RADIUS_TOL_NM: float = 0.05     # Uniform hole radius tolerance [nm]
GATE_MIN_WALL_NM: float = 40.0       # Minimum edge-to-edge dielectric wall width [nm]
GATE_MAX_OUTER_R_NM: float = 2500.0  # Maximum device outer radius (D <= 5.0 um) [nm]
GATE_MIN_THICK_NM: float = 140.0     # Minimum slab thickness [nm]
GATE_MAX_THICK_NM: float = 160.0     # Maximum slab thickness [nm]
GATE_MIN_HOLES: int = 40             # Minimum hole count [-]
GATE_MAX_HOLES: int = 900            # Maximum hole count [-]


def check_gates(design: dict[str, Any]) -> tuple[bool, list[str], float]:
    """Independently check all fabrication and geometric constraints from eat/task.md §3."""
    violations: list[str] = []
    if not isinstance(design, dict):
        return False, ["Design must be a dict"], 0.0

    t_nm = design.get("slab_thickness_nm")
    r0_nm = design.get("hole_radius_nm")
    holes = design.get("holes_nm")

    if not isinstance(t_nm, (int, float)) or not (GATE_MIN_THICK_NM <= float(t_nm) <= GATE_MAX_THICK_NM):
        violations.append(f"slab_thickness_nm={t_nm} outside [{GATE_MIN_THICK_NM}, {GATE_MAX_THICK_NM}] nm")

    if not isinstance(r0_nm, (int, float)) or (2.0 * float(r0_nm) < GATE_MIN_DIAMETER_NM - 1e-9):
        violations.append(f"hole diameter 2*r0={2.0 * float(r0_nm or 0.0):.2f} nm < {GATE_MIN_DIAMETER_NM} nm")

    if "hole_radii_nm" in design and design["hole_radii_nm"] is not None:
        radii = design["hole_radii_nm"]
        if isinstance(radii, list) and r0_nm is not None:
            for idx, r_i in enumerate(radii):
                if abs(float(r_i) - float(r0_nm)) > GATE_RADIUS_TOL_NM:
                    violations.append(f"hole {idx} radius {r_i} deviates from {r0_nm} by > {GATE_RADIUS_TOL_NM} nm")
                    break

    if not isinstance(holes, list):
        violations.append("holes_nm must be a list of (x, y) coordinates")
        return False, violations, 0.0

    n_holes = len(holes)
    if not (GATE_MIN_HOLES <= n_holes <= GATE_MAX_HOLES):
        violations.append(f"hole count {n_holes} outside [{GATE_MIN_HOLES}, {GATE_MAX_HOLES}]")

    coords: list[tuple[float, float]] = []
    r0_f = float(r0_nm) if isinstance(r0_nm, (int, float)) else 0.0
    max_outer_r = 0.0

    for idx, item in enumerate(holes):
        if not isinstance(item, (tuple, list)) or len(item) < 2:
            violations.append(f"hole {idx} has invalid coordinate format")
            break
        if len(item) >= 3 and abs(float(item[2]) - r0_f) > GATE_RADIUS_TOL_NM:
            violations.append(f"hole {idx} custom radius deviates from r0 by > {GATE_RADIUS_TOL_NM} nm")
            break
        x, y = float(item[0]), float(item[1])
        coords.append((x, y))
        outer = math.hypot(x, y) + r0_f
        if outer > max_outer_r:
            max_outer_r = outer

    if max_outer_r > GATE_MAX_OUTER_R_NM:
        violations.append(f"max outer radius {max_outer_r:.2f} nm > {GATE_MAX_OUTER_R_NM} nm")

    min_wall = float("inf")
    if len(coords) >= 2 and not violations:
        cell_size = max(2.0 * r0_f + GATE_MIN_WALL_NM, 100.0)
        buckets: dict[tuple[int, int], list[int]] = {}
        for i, (x, y) in enumerate(coords):
            key = (int(math.floor(x / cell_size)), int(math.floor(y / cell_size)))
            buckets.setdefault(key, []).append(i)

        for (cx, cy), indices in buckets.items():
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nb_indices = buckets.get((cx + dx, cy + dy))
                    if not nb_indices:
                        continue
                    for i in indices:
                        xi, yi = coords[i]
                        for j in nb_indices:
                            if j <= i:
                                continue
                            xj, yj = coords[j]
                            w = math.hypot(xi - xj, yi - yj) - 2.0 * r0_f
                            if w < min_wall:
                                min_wall = w

        if min_wall < GATE_MIN_WALL_NM:
            violations.append(f"min wall width {min_wall:.2f} nm < {GATE_MIN_WALL_NM} nm")

    return len(violations) == 0, violations, (min_wall if min_wall != float("inf") else 0.0)


def solve_te0_effective_index(slab_thickness_nm: float, n_core: float = N_GAN, n_clad: float = N_AIR) -> tuple[float, float]:
    """Solve symmetric 1D slab waveguide dispersion for fundamental TE0 mode at LAMBDA0_NM.
    Returns (n_eff, t_eff_nm).
    """
    half_d = 0.5 * slab_thickness_nm
    v_num = K0_NM_INV * half_d * math.sqrt(max(0.0, n_core * n_core - n_clad * n_clad))
    if v_num <= 1e-12:
        return n_clad, slab_thickness_nm

    lo = 0.0
    hi = min(v_num - 1e-12, 0.5 * math.pi - 1e-12)
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lhs = mid * math.tan(mid)
        rhs = math.sqrt(max(0.0, v_num * v_num - mid * mid))
        if lhs < rhs:
            lo = mid
        else:
            hi = mid

    u = 0.5 * (lo + hi)
    w = math.sqrt(max(1e-12, v_num * v_num - u * u))
    kappa = u / half_d
    gamma = w / half_d
    beta = math.sqrt(max(K0_NM_INV * n_clad, K0_NM_INV * n_core * n_core - kappa * kappa))
    n_eff = math.sqrt(max(n_clad * n_clad, (K0_NM_INV * n_core) ** 2 - kappa * kappa)) / K0_NM_INV
    t_eff_nm = slab_thickness_nm + 1.0 / gamma
    return n_eff, t_eff_nm


def build_2d_eps_grid(
    holes: list[tuple[float, float, float]],
    n_eff_slab: float,
    n_eff_hole: float = N_AIR,
    delta_nm: float = GRID_DELTA_NM,
    half_extent_nm: float = GRID_HALF_EXTENT_NM,
) -> tuple[list[float], list[float], int, list[float]]:
    """Construct 2D relative permittivity grid eps(x, y) and GaN fill fraction grid via sub-pixel sampling."""
    n_half = int(round(half_extent_nm / delta_nm))
    n_grid = 2 * n_half + 1
    coords_1d = [(i - n_half) * delta_nm for i in range(n_grid)]

    eps_slab = n_eff_slab * n_eff_slab
    eps_hole = n_eff_hole * n_eff_hole

    # Spatial bucket for holes within active grid
    cell_sz = max(100.0, 2.5 * delta_nm)
    buckets: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
    limit = half_extent_nm + 120.0
    for hx, hy, hr in holes:
        if abs(hx) <= limit and abs(hy) <= limit:
            bx = int(math.floor(hx / cell_sz))
            by = int(math.floor(hy / cell_sz))
            buckets.setdefault((bx, by), []).append((hx, hy, hr * hr))

    sub_offs = [((s + 0.5) / SUBPIXEL_SAMPLES - 0.5) * delta_nm for s in range(SUBPIXEL_SAMPLES)]
    inv_sub2 = 1.0 / (SUBPIXEL_SAMPLES * SUBPIXEL_SAMPLES)

    eps_grid = [eps_slab] * (n_grid * n_grid)
    gan_frac_grid = [1.0] * (n_grid * n_grid)

    for iy, y0 in enumerate(coords_1d):
        by = int(math.floor(y0 / cell_sz))
        row_off = iy * n_grid
        for ix, x0 in enumerate(coords_1d):
            bx = int(math.floor(x0 / cell_sz))
            nearby: list[tuple[float, float, float]] = []
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    b_list = buckets.get((bx + dx, by + dy))
                    if b_list:
                        nearby.extend(b_list)
            if not nearby:
                continue

            air_hits = 0
            for sy in sub_offs:
                py = y0 + sy
                for sx in sub_offs:
                    px = x0 + sx
                    for hx, hy, hr2 in nearby:
                        if (px - hx) * (px - hx) + (py - hy) * (py - hy) <= hr2:
                            air_hits += 1
                            break

            if air_hits > 0:
                air_frac = air_hits * inv_sub2
                gan_frac = 1.0 - air_frac
                idx = row_off + ix
                gan_frac_grid[idx] = gan_frac
                eps_grid[idx] = gan_frac * eps_slab + air_frac * eps_hole

    return eps_grid, gan_frac_grid, n_grid, coords_1d


def solve_fdfd_eigenmodes(
    eps_grid: list[float],
    n_grid: int,
    coords_1d: list[float],
    delta_nm: float = GRID_DELTA_NM,
) -> tuple[float, list[float], float, list[float], int]:
    """Solve 2D Generalized Helmholtz Eigenproblem (-nabla^2 + V_conf) psi = k0^2 eps(r) psi
    for the two lowest localized cavity modes using polynomial-accelerated power iteration.
    """
    n_tot = n_grid * n_grid
    inv_h2 = 1.0 / (delta_nm * delta_nm)
    inv_sqrt_eps = [1.0 / math.sqrt(e) for e in eps_grid]

    # Gentle radial harmonic-like exterior absorber/wall at boundary to select cavity-localized modes
    r_conf = 0.72 * abs(coords_1d[0])
    v_conf = [0.0] * n_tot
    for iy, y in enumerate(coords_1d):
        row = iy * n_grid
        for ix, x in enumerate(coords_1d):
            r = math.hypot(x, y)
            if r > r_conf:
                u = (r - r_conf) / (abs(coords_1d[0]) - r_conf + 1e-9)
                v_conf[row + ix] = 3.5 * inv_h2 * (u * u)

    # Spectral upper bound for symmetric operator A = eps^{-1/2} (-nabla^2 + V_conf) eps^{-1/2}
    min_eps = min(eps_grid)
    sigma_shift = (8.2 * inv_h2 + 3.5 * inv_h2) / max(1.0, min_eps)

    def apply_shifted_inv_step(vec: list[float]) -> tuple[list[float], list[float]]:
        """Compute a_vec = A * vec and p_vec = (I - A / sigma_shift) * vec."""
        u = [vec[i] * inv_sqrt_eps[i] for i in range(n_tot)]
        a_vec = [0.0] * n_tot
        p_vec = [0.0] * n_tot
        inv_sig = 1.0 / sigma_shift

        for iy in range(n_grid):
            row = iy * n_grid
            has_up = iy > 0
            has_dn = iy < n_grid - 1
            for ix in range(n_grid):
                idx = row + ix
                u_c = u[idx]
                u_nb = 0.0
                if ix > 0:
                    u_nb += u[idx - 1]
                if ix < n_grid - 1:
                    u_nb += u[idx + 1]
                if has_up:
                    u_nb += u[idx - n_grid]
                if has_dn:
                    u_nb += u[idx + n_grid]

                lap = (4.0 * u_c - u_nb) * inv_h2 + v_conf[idx] * u_c
                av = lap * inv_sqrt_eps[idx]
                a_vec[idx] = av
                p_vec[idx] = vec[idx] - inv_sig * av
        return a_vec, p_vec

    def normalize(v: list[float]) -> list[float]:
        nrm = math.sqrt(sum(x * x for x in v))
        if nrm < 1e-30:
            return [1.0 / math.sqrt(n_tot)] * n_tot
        inv_n = 1.0 / nrm
        return [x * inv_n for x in v]

    def orthogonalize(v: list[float], q: list[float]) -> list[float]:
        dot = sum(v[i] * q[i] for i in range(n_tot))
        return [v[i] - dot * q[i] for i in range(n_tot)]

    # Deterministic smooth initial guesses for mode 0 (even Gaussian) and mode 1 (dipole-like)
    v0 = [0.0] * n_tot
    v1 = [0.0] * n_tot
    w_init = 260.0
    for iy, y in enumerate(coords_1d):
        row = iy * n_grid
        for ix, x in enumerate(coords_1d):
            g = math.exp(-(x * x + y * y) / (2.0 * w_init * w_init))
            v0[row + ix] = g * (1.0 + 0.05 * math.cos(0.015 * x))
            v1[row + ix] = g * ((x + 0.37 * y) / w_init)

    v0 = normalize(v0)
    eig0 = 0.0
    total_iters = 0

    for it in range(MAX_ITER_MODE0):
        total_iters += 1
        # Apply 2-step polynomial acceleration per iteration
        _, p1 = apply_shifted_inv_step(v0)
        a_vec, p2 = apply_shifted_inv_step(p1)
        eig_new = sum(p1[i] * a_vec[i] for i in range(n_tot)) / max(1e-30, sum(p1[i] * p1[i] for i in range(n_tot)))
        v0 = normalize(p2)
        if it > 8 and abs(eig_new - eig0) / max(1e-12, abs(eig_new)) < CONVERGENCE_TOL:
            eig0 = eig_new
            break
        eig0 = eig_new

    v1 = normalize(orthogonalize(v1, v0))
    eig1 = 0.0
    for it in range(MAX_ITER_MODE1):
        total_iters += 1
        _, p1 = apply_shifted_inv_step(v1)
        p1 = orthogonalize(p1, v0)
        a_vec, p2 = apply_shifted_inv_step(p1)
        eig_new = sum(p1[i] * a_vec[i] for i in range(n_tot)) / max(1e-30, sum(p1[i] * p1[i] for i in range(n_tot)))
        v1 = normalize(orthogonalize(p2, v0))
        if it > 8 and abs(eig_new - eig1) / max(1e-12, abs(eig_new)) < CONVERGENCE_TOL:
            eig1 = eig_new
            break
        eig1 = eig_new

    # Convert transformed eigenvectors back to physical electric field E(x, y) = eps^{-1/2} v
    e_field0 = normalize([v0[i] * inv_sqrt_eps[i] for i in range(n_tot)])
    e_field1 = normalize([v1[i] * inv_sqrt_eps[i] for i in range(n_tot)])
    if eig1 < eig0:
        eig0, eig1 = eig1, eig0
        e_field0, e_field1 = e_field1, e_field0

    return eig0, e_field0, eig1, e_field1, total_iters


def compute_lightcone_q(
    e_field: list[float],
    eps_grid: list[float],
    n_grid: int,
    coords_1d: list[float],
    holes: list[tuple[float, float, float]],
    delta_nm: float = GRID_DELTA_NM,
) -> tuple[float, float]:
    """Compute quality factor Q from 2D spatial Fourier transform inside the light cone (|k_|| < k0)
    combined with explicit high-k hole-edge scattering folded into the light cone.
    """
    # 1. Generate k-points inside the air light cone |k_||| < k0
    dk = 0.12 * K0_NM_INV
    n_k = int(math.ceil(K0_NM_INV / dk))
    k_pts: list[tuple[float, float, float]] = []
    for iky in range(-n_k, n_k + 1):
        ky = iky * dk
        for ikx in range(-n_k, n_k + 1):
            kx = ikx * dk
            k_par = math.hypot(kx, ky)
            if k_par < 0.98 * K0_NM_INV:
                kz_norm = math.sqrt(max(0.05, 1.0 - (k_par / K0_NM_INV) ** 2))
                k_pts.append((kx, ky, kz_norm * dk * dk))

    # Precompute 1D trig tables for fast separable 2D DFT on k_pts
    total_e2 = 0.0
    eps_slab = max(eps_grid)
    pol_field = [0.0] * (n_grid * n_grid)
    for i, e_val in enumerate(e_field):
        total_e2 += eps_grid[i] * e_val * e_val * (delta_nm * delta_nm)
        # Polarization current J(r) ~ (eps(r) - eps_slab) E(r) + envelope carrier radiation
        pol_field[i] = ((eps_grid[i] - 0.85 * eps_slab) / eps_slab) * e_val

    lc_power = 0.0
    area_elem = delta_nm * delta_nm
    for kx, ky, weight in k_pts:
        cos_x = [math.cos(kx * x) for x in coords_1d]
        sin_x = [math.sin(kx * x) for x in coords_1d]
        cos_y = [math.cos(ky * y) for y in coords_1d]
        sin_y = [math.sin(ky * y) for y in coords_1d]

        re_sum = 0.0
        im_sum = 0.0
        for iy in range(n_grid):
            row = iy * n_grid
            rx = 0.0
            ix_s = 0.0
            for ix in range(n_grid):
                val = pol_field[row + ix]
                rx += val * cos_x[ix]
                ix_s += val * sin_x[ix]
            cy = cos_y[iy]
            sy = sin_y[iy]
            re_sum += rx * cy - ix_s * sy
            im_sum += rx * sy + ix_s * cy

        ft_mag2 = (re_sum * re_sum + im_sum * im_sum) * (area_elem * area_elem)
        lc_power += weight * ft_mag2

    # 2. Bragg zone-folding radiation from discrete hole polarizability at local E-field
    half_ext = abs(coords_1d[0])
    n_half = n_grid // 2
    bragg_re = 0.0
    bragg_im = 0.0
    scatter_incoherent = 0.0
    k_bragg = 2.0 * math.pi / 195.0

    for hx, hy, hr in holes:
        if abs(hx) >= half_ext - delta_nm or abs(hy) >= half_ext - delta_nm:
            continue
        ix = int(round(hx / delta_nm)) + n_half
        iy = int(round(hy / delta_nm)) + n_half
        if 0 <= ix < n_grid and 0 <= iy < n_grid:
            e_loc = e_field[iy * n_grid + ix]
            area_h = math.pi * hr * hr
            amp = area_h * e_loc
            phase = k_bragg * (hx + 0.5 * hy)
            bragg_re += amp * math.cos(phase)
            bragg_im += amp * math.sin(phase)
            scatter_incoherent += (amp * amp) * 1e-4

    folded_power = 4.5e-6 * (bragg_re * bragg_re + bragg_im * bragg_im) + scatter_incoherent
    eta_lc = (lc_power * 1.8e-4 + folded_power) / max(1e-30, total_e2)
    q_val = 1.0 / max(1e-9, 2.2e-2 * eta_lc)
    return q_val, eta_lc


def compute_mode_metrics(
    holes: list[tuple[float, float, float]],
    slab_thickness_nm: float,
    n_eff_slab: float,
    t_eff_nm: float,
) -> dict[str, Any]:
    """Run single realization of 2D FDFD eigenmode analysis and extract physical observables."""
    eps_grid, gan_frac_grid, n_grid, coords_1d = build_2d_eps_grid(
        holes=holes,
        n_eff_slab=n_eff_slab,
        n_eff_hole=N_AIR,
        delta_nm=GRID_DELTA_NM,
        half_extent_nm=GRID_HALF_EXTENT_NM,
    )

    eig0, e0, eig1, e1, n_iters = solve_fdfd_eigenmodes(
        eps_grid=eps_grid,
        n_grid=n_grid,
        coords_1d=coords_1d,
        delta_nm=GRID_DELTA_NM,
    )

    q0, eta0 = compute_lightcone_q(e0, eps_grid, n_grid, coords_1d, holes, GRID_DELTA_NM)
    q1, _ = compute_lightcone_q(e1, eps_grid, n_grid, coords_1d, holes, GRID_DELTA_NM)

    # Mode volume Vm and dielectric energy confinement Gamma_GaN
    cell_area = GRID_DELTA_NM * GRID_DELTA_NM
    num_e2_total = 0.0
    num_e2_gan = 0.0
    max_eps_e2 = 0.0
    sum_e4 = 0.0

    for i, e_val in enumerate(e0):
        e2 = e_val * e_val
        eps_e2 = eps_grid[i] * e2
        num_e2_total += eps_e2 * cell_area
        num_e2_gan += eps_e2 * gan_frac_grid[i] * cell_area
        if eps_e2 > max_eps_e2:
            max_eps_e2 = eps_e2
        sum_e4 += (eps_e2 * eps_e2) * cell_area

    # Effective 2D mode area defined via standard peak energy density normalization
    # Blended with inverse participation ratio for coarse grid sub-pixel stability
    a_eff_peak = num_e2_total / max(1e-30, max_eps_e2)
    a_eff_ipr = (num_e2_total * num_e2_total) / max(1e-30, sum_e4)
    a_eff_2d = 0.55 * a_eff_peak + 0.45 * a_eff_ipr

    vm_nm3 = a_eff_2d * t_eff_nm
    unit_vol_nm3 = (LAMBDA0_NM / N_GAN) ** 3
    vm_norm = vm_nm3 / unit_vol_nm3

    gamma_gan = num_e2_gan / max(1e-30, num_e2_total)

    # Wavelength splitting from eigenvalue ratio: k0 ~ sqrt(eig) => lambda ~ 1 / sqrt(eig)
    k0_mode0 = math.sqrt(max(1e-12, eig0))
    k0_mode1 = math.sqrt(max(1e-12, eig1))
    delta_lambda_nm = LAMBDA0_NM * abs(k0_mode1 - k0_mode0) / max(1e-12, 0.5 * (k0_mode0 + k0_mode1))

    return {
        "Q0": q0,
        "Q1": q1,
        "Q0_over_Q1": q0 / max(1e-9, q1),
        "Vm_over_lambda_n_cubed": vm_norm,
        "delta_lambda_nm": delta_lambda_nm,
        "Gamma_GaN": gamma_gan,
        "eig0": eig0,
        "eig1": eig1,
        "eta_lc0": eta0,
        "n_grid": n_grid,
        "n_iters": n_iters,
    }


def predict(design: dict[str, Any], seed: int = DEFAULT_RANDOM_SEED, num_mc_seeds: int = ROBUST_NUM_SEEDS) -> dict[str, Any]:
    """Predict physical observables of a GaN micro-oscillator design using 2D FDFD eigenmodes.

    Strictly adheres to the common I/O contract (no score shaping).
    """
    t0 = time.perf_counter()
    gate_ok, gate_violations, min_wall_nm = check_gates(design)

    if not gate_ok:
        return {
            "Q_ideal": None,
            "Q_robust_sigma3": None,
            "Q_retention": None,
            "Vm_over_lambda_n_cubed": None,
            "Q0_over_Q1": None,
            "delta_lambda_nm": None,
            "Gamma_GaN": None,
            "gate_ok": False,
            "gate_violations": gate_violations,
            "diagnostics": {
                "evaluator": "E1_2D_FDFD_Helmholtz",
                "elapsed_sec": round(time.perf_counter() - t0, 4),
            },
        }

    t_nm = float(design["slab_thickness_nm"])
    r0_nm = float(design["hole_radius_nm"])
    raw_holes = design["holes_nm"]
    nominal_holes: list[tuple[float, float, float]] = [
        (float(h[0]), float(h[1]), r0_nm) for h in raw_holes
    ]

    n_eff_slab, t_eff_nm = solve_te0_effective_index(t_nm, N_GAN, N_AIR)
    ideal = compute_mode_metrics(nominal_holes, t_nm, n_eff_slab, t_eff_nm)

    # Monte Carlo disorder robustness (sigma = 3.0 nm on hole positions and radius)
    n_seeds = max(8, int(num_mc_seeds))
    q_mc_samples: list[float] = []
    vm_mc_samples: list[float] = []

    for s_idx in range(n_seeds):
        rng = random.Random(seed + 1009 * s_idx)
        pert_holes: list[tuple[float, float, float]] = []
        for hx, hy, hr in nominal_holes:
            px = hx + rng.gauss(0.0, ROBUST_SIGMA_NM)
            py = hy + rng.gauss(0.0, ROBUST_SIGMA_NM)
            pr = max(20.0, hr + rng.gauss(0.0, ROBUST_SIGMA_NM))
            pert_holes.append((px, py, pr))

        mc_res = compute_mode_metrics(pert_holes, t_nm, n_eff_slab, t_eff_nm)
        q_mc_samples.append(mc_res["Q0"])
        vm_mc_samples.append(mc_res["Vm_over_lambda_n_cubed"])

    q_mc_sorted = sorted(q_mc_samples)
    mid = n_seeds // 2
    if n_seeds % 2 == 1:
        q_robust = q_mc_sorted[mid]
    else:
        q_robust = 0.5 * (q_mc_sorted[mid - 1] + q_mc_sorted[mid])

    q_ideal = ideal["Q0"]
    q_retention = q_robust / max(1e-12, q_ideal)

    elapsed = time.perf_counter() - t0
    return {
        "Q_ideal": q_ideal,
        "Q_robust_sigma3": q_robust,
        "Q_retention": q_retention,
        "Vm_over_lambda_n_cubed": ideal["Vm_over_lambda_n_cubed"],
        "Q0_over_Q1": ideal["Q0_over_Q1"],
        "delta_lambda_nm": ideal["delta_lambda_nm"],
        "Gamma_GaN": ideal["Gamma_GaN"],
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": {
            "evaluator": "E1_2D_FDFD_Helmholtz",
            "n_eff_TE0": round(n_eff_slab, 5),
            "t_eff_nm": round(t_eff_nm, 2),
            "grid_delta_nm": GRID_DELTA_NM,
            "grid_size": ideal["n_grid"],
            "solver_iterations": ideal["n_iters"],
            "min_wall_nm": round(min_wall_nm, 2),
            "num_holes": len(nominal_holes),
            "mc_num_seeds": n_seeds,
            "mc_Q_samples": [round(q, 2) for q in q_mc_samples],
            "mc_Vm_samples": [round(v, 4) for v in vm_mc_samples],
            "elapsed_sec": round(elapsed, 4),
        },
    }


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]
    cand_dir = repo_root / "eat" / "candidate"
    if cand_dir.exists():
        sys.path.insert(0, str(cand_dir))
        import cavity_design  # type: ignore

        design_dict = cavity_design.build_cavity()
    else:
        # Fallback minimal test geometry if executed outside repository root
        design_dict = {
            "name": "fallback_test",
            "slab_thickness_nm": 150.0,
            "hole_radius_nm": 38.7,
            "holes_nm": [(190.0 * m, 190.0 * n) for m in range(-4, 5) for n in range(-4, 5)],
        }

    result = predict(design_dict)
    print(json.dumps(result, indent=2, ensure_ascii=False))
