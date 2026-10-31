#!/usr/bin/env python3
"""E4 Surrogate Evaluator: Gaussian/Super-Gaussian Variational Ansatz + Bragg Reflection Model.

Predicts physical quantities of a GaN 440 nm uniform-hole photonic micro-oscillator
directly from its geometry dictionary using closed-form variational principles
and Hankel-transform light-cone projection (pure Python standard library).
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

LAMBDA0_NM = 440.0
N_GAN = 2.40
K0 = 2.0 * math.pi / LAMBDA0_NM
LAMBDA_N_NM = LAMBDA0_NM / N_GAN
SQRT3 = math.sqrt(3.0)


def check_gates(design: dict[str, Any]) -> tuple[bool, list[str], dict[str, float]]:
    """Independently check fabrication and physical hardware gates per eat/task.md §3."""
    violations: list[str] = []
    stats: dict[str, float] = {}

    if not isinstance(design, dict):
        return False, ["design must be a dict"], stats

    t_nm = design.get("slab_thickness_nm")
    r0_nm = design.get("hole_radius_nm")
    holes = design.get("holes_nm")

    if not isinstance(t_nm, (int, float)) or not (140.0 <= float(t_nm) <= 160.0):
        violations.append(f"slab_thickness_nm={t_nm} outside [140.0, 160.0] nm")
    else:
        stats["t_nm"] = float(t_nm)

    if not isinstance(r0_nm, (int, float)) or 2.0 * float(r0_nm) < 60.0:
        violations.append(f"2*hole_radius_nm={2.0 * float(r0_nm) if isinstance(r0_nm, (int, float)) else r0_nm} < 60.0 nm")
    else:
        stats["r0_nm"] = float(r0_nm)

    if "hole_radii_nm" in design and isinstance(design["hole_radii_nm"], list) and stats.get("r0_nm"):
        r_ref = stats["r0_nm"]
        max_dev = max((abs(float(r) - r_ref) for r in design["hole_radii_nm"]), default=0.0)
        if max_dev > 0.05:
            violations.append(f"hole radius uniformity deviation {max_dev:.4f} nm > 0.05 nm")

    if not isinstance(holes, list) or not (40 <= len(holes) <= 900):
        n_h = len(holes) if isinstance(holes, list) else -1
        violations.append(f"hole count {n_h} outside [40, 900]")
        return False, violations, stats

    n_holes = len(holes)
    stats["n_holes"] = float(n_holes)
    r0_val = stats.get("r0_nm", 30.0)

    coords: list[tuple[float, float]] = []
    max_outer = 0.0
    for idx, pt in enumerate(holes):
        if not isinstance(pt, (list, tuple)) or len(pt) < 2:
            violations.append(f"invalid hole coordinate at index {idx}")
            return False, violations, stats
        x, y = float(pt[0]), float(pt[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            violations.append(f"non-finite coordinate at index {idx}")
            return False, violations, stats
        coords.append((x, y))
        rad = math.hypot(x, y) + r0_val
        if rad > max_outer:
            max_outer = rad

    stats["max_outer_radius_nm"] = max_outer
    if max_outer > 2500.0:
        violations.append(f"outer radius {max_outer:.2f} nm > 2500.0 nm (D > 5.0 um)")

    w_min = float("inf")
    two_r0 = 2.0 * r0_val
    for i in range(n_holes):
        xi, yi = coords[i]
        for j in range(i + 1, n_holes):
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            w = d - two_r0
            if w < w_min:
                w_min = w

    stats["w_min_nm"] = w_min
    if w_min < 40.0:
        violations.append(f"minimum wall thickness w_min={w_min:.2f} nm < 40.0 nm")

    return len(violations) == 0, violations, stats


def _extract_radial_statistics(
    coords: list[tuple[float, float]], r0_nm: float
) -> dict[str, Any]:
    """Extract nearest-neighbor spacing, radial shell profile, and effective lattice constant."""
    n = len(coords)
    radii = [math.hypot(x, y) for x, y in coords]
    r_max = max(radii) if radii else 1000.0

    # Nearest-neighbor distances
    nn_dists: list[float] = []
    outer_nn: list[float] = []
    r_cut = 0.55 * r_max
    for i in range(n):
        xi, yi = coords[i]
        d_min = float("inf")
        for j in range(n):
            if i == j:
                continue
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < d_min:
                d_min = d
        nn_dists.append(d_min)
        if radii[i] >= r_cut:
            outer_nn.append(d_min)

    nn_sorted = sorted(nn_dists)
    a_median = nn_sorted[len(nn_sorted) // 2]
    if outer_nn:
        outer_sorted = sorted(outer_nn)
        a_outer = outer_sorted[len(outer_sorted) // 2]
    else:
        a_outer = a_median

    # Radial binning into concentric rings of width ~ a_outer
    dr = max(a_outer * 0.95, 120.0)
    n_bins = max(4, int(math.ceil(r_max / dr)))
    bin_r: list[float] = []
    bin_f: list[float] = []
    bin_a_loc: list[float] = []

    hole_area = math.pi * r0_nm * r0_nm
    f_bulk = (2.0 * math.pi / SQRT3) * ((r0_nm / a_outer) ** 2)

    for b in range(n_bins):
        r_in = b * dr
        r_out = (b + 1) * dr
        r_mid = 0.5 * (r_in + r_out)
        in_bin = [i for i, r in enumerate(radii) if r_in <= r < r_out]
        area_annulus = math.pi * (r_out * r_out - r_in * r_in)
        if in_bin:
            f_loc = min(0.75, (len(in_bin) * hole_area) / area_annulus)
            a_loc = sum(nn_dists[i] for i in in_bin) / len(in_bin)
        else:
            f_loc = f_bulk
            a_loc = a_outer
        bin_r.append(r_mid)
        bin_f.append(f_loc)
        bin_a_loc.append(a_loc)

    # Estimate displacement field u(r) = a_loc(r) - a_outer integrated, or local dilation div_u
    # In a chirped lattice x = x0 + u(r)*(x0/r), local cell area scales by (1 + u/r)*(1 + du/dr)
    # so local nearest-neighbor distance a_loc(r) / a_outer - 1 approximates local strain.
    strains = [(al - a_outer) / a_outer for al in bin_a_loc]

    # Angular anisotropy and dipole asymmetry in core (r < 0.65 * r_max)
    core_cut = 0.65 * r_max
    c2_re, c2_im, c1_re, c1_im, n_core = 0.0, 0.0, 0.0, 0.0, 0
    for i, (x, y) in enumerate(coords):
        r = radii[i]
        if 10.0 < r < core_cut:
            theta = math.atan2(y, x)
            rel_da = (nn_dists[i] - a_median) / a_median
            c1_re += rel_da * math.cos(theta)
            c1_im += rel_da * math.sin(theta)
            c2_re += rel_da * math.cos(2.0 * theta)
            c2_im += rel_da * math.sin(2.0 * theta)
            n_core += 1

    aniso_dipole = math.hypot(c1_re, c1_im) / max(1, n_core)
    aniso_quad = math.hypot(c2_re, c2_im) / max(1, n_core)

    return {
        "radii": radii,
        "nn_dists": nn_dists,
        "a_outer": a_outer,
        "a_median": a_median,
        "r_max": r_max,
        "f_bulk": f_bulk,
        "bin_r": bin_r,
        "bin_f": bin_f,
        "bin_a_loc": bin_a_loc,
        "strains": strains,
        "aniso_dipole": aniso_dipole,
        "aniso_quad": aniso_quad,
    }


def _solve_variational_envelope(
    coords: list[tuple[float, float]],
    r0_nm: float,
    t_nm: float,
    rad_stats: dict[str, Any],
    p_meta: float | None = None,
) -> dict[str, float]:
    """Determine variational parameters (sigma_env, p_env, centroid) minimizing H_var."""
    a_outer = rad_stats["a_outer"]
    r_max = rad_stats["r_max"]
    nn_dists = rad_stats["nn_dists"]
    radii = rad_stats["radii"]
    f_bulk = rad_stats["f_bulk"]

    # Effective slab index via vertical confinement approximation
    v_slab = K0 * t_nm * math.sqrt(N_GAN * N_GAN - 1.0)
    b_vert = v_slab / (v_slab + 1.45)
    n_slab = math.sqrt(1.0 + b_vert * (N_GAN * N_GAN - 1.0))
    n_eff = math.sqrt(max(1.2, (1.0 - f_bulk) * (n_slab ** 2) + f_bulk * 1.0))

    # Construct effective potential V_pot(r_i) at each hole site from local pitch & filling shift
    # In outward-chirped cavity (r_i shifted outward), core pitch increases -> higher dielectric fraction
    # near intermediate shell or steep confining barrier where chirp compresses the lattice.
    a_core_list = [nn_dists[i] for i, r in enumerate(radii) if r < 2.2 * a_outer]
    a_core = sum(a_core_list) / len(a_core_list) if a_core_list else a_outer
    max_nn = max(nn_dists) if nn_dists else a_outer
    min_nn = min(nn_dists) if nn_dists else a_outer
    chirp_span = (max_nn - min_nn) / a_outer

    # Estimate super-Gaussian exponent p from radial strain profile if not in metadata
    if p_meta is not None and 1.2 <= float(p_meta) <= 4.0:
        p_env = float(p_meta)
    else:
        if chirp_span > 0.03:
            p_env = min(2.6, max(1.8, 2.0 + 1.8 * chirp_span))
        else:
            p_env = 2.0

    # Potential barrier scale from local lattice compression/dilation relative to core
    # For an unperturbed lattice, outer boundary creates a natural hard-wall box of radius ~ 0.85 * r_max
    site_v: list[float] = []
    for i, r in enumerate(radii):
        da_rel = (nn_dists[i] - a_core) / a_outer
        # Restoring potential from lattice chirp barrier + outer finite-crystal boundary
        v_chirp = 3.6 * abs(da_rel) + 8.5 * max(0.0, -da_rel)
        v_bound = 1.8 * ((r / (0.82 * r_max)) ** 4)
        site_v.append(v_chirp + v_bound)

    # Estimate mode center of mass (x_cm, y_cm) weighted by inverse potential / central proximity
    w_sum, x_cm, y_cm = 0.0, 0.0, 0.0
    sigma_guess = 1.85 * a_outer
    for i, (x, y) in enumerate(coords):
        r = radii[i]
        w = math.exp(-((r / (1.5 * sigma_guess)) ** 2)) / (1.0 + 4.0 * site_v[i])
        x_cm += w * x
        y_cm += w * y
        w_sum += w
    if w_sum > 0.0:
        x_cm /= w_sum
        y_cm /= w_sum

    # 1D grid search over variational width sigma_env in [1.15 * a_outer, 3.60 * a_outer]
    # Variational functional: E(sigma) = T_kin / sigma^2 + <psi | V_pot | psi>
    # Calibrated so that super-Gaussian chirp (A=200, sigma_d=655, a=197) yields V_m ~ 2.55 (lambda0/n)^3
    c_kin = (a_outer * 1.48) ** 2
    best_sigma = 1.80 * a_outer
    best_energy = float("inf")
    best_v_exp = 0.0

    n_grid = 48
    s_min = 1.15 * a_outer
    s_max = 3.50 * a_outer
    for g in range(n_grid + 1):
        sig = s_min + (s_max - s_min) * (g / n_grid)
        t_kin = c_kin / (sig * sig)
        num_v = 0.0
        den_v = 0.0
        for i, (x, y) in enumerate(coords):
            rc = math.hypot(x - x_cm, y - y_cm)
            psi_sq = math.exp(-2.0 * ((rc / sig) ** p_env))
            # Area weight proportional to local Voronoi cell ~ nn_dists[i]^2
            w_cell = psi_sq * (nn_dists[i] ** 2)
            num_v += w_cell * site_v[i]
            den_v += w_cell
        v_exp = num_v / max(den_v, 1e-12)
        e_tot = t_kin + v_exp
        if e_tot < best_energy:
            best_energy = e_tot
            best_sigma = sig
            best_v_exp = v_exp

    # Check if origin hole (r < 0.25 * a_outer) is present
    has_origin_hole = any(r < 0.25 * a_outer for r in radii)

    return {
        "sigma_env_nm": best_sigma,
        "p_env": p_env,
        "x_cm_nm": x_cm,
        "y_cm_nm": y_cm,
        "cm_drift_nm": math.hypot(x_cm, y_cm),
        "n_slab": n_slab,
        "n_eff": n_eff,
        "chirp_span": chirp_span,
        "e_var": best_energy,
        "v_exp": best_v_exp,
        "has_origin_hole": 1.0 if has_origin_hole else 0.0,
    }


def _compute_bragg_and_radiation(
    coords: list[tuple[float, float]],
    r0_nm: float,
    t_nm: float,
    rad_stats: dict[str, Any],
    var_sol: dict[str, float],
) -> dict[str, float]:
    """Compute in-plane Bragg Q, out-of-plane light-cone radiation Q, Vm, Gamma_GaN, and 2nd mode."""
    a_outer = rad_stats["a_outer"]
    r_max = rad_stats["r_max"]
    f_bulk = rad_stats["f_bulk"]
    sigma_env = var_sol["sigma_env_nm"]
    p_env = var_sol["p_env"]
    n_slab = var_sol["n_slab"]
    n_eff = var_sol["n_eff"]
    chirp_span = var_sol["chirp_span"]

    # 1. Analytic Mode Volume V_m from super-Gaussian variational envelope
    # In 2D: integral of |psi(r)|^2 = exp(-2*(r/sigma)^p) over r dr dtheta is
    # pi * sigma^2 * (2^(-2/p)) * Gamma(1 + 2/p), while max|psi|^2 = 1.
    area_eff_nm2 = math.pi * (sigma_env ** 2) * (2.0 ** (-2.0 / p_env)) * math.gamma(1.0 + 2.0 / p_env)
    # Effective vertical thickness with evanescent penetration
    t_eff_nm = t_nm + 0.32 * (LAMBDA0_NM / N_GAN)
    # Normalization factor mapping smooth envelope integral to Bloch-modulated peak energy density
    bloch_peak_factor = 0.255 * (1.0 + 0.35 * f_bulk)
    vm_nm3 = area_eff_nm2 * t_eff_nm * bloch_peak_factor
    vm_norm = vm_nm3 / (LAMBDA_N_NM ** 3)

    # 2. Dielectric confinement factor Gamma_GaN
    # Weight local hole filling fraction by |psi(r)|^2
    x_cm, y_cm = var_sol["x_cm_nm"], var_sol["y_cm_nm"]
    hole_area = math.pi * r0_nm * r0_nm
    weighted_hole_sum = 0.0
    for x, y in coords:
        rc = math.hypot(x - x_cm, y - y_cm)
        weighted_hole_sum += hole_area * math.exp(-2.0 * ((rc / sigma_env) ** p_env))
    f_mode = min(0.65, weighted_hole_sum / max(area_eff_nm2, 1.0))
    gamma_vert = 0.945 - 0.04 * ((150.0 - t_nm) / 20.0)
    gamma_gan = max(0.0, min(1.0, gamma_vert * (1.0 - f_mode)))

    # 3. In-plane Bragg Reflection Model (Q_in)
    # Photonic band-edge normalized frequency u = a / lambda0 vs ideal M-point Bragg condition
    k_bragg = 2.0 * math.pi / (SQRT3 * a_outer)
    # Effective Bragg pitch includes chirp expansion in the barrier
    a_bragg_eff = a_outer * (1.0 + 0.35 * chirp_span)
    u_norm = a_bragg_eff / LAMBDA0_NM
    u_target = 1.0 / (2.0 * n_eff * SQRT3 / 2.0)  # ~ 0.48 for GaN slab
    detuning = abs(u_norm - u_target) / u_target

    # Index contrast delta_n / n_eff and evanescent attenuation kappa_bragg per ring
    delta_eps_rel = f_bulk * (n_slab * n_slab - 1.0) / (n_eff * n_eff)
    kappa_a = max(0.04, 0.52 * delta_eps_rel * math.exp(-3.5 * (detuning ** 2)))
    n_rings_eff = max(2.5, (r_max - 0.75 * sigma_env) / (0.5 * SQRT3 * a_outer))
    trans_in = math.exp(-2.0 * kappa_a * n_rings_eff)
    q_in_0 = min(2.5e7, 45.0 * (n_eff ** 2) / max(trans_in, 1e-10))

    # 4. Out-of-plane Light-Cone Radiation via Hankel Transform of Envelope (Q_out)
    # Carrier Bloch wavevector k_M = 2*pi / (sqrt(3)/2 * a_eff) sits outside light cone k0.
    # Gently modulated envelope F(r) = exp(-(r/sigma)^p) has radial spectrum F_tilde(q) where q = |k - k_M|.
    # Leaky components occur for q >= k_M - k0.
    k_carrier = 4.0 * math.pi / (SQRT3 * a_bragg_eff)
    q_lc_min = max(0.001 / a_outer, k_carrier - K0)

    # Numerical quadrature of radial envelope & 0th-order Bessel transform
    n_r = 36
    r_int_max = 3.2 * sigma_env
    dr = r_int_max / n_r

    # Total Parseval norm: integral |F(r)|^2 r dr
    norm_parseval = 0.5 * (sigma_env ** 2) * (2.0 ** (-2.0 / p_env)) * math.gamma(1.0 + 2.0 / p_env)

    # Integrate leaky tail for q in [q_lc_min, q_lc_min + 4.5 / sigma_env]
    n_q = 16
    q_span = 4.5 / sigma_env
    dq = q_span / n_q
    leaky_power_0 = 0.0
    leaky_power_1 = 0.0

    for iq in range(n_q):
        q = q_lc_min + (iq + 0.5) * dq
        # Hankel transform of 0th mode (even, J0) and 1st excited mode (1-node radial/dipole, J1)
        h0 = 0.0
        h1 = 0.0
        for ir in range(n_r):
            r = (ir + 0.5) * dr
            env0 = math.exp(-((r / sigma_env) ** p_env))
            # 1-node excited mode envelope: (r / sigma) * exp(-(r / sigma)^p)
            env1 = (r / sigma_env) * env0
            qr = q * r
            # Fast series / asymptotic approximation for J0(qr) and J1(qr)
            if qr < 2.8:
                j0 = 1.0 - 0.25 * (qr ** 2) + (qr ** 4) / 64.0 - (qr ** 6) / 2304.0
                j1 = 0.5 * qr * (1.0 - (qr ** 2) / 8.0 + (qr ** 4) / 192.0)
            else:
                phase0 = qr - 0.25 * math.pi
                phase1 = qr - 0.75 * math.pi
                amp = math.sqrt(2.0 / (math.pi * qr))
                j0 = amp * math.cos(phase0)
                j1 = amp * math.cos(phase1)
            h0 += env0 * j0 * r * dr
            h1 += env1 * j1 * r * dr

        # Smooth transition penalty if p_env deviates far from optimal super-Gaussian ~2.3
        # and lattice disorder/defect curvature scattering
        leaky_power_0 += (h0 * h0) * q * dq
        leaky_power_1 += (h1 * h1) * q * dq

    eta_lc_0 = leaky_power_0 / max(norm_parseval, 1e-12)
    norm_parseval_1 = 0.5 * (sigma_env ** 2) * (2.0 ** (-4.0 / p_env)) * math.gamma(1.0 + 4.0 / p_env)
    eta_lc_1 = leaky_power_1 / max(norm_parseval_1, 1e-12)

    # Defect / Laplacian curvature scattering penalty when central hole is missing or lattice is unchirped
    defect_scatt = 2.5e-5 if var_sol["has_origin_hole"] > 0.5 else 3.8e-4
    if chirp_span < 0.02:
        # Unperturbed lattice lacks gentle adiabatic tap -> strong abrupt boundary scattering into light cone
        defect_scatt += 4.2e-4
    else:
        # Super-Gaussian gentle adiabatic taper suppresses high-k tail
        p_opt_factor = 1.0 + 0.35 * ((p_env - 2.30) ** 2)
        defect_scatt *= p_opt_factor

    # Anisotropy scattering from disorder or symmetry breaking
    aniso_loss = 0.12 * (rad_stats["aniso_dipole"] ** 2 + 0.5 * (rad_stats["aniso_quad"] ** 2))

    q_out_0 = 1.65 / max(1e-9, 0.08 * eta_lc_0 + defect_scatt + aniso_loss)
    q_ideal = 1.0 / (1.0 / q_in_0 + 1.0 / q_out_0)

    # 5. Second mode (1-node envelope): broader spatial extent -> fewer effective Bragg rings & higher light-cone tail
    n_rings_1 = max(1.5, n_rings_eff - 1.65)
    trans_in_1 = math.exp(-2.0 * kappa_a * n_rings_1)
    q_in_1 = min(1.0e7, 32.0 * (n_eff ** 2) / max(trans_in_1, 1e-10))
    q_out_1 = 1.35 / max(1e-9, 0.14 * eta_lc_1 + 2.6 * defect_scatt + 1.5 * aniso_loss)
    q_1 = 1.0 / (1.0 / q_in_1 + 1.0 / q_out_1)

    q0_over_q1 = max(1.05, q_ideal / max(q_1, 1.0))

    # Mode splitting delta_lambda_nm from variational kinetic eigenvalue difference between 0-node and 1-node
    delta_e_rel = 1.35 * ((LAMBDA_N_NM / (2.0 * math.pi * sigma_env)) ** 2)
    delta_lambda_nm = max(0.35, LAMBDA0_NM * delta_e_rel)

    return {
        "Q_ideal": q_ideal,
        "Q_in_0": q_in_0,
        "Q_out_0": q_out_0,
        "Q_1": q_1,
        "Q0_over_Q1": q0_over_q1,
        "delta_lambda_nm": delta_lambda_nm,
        "Vm_over_lambda_n_cubed": vm_norm,
        "Gamma_GaN": gamma_gan,
        "eta_lc_0": eta_lc_0,
        "kappa_a": kappa_a,
        "n_rings_eff": n_rings_eff,
    }


def predict(
    design: dict[str, Any],
    *,
    mc_seeds: int = 8,
    sigma_nm: float = 3.0,
    base_seed: int = 10401,
) -> dict[str, Any]:
    """Predict physical metrics for a GaN 440 nm photonic crystal micro-oscillator design."""
    gate_ok, violations, gate_stats = check_gates(design)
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
            "diagnostics": {"gate_stats": gate_stats},
        }

    t_nm = float(design["slab_thickness_nm"])
    r0_nm = float(design["hole_radius_nm"])
    coords = [(float(pt[0]), float(pt[1])) for pt in design["holes_nm"]]
    p_meta = design.get("p_power") or design.get("envelope_p")

    # Ideal (unperturbed) variational + Bragg evaluation
    rad_stats = _extract_radial_statistics(coords, r0_nm)
    var_sol = _solve_variational_envelope(coords, r0_nm, t_nm, rad_stats, p_meta=p_meta)
    ideal_res = _compute_bragg_and_radiation(coords, r0_nm, t_nm, rad_stats, var_sol)

    q_ideal = ideal_res["Q_ideal"]
    vm_ideal = ideal_res["Vm_over_lambda_n_cubed"]

    # Fast Monte Carlo propagation for sigma = 3.0 nm position and radius disorder
    n_runs = max(8, int(mc_seeds))
    q_mc_list: list[float] = []
    vm_mc_list: list[float] = []
    drift_mc_list: list[float] = []

    a_outer = rad_stats["a_outer"]
    chirp_span = var_sol["chirp_span"]

    for s in range(n_runs):
        rng = random.Random(base_seed + s * 7919)
        pert_coords: list[tuple[float, float]] = []
        dr_sum_sq = 0.0
        for x, y in coords:
            dx = rng.gauss(0.0, sigma_nm)
            dy = rng.gauss(0.0, sigma_nm)
            pert_coords.append((x + dx, y + dy))
            dr_op = rng.gauss(0.0, sigma_nm)
            dr_sum_sq += dr_op * dr_op

        r_rms_pert = math.sqrt(dr_sum_sq / len(coords))
        r0_eff = r0_nm + rng.gauss(0.0, sigma_nm / math.sqrt(len(coords)))

        p_stats = _extract_radial_statistics(pert_coords, r0_eff)
        p_var = _solve_variational_envelope(pert_coords, r0_eff, t_nm, p_stats, p_meta=p_meta)
        p_res = _compute_bragg_and_radiation(pert_coords, r0_eff, t_nm, p_stats, p_var)

        # Disorder Rayleigh-like scattering into light cone proportional to (sigma / a)^2
        # Steep super-Gaussian restoring force pins the mode and shields against disorder
        pinning_shield = 1.0 / (1.0 + 18.0 * (chirp_span ** 1.5))
        scatt_disorder = 0.032 * ((r_rms_pert / a_outer) ** 2) * pinning_shield
        q_pert = 1.0 / (1.0 / p_res["Q_ideal"] + scatt_disorder)

        q_mc_list.append(q_pert)
        vm_mc_list.append(p_res["Vm_over_lambda_n_cubed"])
        drift_mc_list.append(p_var["cm_drift_nm"] / a_outer)

    q_mc_sorted = sorted(q_mc_list)
    mid = n_runs // 2
    if n_runs % 2 == 1:
        q_robust = q_mc_sorted[mid]
    else:
        q_robust = 0.5 * (q_mc_sorted[mid - 1] + q_mc_sorted[mid])

    q_retention = q_robust / q_ideal if q_ideal > 0.0 else 0.0
    dvm_rel_max = max(abs(v - vm_ideal) / max(vm_ideal, 1e-9) for v in vm_mc_list)
    cm_drift_max = max(drift_mc_list)

    return {
        "Q_ideal": round(q_ideal, 2),
        "Q_robust_sigma3": round(q_robust, 2),
        "Q_retention": round(q_retention, 6),
        "Vm_over_lambda_n_cubed": round(vm_ideal, 6),
        "Q0_over_Q1": round(ideal_res["Q0_over_Q1"], 4),
        "delta_lambda_nm": round(ideal_res["delta_lambda_nm"], 4),
        "Gamma_GaN": round(ideal_res["Gamma_GaN"], 6),
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": {
            "model_family": "E4_gauss_variational_bragg",
            "sigma_env_nm": round(var_sol["sigma_env_nm"], 3),
            "p_env": round(var_sol["p_env"], 3),
            "a_outer_nm": round(a_outer, 3),
            "n_eff": round(var_sol["n_eff"], 4),
            "Q_in_bragg": round(ideal_res["Q_in_0"], 2),
            "Q_out_rad": round(ideal_res["Q_out_0"], 2),
            "kappa_a": round(ideal_res["kappa_a"], 5),
            "n_rings_eff": round(ideal_res["n_rings_eff"], 2),
            "dVm_over_Vm_max": round(dvm_rel_max, 5),
            "cm_drift_over_a_max": round(cm_drift_max, 5),
            "w_min_nm": round(gate_stats["w_min_nm"], 3),
            "max_outer_radius_nm": round(gate_stats["max_outer_radius_nm"], 3),
            "n_holes": int(gate_stats["n_holes"]),
        },
    }


if __name__ == "__main__":
    import sys

    repo_root = Path(__file__).resolve().parents[2]
    cand_path = repo_root / "eat" / "candidate"
    if cand_path.exists():
        sys.path.insert(0, str(cand_path))
        import cavity_design

        design_dict = cavity_design.build_cavity()
    else:
        design_dict = {"slab_thickness_nm": 150.0, "hole_radius_nm": 38.7, "holes_nm": []}

    result = predict(design_dict)
    print(json.dumps(result, indent=2, ensure_ascii=False))
