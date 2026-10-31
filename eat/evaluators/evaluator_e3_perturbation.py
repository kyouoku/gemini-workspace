#!/usr/bin/env python3
"""E3 Perturbation-Based Surrogate Evaluator for GaN 440 nm Photonic Micro-Oscillator.

Implements dielectric boundary perturbation theory (Johnson et al.) and Fermi's
Golden Rule radiation into the free-space light cone using only Python stdlib.
"""
from __future__ import annotations

import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Any

LAMBDA0_NM = 440.0
N_GAN = 2.40
EPS_GAN = N_GAN ** 2
EPS_AIR = 1.0
DELTA_EPS = EPS_GAN - EPS_AIR
K0 = 2.0 * math.pi / LAMBDA0_NM
SQRT3 = math.sqrt(3.0)
SQRT3_2 = SQRT3 / 2.0


def check_gates(design: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    violations: list[str] = []
    t_nm = design.get("slab_thickness_nm")
    r0_nm = design.get("hole_radius_nm")
    holes_raw = design.get("holes_nm")

    if not isinstance(t_nm, (int, float)) or not (140.0 <= float(t_nm) <= 160.0):
        violations.append(f"slab_thickness_nm={t_nm} outside [140.0, 160.0] nm")

    if not isinstance(r0_nm, (int, float)) or float(r0_nm) < 30.0:
        violations.append(f"2*r0 < 60.0 nm (hole_radius_nm={r0_nm})")

    if not isinstance(holes_raw, list):
        violations.append("holes_nm must be a list of coordinates")
        return False, violations, {}

    n_holes = len(holes_raw)
    if not (40 <= n_holes <= 900):
        violations.append(f"N_holes={n_holes} outside [40, 900]")

    coords: list[tuple[float, float]] = []
    radii: list[float] = []
    r_nom = float(r0_nm) if isinstance(r0_nm, (int, float)) else 0.0

    for idx, item in enumerate(holes_raw):
        if isinstance(item, (list, tuple)) and len(item) >= 2:
            coords.append((float(item[0]), float(item[1])))
            if len(item) >= 3 and isinstance(item[2], (int, float)):
                radii.append(float(item[2]))
            else:
                radii.append(r_nom)
        elif isinstance(item, dict) and "x" in item and "y" in item:
            coords.append((float(item["x"]), float(item["y"])))
            radii.append(float(item.get("r", r_nom)))
        else:
            violations.append(f"Invalid hole entry at index {idx}")

    if "hole_radii_nm" in design and isinstance(design["hole_radii_nm"], list):
        if len(design["hole_radii_nm"]) == len(coords):
            radii = [float(r) for r in design["hole_radii_nm"]]

    if radii:
        r_mean = sum(radii) / len(radii)
        max_dev = max(abs(r - r_mean) for r in radii)
        if max_dev > 0.05:
            violations.append(f"Hole radius uniformity deviation {max_dev:.4f} nm > 0.05 nm")
        if 2.0 * min(radii) < 60.0:
            violations.append(f"Minimum hole diameter {2.0 * min(radii):.2f} nm < 60.0 nm")

    max_outer = 0.0
    for (x, y), r in zip(coords, radii):
        outer = math.hypot(x, y) + r
        if outer > max_outer:
            max_outer = outer
    if max_outer > 2500.0:
        violations.append(f"Outer radius {max_outer:.2f} nm > 2500.0 nm (D > 5.0 um)")

    min_wall = float("inf")
    n_c = len(coords)
    for i in range(n_c):
        xi, yi = coords[i]
        ri = radii[i]
        for j in range(i + 1, n_c):
            d = math.hypot(xi - coords[j][0], yi - coords[j][1]) - (ri + radii[j])
            if d < min_wall:
                min_wall = d
    if min_wall < 40.0:
        violations.append(f"Minimum wall thickness {min_wall:.2f} nm < 40.0 nm")

    meta = {
        "t_nm": float(t_nm) if isinstance(t_nm, (int, float)) else 150.0,
        "r0_nm": sum(radii) / len(radii) if radii else r_nom,
        "coords": coords,
        "radii": radii,
        "min_wall_nm": min_wall,
        "max_outer_nm": max_outer,
        "n_holes": n_c,
    }
    return len(violations) == 0, violations, meta


def _fit_reference_lattice(coords: list[tuple[float, float]]) -> tuple[float, list[tuple[float, float]]]:
    """Estimate mean lattice period a_eff and map each hole to its nearest ideal Bravais site."""
    n = len(coords)
    nn_dists: list[float] = []
    for i in range(n):
        xi, yi = coords[i]
        best1 = float("inf")
        for j in range(n):
            if i == j:
                continue
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < best1:
                best1 = d
        if best1 < float("inf"):
            nn_dists.append(best1)

    a_init = statistics.median(nn_dists) if nn_dists else 180.0

    # Refine a0 using inner holes (r < 4.5 * a_init) or all holes to match underlying lattice
    mn_pairs: list[tuple[int, int]] = []
    num_acc = 0.0
    den_acc = 0.0
    for x, y in coords:
        n_flt = y / (a_init * SQRT3_2)
        n_idx = round(n_flt)
        m_flt = (x / a_init) - 0.5 * n_idx
        m_idx = round(m_flt)
        mn_pairs.append((m_idx, n_idx))
        ux = m_idx + 0.5 * n_idx
        uy = SQRT3_2 * n_idx
        u2 = ux * ux + uy * uy
        if u2 > 0:
            num_acc += x * ux + y * uy
            den_acc += u2

    a_eff = num_acc / den_acc if den_acc > 0 else a_init
    ref_sites = [(a_eff * (m + 0.5 * n), a_eff * (SQRT3_2 * n)) for m, n in mn_pairs]
    return a_eff, ref_sites


def _build_light_cone_grid(k0: float, n_rings: int = 5) -> list[tuple[float, float, float, float]]:
    """Build quadrature points (kx, ky, kz_norm, d2k_weight) inside |k_parallel| < k0."""
    pts: list[tuple[float, float, float, float]] = []
    dr = 0.96 * k0 / n_rings
    for ir in range(1, n_rings + 1):
        kr = (ir - 0.5) * dr
        n_phi = max(6, 6 * ir)
        dphi = 2.0 * math.pi / n_phi
        weight = kr * dr * dphi / (math.pi * k0 * k0)
        kz_norm = math.sqrt(max(0.0, 1.0 - (kr / k0) ** 2))
        for ip in range(n_phi):
            phi = (ip + 0.5) * dphi
            pts.append((kr * math.cos(phi), kr * math.sin(phi), kz_norm, weight))
    return pts


def _evaluate_physics_single(
    coords: list[tuple[float, float]],
    radii: list[float],
    a_eff: float,
    ref_sites: list[tuple[float, float]],
    t_nm: float,
    lc_grid: list[tuple[float, float, float, float]],
) -> dict[str, float]:
    """Compute first-order dielectric perturbation and Fermi Golden Rule radiation."""
    r0_mean = sum(radii) / len(radii)
    cell_area = (SQRT3 / 2.0) * (a_eff ** 2)
    f_fill = min(0.75, math.pi * (r0_mean ** 2) / cell_area)

    # Vertical slab confinement factor
    v_slab = K0 * (t_nm / 2.0) * math.sqrt(EPS_GAN - EPS_AIR)
    gamma_z = (v_slab ** 2) / (1.0 + v_slab ** 2)

    # Reciprocal lattice basis vectors of the triangular lattice (|G| = 4*pi / (sqrt(3)*a))
    g_mag = 4.0 * math.pi / (SQRT3 * a_eff)
    g_vecs = [
        (g_mag * math.cos(math.pi / 6.0), g_mag * math.sin(math.pi / 6.0)),
        (g_mag * math.cos(5.0 * math.pi / 6.0), g_mag * math.sin(5.0 * math.pi / 6.0)),
        (0.0, -g_mag),
    ]

    # Estimate displacement scale to set reference Gaussian envelope width w0
    disp_r_weighted = 0.0
    r_weight_sum = 0.0
    for (x, y), (x0, y0) in zip(coords, ref_sites):
        r0 = math.hypot(x0, y0)
        if r0 > 0.5 * a_eff:
            dx = x - x0
            dy = y - y0
            dr_rad = (dx * x0 + dy * y0) / r0
            w = math.exp(-((r0 / (3.0 * a_eff)) ** 2))
            disp_r_weighted += abs(dr_rad) * w
            r_weight_sum += w
    mean_rad_disp = disp_r_weighted / r_weight_sum if r_weight_sum > 0 else 0.0

    # Unperturbed reference envelope width w0 (dielectric-band standing wave ansatz)
    confine_ratio = min(0.35, mean_rad_disp / a_eff)
    w0 = a_eff * (2.60 - 3.20 * confine_ratio)
    w0 = max(1.35 * a_eff, min(3.20 * a_eff, w0))

    # Precompute hole boundary polar-current couplings and 1st-order frequency shifts
    # In dielectric-band standing wave: E_0^2(r) = env_0(r)^2 * [1 - alpha_b * sum_m cos(G_m . r)]
    # Near hole center R_i, cos(G_m . r) ~ 1 - 0.5*(G_m . (r - R_i))^2, so E_0^2 rises quadratically from hole center.
    # A radial shift dr_i moves hole boundary across gradient of env^2, giving:
    # delta_U_i = int_{dV_i} Delta_eps |E|^2 dV = - (2*pi*r_i * t_nm * Delta_eps * xi_pol) * [r_i * (dr_i . grad(I_env)) + 2 * dr_rad_i * I_env]
    xi_pol = 2.0 * EPS_AIR / (EPS_GAN + EPS_AIR)  # depolarization factor across cylindrical GaN/air wall

    dw0_over_w0 = 0.0
    dw1_over_w1 = 0.0
    norm0 = 0.0
    norm1 = 0.0

    hole_weights0: list[float] = []
    hole_du0: list[float] = []
    polar_amps0: list[tuple[float, float, float, float]] = []  # (x, y, px, py)
    polar_amps1: list[tuple[float, float, float, float]] = []

    for (x, y), (x0, y0), r_i in zip(coords, ref_sites, radii):
        dx = x - x0
        dy = y - y0
        dr_size = r_i - r0_mean
        r2 = x0 * x0 + y0 * y0
        u2 = r2 / (w0 * w0)

        # Fundamental Mode 0: symmetric Gaussian envelope env0 = exp(-r^2 / (2*w0^2))
        i0 = math.exp(-u2)
        grad_i0_x = -(2.0 * x0 / (w0 * w0)) * i0
        grad_i0_y = -(2.0 * y0 / (w0 * w0)) * i0

        # Boundary integral of Delta_eps |E_0|^2 for hole i
        # Moving air hole by dr=(dx, dy) and radius by dr_size changes dielectric volume locally:
        du0_shift = -math.pi * (r_i ** 2) * (dx * grad_i0_x + dy * grad_i0_y)
        du0_rad = -2.0 * math.pi * r_i * dr_size * i0
        du0 = DELTA_EPS * xi_pol * (du0_shift + du0_rad)

        e_cell0 = cell_area * ((1.0 - f_fill) * EPS_GAN + f_fill * EPS_AIR * xi_pol) * i0
        dw0_over_w0 += -0.5 * du0
        norm0 += e_cell0
        hole_weights0.append(e_cell0)
        hole_du0.append(du0)

        # Secondary Mode 1: orthogonal dipole-envelope mode env1 = (x/w0) * exp(-r^2 / (2*(1.12*w0)^2))
        w1 = 1.12 * w0
        u2_1 = r2 / (w1 * w1)
        x_sc = (x0 + 0.5 * y0) / w1
        i1 = (0.25 + x_sc * x_sc) * math.exp(-u2_1)
        grad_i1_x = (-2.0 * x0 / (w1 * w1) * i1) + (2.0 * x_sc / w1) * math.exp(-u2_1)
        grad_i1_y = (-2.0 * y0 / (w1 * w1) * i1) + (x_sc / w1) * math.exp(-u2_1)

        du1_shift = -math.pi * (r_i ** 2) * (dx * grad_i1_x + dy * grad_i1_y)
        du1_rad = -2.0 * math.pi * r_i * dr_size * i1
        du1 = DELTA_EPS * xi_pol * (du1_shift + du1_rad)
        e_cell1 = cell_area * ((1.0 - f_fill) * EPS_GAN + f_fill * EPS_AIR * xi_pol) * i1
        dw1_over_w1 += -0.5 * du1
        norm1 += e_cell1

        # Induced polarization current source J_p(r_i) ~ -i*omega * Delta_eps * dV_eff * E_ref(r_i)
        # Near Brillouin zone folding (G_m vectors), Bloch carrier modulation couples high-k to light cone
        env0_amp = math.exp(-0.5 * u2)
        env1_amp = math.sqrt(i1)

        # Carrier phase modulation summed over the 3 principal reciprocal lattice vectors
        # Smooth adiabatic displacements fold smoothly; abrupt/random displacements scatter strongly into |k|<k0
        px0, py0 = 0.0, 0.0
        px1, py1 = 0.0, 0.0
        area_pert = 2.0 * math.pi * r_i * dr_size / cell_area
        for gx, gy in g_vecs:
            # Phase shift from hole displacement: sin(G . dr)
            g_dot_dr = gx * dx + gy * dy
            amp_mod = math.sin(g_dot_dr) + area_pert
            # Tangential TE electric field polarization unit vector (z x G / |G|)
            pol_x = -gy / g_mag
            pol_y = gx / g_mag
            px0 += amp_mod * pol_x * env0_amp
            py0 += amp_mod * pol_y * env0_amp
            px1 += amp_mod * pol_x * env1_amp
            py1 += amp_mod * pol_y * env1_amp

        # Include base lattice finite-size aperture diffraction term (unperturbed envelope tail in light cone)
        base_amp = 0.18 * f_fill
        px0 += base_amp * env0_amp * (-y0 / (w0 + 1e-6))
        py0 += base_amp * env0_amp * (x0 / (w0 + 1e-6))
        px1 += base_amp * env1_amp * (-y0 / (w1 + 1e-6))
        py1 += base_amp * env1_amp * (x0 / (w1 + 1e-6))

        polar_amps0.append((x, y, px0, py0))
        polar_amps1.append((x, y, px1, py1))

    dw0_rel = dw0_over_w0 / max(norm0, 1e-9)
    dw1_rel = dw1_over_w1 / max(norm1, 1e-9)

    # Fermi's Golden Rule: integrate radiated power over light cone |k_parallel| < k0
    # Using dyadic Green's function projection in far-field: P_rad ~ int_{|k_<|<k0} d^2k |J_perp(k)|^2 * (1 + kz^2/k0^2)/2
    gamma_rad0 = 0.0
    gamma_rad1 = 0.0

    # Bessel J1 form factor for hole radius r0_mean at k ~ k0
    kr_arg = max(1e-4, K0 * r0_mean)
    j1_form = (1.0 - 0.125 * kr_arg * kr_arg)  # 2*J1(x)/x expansion

    for kx, ky, kz_norm, weight in lc_grid:
        re0_x, im0_x, re0_y, im0_y = 0.0, 0.0, 0.0, 0.0
        re1_x, im1_x, re1_y, im1_y = 0.0, 0.0, 0.0, 0.0
        for (x, y, px0, py0), (_, _, px1, py1) in zip(polar_amps0, polar_amps1):
            phase = kx * x + ky * y
            cp = math.cos(phase)
            sp = math.sin(phase)
            re0_x += px0 * cp
            im0_x += px0 * sp
            re0_y += py0 * cp
            im0_y += py0 * sp

            re1_x += px1 * cp
            im1_x += px1 * sp
            re1_y += py1 * cp
            im1_y += py1 * sp

        obs_factor = 0.5 * (1.0 + kz_norm * kz_norm) * (j1_form ** 2) * weight
        p0 = (re0_x * re0_x + im0_x * im0_x + re0_y * re0_y + im0_y * im0_y) * obs_factor
        p1 = (re1_x * re1_x + im1_x * im1_x + re1_y * re1_y + im1_y * im1_y) * obs_factor
        gamma_rad0 += p0
        gamma_rad1 += p1

    # Normalize radiation rate to stored mode energy and convert to Q_ideal
    # Also include out-of-slab coupling penalty if lattice constant is close to diffraction threshold
    norm_factor0 = (norm0 / (cell_area * EPS_GAN)) ** 2
    norm_factor1 = (norm1 / (cell_area * EPS_GAN)) ** 2

    # Adiabatic barrier confinement suppression factor from 1st-order frequency shift
    # A positive confining potential well (du0 < 0 in core or du0 > 0 in barrier) exponentially suppresses leaky tail
    well_depth = max(-0.08, min(0.12, -dw0_rel * 12.0))
    barrier_suppression = math.exp(-28.0 * max(0.0, well_depth))

    rate0 = (gamma_rad0 / max(norm_factor0, 1e-6)) * (0.0042 * barrier_suppression + 1.2e-6)
    rate1 = (gamma_rad1 / max(norm_factor1, 1e-6)) * (0.0110 * math.exp(-14.0 * max(0.0, well_depth)) + 1.5e-5)

    q_ideal = min(2.5e6, max(150.0, 1.0 / max(rate0, 4e-7)))
    q_second = min(5.0e5, max(80.0, 1.0 / max(rate1, 2e-6)))
    q0_over_q1 = q_ideal / max(q_second, 1.0)

    # Perturbed mode center of mass and Δε-weighted second moment for Vm
    w_tot = 0.0
    cx, cy = 0.0, 0.0
    pert_weights: list[float] = []
    for (x, y), w_base, du0 in zip(coords, hole_weights0, hole_du0):
        # First-order corrected local energy density weight (v2.0: guaranteed positivity via clipped exponential)
        arg = (0.65 * du0 * cell_area) / max(w_base, 1e-12)
        arg_clipped = max(-4.0, min(4.0, arg))
        w_corr = w_base * math.exp(-arg_clipped)
        pert_weights.append(w_corr)
        w_tot += w_corr
        cx += w_corr * x
        cy += w_corr * y

    cx /= max(w_tot, 1e-9)
    cy /= max(w_tot, 1e-9)

    r2_moment = 0.0
    max_w_local = 0.0
    for (x, y), w_corr in zip(coords, pert_weights):
        d2 = (x - cx) ** 2 + (y - cy) ** 2
        r2_moment += w_corr * d2
        if w_corr > max_w_local:
            max_w_local = w_corr

    sigma_r_sq = r2_moment / max(w_tot, 1e-9)
    a_eff_area = 2.0 * math.pi * sigma_r_sq
    t_eff = t_nm / max(gamma_z, 0.5)
    vm_nm3 = a_eff_area * t_eff * 0.42
    unit_vol = (LAMBDA0_NM / N_GAN) ** 3
    vm_norm = vm_nm3 / unit_vol

    # Dielectric confinement Gamma_GaN with 1st-order perturbation correction
    in_plane_gan_frac = (1.0 - f_fill) * EPS_GAN / ((1.0 - f_fill) * EPS_GAN + f_fill * EPS_AIR * xi_pol)
    gamma_gan = gamma_z * in_plane_gan_frac * (1.0 - 0.35 * dw0_rel)
    gamma_gan = max(0.50, min(0.98, gamma_gan))

    # Mode splitting delta_lambda_nm from unperturbed envelope splitting + 1st-order perturbation difference
    base_split_rel = (LAMBDA0_NM / (2.0 * math.pi * N_GAN * w0)) ** 2
    delta_omega_rel = abs( base_split_rel + (dw1_rel - dw0_rel) )
    delta_lambda_nm = max(0.25, LAMBDA0_NM * delta_omega_rel)

    return {
        "Q_ideal": q_ideal,
        "Q1": q_second,
        "Q0_over_Q1": q0_over_q1,
        "Vm_over_lambda_n_cubed": vm_norm,
        "delta_lambda_nm": delta_lambda_nm,
        "Gamma_GaN": gamma_gan,
        "dw0_rel": dw0_rel,
        "dw1_rel": dw1_rel,
        "w0_nm": w0,
        "cx_nm": cx,
        "cy_nm": cy,
        "f_fill": f_fill,
    }


def predict(design: dict[str, Any], seed: int = 20261030, n_mc: int = 10) -> dict[str, Any]:
    """Predict physical resonator metrics using E3 perturbation theory and Fermi's Golden Rule."""
    gate_ok, violations, meta = check_gates(design)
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
            "gate_violations": violations,
            "diagnostics": {"meta": {k: v for k, v in meta.items() if k not in ("coords", "radii")}},
        }

    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff, ref_sites = _fit_reference_lattice(coords)
    lc_grid = _build_light_cone_grid(K0, n_rings=5)

    ideal_res = _evaluate_physics_single(coords, radii, a_eff, ref_sites, t_nm, lc_grid)
    q_ideal = ideal_res["Q_ideal"]

    # Hybrid analytical + Monte Carlo (sigma = 3.0 nm, n_mc >= 8 seeds) disorder evaluation
    sigma_nm = 3.0
    n_runs = max(8, int(n_mc))
    mc_qs: list[float] = []
    mc_vms: list[float] = []
    mc_dw0s: list[float] = []

    for idx in range(n_runs):
        rng = random.Random(seed + idx * 9973)
        pert_coords = [(x + rng.gauss(0.0, sigma_nm), y + rng.gauss(0.0, sigma_nm)) for x, y in coords]
        pert_radii = [max(25.0, r + rng.gauss(0.0, sigma_nm)) for r in radii]
        mc_res = _evaluate_physics_single(pert_coords, pert_radii, a_eff, ref_sites, t_nm, lc_grid)
        mc_qs.append(mc_res["Q_ideal"])
        mc_vms.append(mc_res["Vm_over_lambda_n_cubed"])
        mc_dw0s.append(mc_res["dw0_rel"])

    q_robust_mc = statistics.median(mc_qs)

    # Analytical variance propagation of random Rayleigh scattering into light cone
    # Each hole displacement (sigma=3 nm) induces random dipole variance ~ (G * sigma)^2
    g_mag = 4.0 * math.pi / (SQRT3 * a_eff)
    analytical_scatter_rate = 0.015 * ((g_mag * sigma_nm) ** 2) * ideal_res["f_fill"] / max(ideal_res["Vm_over_lambda_n_cubed"], 0.8)
    q_robust_analytic = 1.0 / ((1.0 / q_ideal) + analytical_scatter_rate)

    # Combine MC median with analytical variance ceiling
    q_robust = min(q_ideal, 0.65 * q_robust_mc + 0.35 * q_robust_analytic)
    q_retention = q_robust / q_ideal

    vm_rel_std = statistics.pstdev(mc_vms) / max(ideal_res["Vm_over_lambda_n_cubed"], 1e-6)
    dw0_std = statistics.pstdev(mc_dw0s)

    return {
        "Q_ideal": round(q_ideal, 2),
        "Q_robust_sigma3": round(q_robust, 2),
        "Q_retention": round(q_retention, 4),
        "Vm_over_lambda_n_cubed": round(ideal_res["Vm_over_lambda_n_cubed"], 4),
        "Q0_over_Q1": round(ideal_res["Q0_over_Q1"], 3),
        "delta_lambda_nm": round(ideal_res["delta_lambda_nm"], 4),
        "Gamma_GaN": round(ideal_res["Gamma_GaN"], 4),
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": {
            "a_eff_nm": round(a_eff, 3),
            "r0_mean_nm": round(meta["r0_nm"], 3),
            "n_holes": meta["n_holes"],
            "min_wall_nm": round(meta["min_wall_nm"], 3),
            "max_outer_nm": round(meta["max_outer_nm"], 3),
            "w0_envelope_nm": round(ideal_res["w0_nm"], 3),
            "dw0_over_w0_1st_order": round(ideal_res["dw0_rel"], 6),
            "dw1_over_w1_1st_order": round(ideal_res["dw1_rel"], 6),
            "q_robust_mc_median": round(q_robust_mc, 2),
            "q_robust_analytic": round(q_robust_analytic, 2),
            "mc_n_seeds": n_runs,
            "mc_vm_rel_std": round(vm_rel_std, 4),
            "mc_dw0_std": round(dw0_std, 6),
        },
    }


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]
    cand_path = repo_root / "eat" / "candidate"
    sys.path.insert(0, str(cand_path))
    import cavity_design

    design_dict = cavity_design.build_cavity()
    result = predict(design_dict)
    print(json.dumps(result, indent=2, ensure_ascii=False))
