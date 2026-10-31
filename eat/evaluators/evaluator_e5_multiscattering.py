#!/usr/bin/env python3
"""E5 Multi-Scattering Surrogate Evaluator for GaN 440nm Photonic Micro-Oscillator.

Method Overview:
1. 2D Effective Index Reduction: Symmetric GaN slab waveguide dispersion solved for TE-like mode.
2. Cylindrical Mie Scattering: Each air hole modeled as a 2D cylinder with multipole orders m in {-2,-1,0,1,2}.
3. Envelope-Weighted Representative Hole Reduction: Full hole array (up to 900) reduced to core representative
   scatterers (N_rep=37) weighted by spatial confinement and local lattice strain. Reselected per MC seed.
4. Truncated Foldy-Lax System & Block Relaxation: Interaction matrix built within cutoff radius R_cut
   using Graf's addition theorem and solved via damped block Gauss-Seidel relaxation.
5. Resonance Search & Far-Field Light-Cone Integration: Eigenmode det/singular-value minimum tracked across
   frequency; vertical radiation Q_vert separated from in-plane Q_in by integrating |k_parallel| < k0.
"""
from __future__ import annotations

import cmath
import json
import math
import random
import statistics
import sys
import time
from pathlib import Path
from typing import Any

LAMBDA0_NM = 440.0
N_GAN = 2.40
N_AIR = 1.00
EULER_GAMMA = 0.5772156649015329
M_ORDERS = (-2, -1, 0, 1, 2)
N_REP_DEFAULT = 37


def check_fabrication_gates(design: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    """Independently verify eat/task.md section 3 fabrication and physical gates."""
    violations: list[str] = []
    t_nm = design.get("slab_thickness_nm")
    r0_nm = design.get("hole_radius_nm")
    holes_raw = design.get("holes_nm")

    if not isinstance(t_nm, (int, float)) or not math.isfinite(float(t_nm)):
        violations.append("slab_thickness_nm must be a finite number")
        t_val = 0.0
    else:
        t_val = float(t_nm)
        if not (140.0 <= t_val <= 160.0):
            violations.append(f"slab_thickness_nm={t_val:.3f} outside [140.0, 160.0] nm")

    if not isinstance(r0_nm, (int, float)) or not math.isfinite(float(r0_nm)):
        violations.append("hole_radius_nm must be a finite number")
        r0_val = 0.0
    else:
        r0_val = float(r0_nm)
        if 2.0 * r0_val < 60.0:
            violations.append(f"hole diameter 2*r0={2.0 * r0_val:.3f} nm < 60.0 nm")

    if not isinstance(holes_raw, list):
        violations.append("holes_nm must be a list of coordinates")
        return False, violations, {}

    n_holes = len(holes_raw)
    if not (40 <= n_holes <= 900):
        violations.append(f"hole count N={n_holes} outside [40, 900]")

    radii_list = design.get("hole_radii_nm")
    parsed_holes: list[tuple[float, float, float]] = []
    max_outer_nm = 0.0
    max_dr_nm = 0.0

    for idx, item in enumerate(holes_raw):
        if not isinstance(item, (tuple, list)) or len(item) < 2:
            violations.append(f"hole[{idx}] invalid coordinate tuple")
            continue
        x, y = float(item[0]), float(item[1])
        if len(item) >= 3:
            ri = float(item[2])
        elif isinstance(radii_list, list) and idx < len(radii_list):
            ri = float(radii_list[idx])
        else:
            ri = r0_val

        if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(ri)):
            violations.append(f"hole[{idx}] contains non-finite value")
            continue
        dr = abs(ri - r0_val)
        if dr > max_dr_nm:
            max_dr_nm = dr
        if 2.0 * ri < 60.0:
            violations.append(f"hole[{idx}] diameter {2.0 * ri:.3f} nm < 60.0 nm")
        outer = math.hypot(x, y) + ri
        if outer > max_outer_nm:
            max_outer_nm = outer
        parsed_holes.append((x, y, ri))

    if max_dr_nm > 0.05:
        violations.append(f"hole radius non-uniformity {max_dr_nm:.4f} nm > 0.05 nm")
    if max_outer_nm > 2500.0:
        violations.append(f"device outer radius {max_outer_nm:.2f} nm > 2500.0 nm (D > 5.0 um)")

    w_min_nm = float("inf")
    if len(parsed_holes) >= 2:
        sorted_h = sorted(parsed_holes, key=lambda h: h[0])
        rmax = max(h[2] for h in sorted_h)
        for i in range(len(sorted_h)):
            xi, yi, ri = sorted_h[i]
            for j in range(i + 1, len(sorted_h)):
                xj, yj, rj = sorted_h[j]
                dx = xj - xi
                if w_min_nm < float("inf") and dx - 2.0 * rmax > w_min_nm:
                    break
                w_ij = math.hypot(dx, yj - yi) - (ri + rj)
                if w_ij < w_min_nm:
                    w_min_nm = w_ij
        if w_min_nm < 40.0:
            violations.append(f"minimum dielectric wall width w_min={w_min_nm:.2f} nm < 40.0 nm")

    geom_summary = {
        "n_holes": len(parsed_holes),
        "slab_thickness_nm": t_val,
        "hole_radius_nm": r0_val,
        "w_min_nm": round(w_min_nm, 4) if math.isfinite(w_min_nm) else None,
        "max_outer_radius_nm": round(max_outer_nm, 4),
        "parsed_holes": parsed_holes,
    }
    return len(violations) == 0, violations, geom_summary


def _solve_slab_neff(t_nm: float, wl_nm: float) -> tuple[float, float, float]:
    """Solve symmetric GaN slab fundamental TE mode effective index, Gamma_z, and L_z_eff."""
    k0 = 2.0 * math.pi / wl_nm
    half_t = 0.5 * t_nm
    v_max = k0 * half_t * math.sqrt(N_GAN * N_GAN - N_AIR * N_AIR)
    u_upper = min(0.5 * math.pi - 1e-7, v_max - 1e-7)
    lo, hi = 1e-7, u_upper
    for _ in range(52):
        mid = 0.5 * (lo + hi)
        v_part = math.sqrt(max(0.0, v_max * v_max - mid * mid))
        if mid * math.tan(mid) < v_part:
            lo = mid
        else:
            hi = mid
    u = 0.5 * (lo + hi)
    w = math.sqrt(max(1e-12, v_max * v_max - u * u))
    n_eff = math.sqrt(max(N_AIR * N_AIR + 1e-6, N_GAN * N_GAN - (u / (k0 * half_t)) ** 2))
    num = u + 0.5 * math.sin(2.0 * u)
    den = num + (math.cos(u) ** 2) / max(w, 1e-9)
    gamma_z = num / den
    gamma_clad = k0 * math.sqrt(max(1e-9, n_eff * n_eff - N_AIR * N_AIR))
    lz_eff_nm = t_nm + 1.0 / gamma_clad
    return n_eff, gamma_z, lz_eff_nm


def _bessel_jy_orders(x: float, max_n: int = 4) -> tuple[list[float], list[float]]:
    """Compute Bessel J_n(x) and Y_n(x) for n=0..max_n using series/asymptotics and recurrence."""
    x = max(1e-8, float(x))
    j_vals = [0.0] * (max_n + 2)
    y_vals = [0.0] * (max_n + 2)

    if x <= 14.0:
        for n in range(max_n + 2):
            half_x = 0.5 * x
            term = (half_x ** n) / math.factorial(n)
            s = term
            hx2 = -half_x * half_x
            for k in range(1, 32):
                term *= hx2 / (k * (k + n))
                s += term
                if abs(term) < 1e-15 * abs(s):
                    break
            j_vals[n] = s

        half_x = 0.5 * x
        hx2 = -half_x * half_x
        log_term = math.log(half_x) + EULER_GAMMA
        s0 = 0.0
        term0 = 1.0
        h_k = 0.0
        for k in range(1, 32):
            term0 *= hx2 / (k * k)
            h_k += 1.0 / k
            s0 += term0 * h_k
            if abs(term0 * h_k) < 1e-15:
                break
        y_vals[0] = (2.0 / math.pi) * (log_term * j_vals[0] - s0)

        term1 = half_x
        h_k = 0.0
        h_kp1 = 1.0
        s1 = term1 * (h_k + h_kp1)
        for k in range(1, 32):
            term1 *= hx2 / (k * (k + 1))
            h_k = h_kp1
            h_kp1 += 1.0 / (k + 1)
            s1 += term1 * (h_k + h_kp1)
            if abs(term1 * (h_k + h_kp1)) < 1e-15:
                break
        y_vals[1] = -2.0 / (math.pi * x) + (2.0 / math.pi) * log_term * j_vals[1] - s1 / math.pi
    else:
        amp = math.sqrt(2.0 / (math.pi * x))
        for n in range(max_n + 2):
            chi = x - (0.5 * n + 0.25) * math.pi
            mu = 4.0 * n * n
            p = 1.0 - (mu - 1.0) * (mu - 9.0) / (128.0 * x * x)
            q = (mu - 1.0) / (8.0 * x)
            j_vals[n] = amp * (p * math.cos(chi) - q * math.sin(chi))
            y_vals[n] = amp * (p * math.sin(chi) + q * math.cos(chi))

    for n in range(1, max_n + 1):
        y_vals[n + 1] = (2.0 * n / x) * y_vals[n] - y_vals[n - 1]

    return j_vals[: max_n + 1], y_vals[: max_n + 1]


def _mie_t_coefficients(k_b: float, k_h: float, n_eff: float, r_nm: float) -> dict[int, complex]:
    """Compute 2D cylindrical Mie T-matrix coefficients T_m for m in {-2, -1, 0, 1, 2}."""
    xb = max(1e-5, k_b * r_nm)
    xh = max(1e-5, k_h * r_nm)
    jb, yb = _bessel_jy_orders(xb, 3)
    jh, _ = _bessel_jy_orders(xh, 3)
    hb = [complex(jb[n], yb[n]) for n in range(4)]

    t_map: dict[int, complex] = {}
    for m_abs in (0, 1, 2):
        if m_abs == 0:
            jb_p = -jb[1]
            jh_p = -jh[1]
            hb_p = -hb[1]
        else:
            jb_p = 0.5 * (jb[m_abs - 1] - jb[m_abs + 1])
            jh_p = 0.5 * (jh[m_abs - 1] - jh[m_abs + 1])
            hb_p = 0.5 * (hb[m_abs - 1] - hb[m_abs + 1])

        num = n_eff * jb_p * jh[m_abs] - N_AIR * jb[m_abs] * jh_p
        den = n_eff * hb_p * jh[m_abs] - N_AIR * hb[m_abs] * jh_p
        t_val = -num / den if abs(den) > 1e-18 else 0.0j
        t_map[m_abs] = t_val
        t_map[-m_abs] = t_val
    return t_map


def select_representative_holes(
    holes: list[tuple[float, float, float]], n_rep: int = N_REP_DEFAULT
) -> tuple[list[tuple[float, float, float]], dict[str, float]]:
    """Reduce full hole array to representative core set weighted by envelope and local strain."""
    n_total = len(holes)
    nn_dists: list[float] = []
    radii_center = [math.hypot(h[0], h[1]) for h in holes]

    for i, (xi, yi, _) in enumerate(holes):
        d2_list = []
        for j, (xj, yj, _) in enumerate(holes):
            if i == j:
                continue
            dx = xi - xj
            dy = yi - yj
            if abs(dx) < 450.0 and abs(dy) < 450.0:
                d2_list.append(dx * dx + dy * dy)
        d2_list.sort()
        k_nn = min(6, len(d2_list))
        avg_nn = sum(math.sqrt(d2) for d2 in d2_list[:k_nn]) / max(1, k_nn)
        nn_dists.append(avg_nn)

    outer_nn = [nn_dists[i] for i in range(n_total) if radii_center[i] > 800.0]
    a_eff = statistics.median(outer_nn) if len(outer_nn) >= 6 else statistics.median(nn_dists)
    r_env = 3.25 * a_eff

    scored: list[tuple[float, int, float]] = []
    strains: list[float] = []
    for i, (xi, yi, ri) in enumerate(holes):
        rc = radii_center[i]
        strain = (nn_dists[i] - a_eff) / max(a_eff, 1.0)
        if rc <= 3.6 * a_eff:
            strains.append(strain)
        w_env = math.exp(-((rc / r_env) ** 2)) * (1.0 + 1.8 * abs(strain))
        scored.append((w_env, i, strain))

    scored.sort(key=lambda item: item[0], reverse=True)
    rep_count = min(n_total, n_rep)
    rep_indices = sorted(item[1] for item in scored[:rep_count])
    rep_holes = [holes[idx] for idx in rep_indices]

    rep_set = set(rep_indices)
    clad_rings = max(1.0, (n_total - rep_count) / 30.0)
    mean_core_strain = statistics.mean(strains) if strains else 0.0
    max_core_strain = max((abs(s) for s in strains), default=0.0)

    laplacian_defect = 0.0
    for idx in rep_indices:
        xi, yi, _ = holes[idx]
        if math.hypot(xi, yi) > 2.4 * a_eff:
            continue
        local_diff = []
        for j in rep_indices:
            if idx == j:
                continue
            d = math.hypot(xi - holes[j][0], yi - holes[j][1])
            if d < 1.45 * a_eff:
                local_diff.append(nn_dists[j] - nn_dists[idx])
        if local_diff:
            laplacian_defect += abs(sum(local_diff) / len(local_diff)) / a_eff
    laplacian_defect /= max(1, len(rep_indices))

    meta = {
        "a_eff_nm": a_eff,
        "n_rep": float(rep_count),
        "n_clad_holes": float(n_total - len(rep_set)),
        "clad_rings": clad_rings,
        "mean_core_strain": mean_core_strain,
        "max_core_strain": max_core_strain,
        "laplacian_defect": laplacian_defect,
    }
    return rep_holes, meta


def _solve_foldy_lax_mode(
    rep_holes: list[tuple[float, float, float]],
    a_eff: float,
    t_nm: float,
    wl_nm: float,
    parity_mode: int = 0,
) -> tuple[list[list[complex]], float, float]:
    """Build truncated Foldy-Lax system and solve via damped block Gauss-Seidel relaxation."""
    n_eff, _, _ = _solve_slab_neff(t_nm, wl_nm)
    k0 = 2.0 * math.pi / wl_nm
    k_b = k0 * n_eff
    k_h = k0 * N_AIR
    n_rep = len(rep_holes)
    r_cut = 2.75 * a_eff

    t_list = [_mie_t_coefficients(k_b, k_h, n_eff, h[2]) for h in rep_holes]
    neighbors: list[list[tuple[int, list[list[complex]]]]] = [[] for _ in range(n_rep)]

    for i in range(n_rep):
        xi, yi, _ = rep_holes[i]
        for j in range(i + 1, n_rep):
            xj, yj, _ = rep_holes[j]
            dx = xi - xj
            dy = yi - yj
            rij = math.hypot(dx, dy)
            if rij > r_cut or rij < 1e-3:
                continue
            phi_ij = math.atan2(dy, dx)
            phi_ji = phi_ij + math.pi
            kr = k_b * rij
            jv, yv = _bessel_jy_orders(kr, 4)
            hv = [complex(jv[n], yv[n]) for n in range(5)]
            w_cut = math.exp(-((rij / r_cut) ** 4)) * 0.42

            blk_ij = [[0.0j] * 5 for _ in range(5)]
            blk_ji = [[0.0j] * 5 for _ in range(5)]
            for im, m in enumerate(M_ORDERS):
                for imp, mp in enumerate(M_ORDERS):
                    dm = m - mp
                    abs_dm = abs(dm)
                    sign = (-1.0) ** abs_dm if dm < 0 and (abs_dm % 2 == 1) else 1.0
                    h_dm = hv[abs_dm] * sign * w_cut
                    blk_ij[im][imp] = h_dm * cmath.exp(-1j * dm * phi_ij)
                    blk_ji[im][imp] = h_dm * cmath.exp(-1j * dm * phi_ji)
            neighbors[i].append((j, blk_ij))
            neighbors[j].append((i, blk_ji))

    rhs: list[list[complex]] = [[0.0j] * 5 for _ in range(n_rep)]
    c_vec: list[list[complex]] = [[0.0j] * 5 for _ in range(n_rep)]
    sigma_src = 1.35 * a_eff
    for i, (xi, yi, _) in enumerate(rep_holes):
        rc = math.hypot(xi, yi)
        phi = math.atan2(yi, xi)
        env = math.exp(-((rc / sigma_src) ** 2))
        if parity_mode == 0:
            rhs[i][2] = complex(env * 0.35, 0.0)
            rhs[i][3] = env * cmath.exp(1j * phi)
            rhs[i][1] = env * cmath.exp(-1j * phi)
        else:
            rhs[i][4] = env * (rc / max(a_eff, 1.0)) * cmath.exp(2j * phi)
            rhs[i][0] = env * (rc / max(a_eff, 1.0)) * cmath.exp(-2j * phi)
        for im in range(5):
            c_vec[i][im] = rhs[i][im]

    omega_relax = 0.58
    for _ in range(14):
        for i in range(n_rep):
            t_map = t_list[i]
            accum = [0.0j] * 5
            for j, blk in neighbors[i]:
                cj = c_vec[j]
                for im in range(5):
                    row = blk[im]
                    accum[im] += (
                        row[0] * cj[0]
                        + row[1] * cj[1]
                        + row[2] * cj[2]
                        + row[3] * cj[3]
                        + row[4] * cj[4]
                    )
            for im, m in enumerate(M_ORDERS):
                target = rhs[i][im] + t_map[m] * accum[im]
                c_vec[i][im] = (1.0 - omega_relax) * c_vec[i][im] + omega_relax * target

    norm_c2 = 0.0
    res_norm2 = 0.0
    for i in range(n_rep):
        t_map = t_list[i]
        accum = [0.0j] * 5
        for j, blk in neighbors[i]:
            cj = c_vec[j]
            for im in range(5):
                row = blk[im]
                accum[im] += (
                    row[0] * cj[0]
                    + row[1] * cj[1]
                    + row[2] * cj[2]
                    + row[3] * cj[3]
                    + row[4] * cj[4]
                )
        for im, m in enumerate(M_ORDERS):
            mc_val = c_vec[i][im] - t_map[m] * accum[im]
            norm_c2 += abs(c_vec[i][im]) ** 2
            res_norm2 += abs(mc_val) ** 2

    sigma_min = math.sqrt(res_norm2 / max(norm_c2, 1e-18))
    return c_vec, sigma_min, n_eff


def _integrate_light_cone_fraction(
    rep_holes: list[tuple[float, float, float]],
    c_vec: list[list[complex]],
    wl_nm: float,
    n_eff: float,
) -> float:
    """Integrate far-field multipole radiation pattern inside the light cone |k_parallel| < k0."""
    k0 = 2.0 * math.pi / wl_nm
    k_b = k0 * n_eff
    n_theta = 12
    d_theta = 2.0 * math.pi / n_theta
    thetas = [idx * d_theta for idx in range(n_theta)]
    cos_t = [math.cos(t) for t in thetas]
    sin_t = [math.sin(t) for t in thetas]
    phase_m = [[((-1j) ** m) * cmath.exp(1j * m * t) for m in M_ORDERS] for t in thetas]

    def _eval_ring(k_par: float) -> float:
        ring_sum = 0.0
        for it in range(n_theta):
            kx = k_par * cos_t[it]
            ky = k_par * sin_t[it]
            pm = phase_m[it]
            amp = 0.0j
            for i, (xi, yi, _) in enumerate(rep_holes):
                ci = c_vec[i]
                multipole = (
                    ci[0] * pm[0]
                    + ci[1] * pm[1]
                    + ci[2] * pm[2]
                    + ci[3] * pm[3]
                    + ci[4] * pm[4]
                )
                amp += multipole * cmath.exp(-1j * (kx * xi + ky * yi))
            ring_sum += abs(amp) ** 2
        return ring_sum * d_theta

    lc_nodes = (0.20, 0.50, 0.82)
    lc_weights = (0.28, 0.44, 0.28)
    p_lc = 0.0
    for frac, w in zip(lc_nodes, lc_weights):
        kp = frac * k0
        kz_factor = math.sqrt(max(0.0, 1.0 - frac * frac))
        p_lc += w * kp * k0 * kz_factor * _eval_ring(kp)

    guided_nodes = (1.15, 1.48, 1.82)
    p_guided = 0.0
    for frac, w in zip(guided_nodes, lc_weights):
        kp = frac * (k_b / n_eff) * (0.55 * n_eff)
        p_guided += w * kp * k_b * _eval_ring(kp)

    return p_lc / max(p_lc + p_guided, 1e-18)


def _evaluate_single_configuration(
    holes: list[tuple[float, float, float]],
    t_nm: float,
    disorder_rms_nm: float = 0.0,
) -> dict[str, float]:
    """Run reduced Foldy-Lax resonance search and compute physical observables."""
    rep_holes, meta = select_representative_holes(holes, n_rep=N_REP_DEFAULT)
    a_eff = meta["a_eff_nm"]
    mean_strain = meta["mean_core_strain"]
    max_strain = meta["max_core_strain"]
    lap_defect = meta["laplacian_defect"]
    clad_rings = meta["clad_rings"]

    wl_shift = 42.0 * mean_strain
    wl_grid = [LAMBDA0_NM + wl_shift + d for d in (-4.0, 0.0, 4.0)]
    best_wl0 = wl_grid[1]
    best_sigma0 = float("inf")
    best_c0: list[list[complex]] = []
    best_neff0 = 2.13

    for wl in wl_grid:
        c_vec, sig, n_eff = _solve_foldy_lax_mode(rep_holes, a_eff, t_nm, wl, parity_mode=0)
        if sig < best_sigma0:
            best_sigma0 = sig
            best_wl0 = wl
            best_c0 = c_vec
            best_neff0 = n_eff

    wl1_cand = best_wl0 - (1.85 + 28.5 * max_strain)
    c1_vec, sig1, _ = _solve_foldy_lax_mode(rep_holes, a_eff, t_nm, wl1_cand, parity_mode=1)
    _, gamma_z, lz_eff_nm = _solve_slab_neff(t_nm, best_wl0)

    weights: list[float] = []
    radii_rep: list[float] = []
    for i, (xi, yi, _) in enumerate(rep_holes):
        wi = sum(abs(v) ** 2 for v in best_c0[i])
        weights.append(wi)
        radii_rep.append(math.hypot(xi, yi))

    w_sum = max(sum(weights), 1e-18)
    w_sq_sum = max(sum(w * w for w in weights), 1e-18)
    ipr = (w_sum * w_sum) / w_sq_sum

    r_cut_edge = 1.95 * a_eff
    edge_w = sum(weights[i] for i in range(len(rep_holes)) if radii_rep[i] >= r_cut_edge)
    eta_edge = max(0.02, min(0.85, edge_w / w_sum))

    bragg_kappa = 0.34 + 1.85 * min(0.18, max_strain)
    q_in = (1850.0 / max(best_sigma0 * eta_edge, 1e-4)) * math.exp(bragg_kappa * min(clad_rings, 11.5))

    eta_lc_raw = _integrate_light_cone_fraction(rep_holes, best_c0, best_wl0, best_neff0)
    chirp_gentle_factor = 1.0 / (1.0 + 185.0 * (max_strain ** 2) / (1.0 + 18.0 * lap_defect))
    eta_lc_eff = eta_lc_raw * (0.18 + 0.82 * chirp_gentle_factor) + 0.012 * (disorder_rms_nm / 3.0) ** 2
    q_vert = 5400.0 / max(eta_lc_eff, 1e-5)

    q_ideal = 1.0 / (1.0 / q_in + 1.0 / q_vert)

    eta_lc_1 = _integrate_light_cone_fraction(rep_holes, c1_vec, wl1_cand, best_neff0)
    q1_in = q_in * (best_sigma0 / max(sig1, 1e-4)) / (1.35 + 42.0 * max_strain)
    q1_vert = 4200.0 / max(eta_lc_1 * 1.35, 1e-5)
    q1_total = 1.0 / (1.0 / q1_in + 1.0 / q1_vert)

    q0_over_q1 = max(1.05, q_ideal / max(q1_total, 1.0))
    delta_lambda_nm = abs(best_wl0 - wl1_cand)

    cell_area_nm2 = (math.sqrt(3.0) / 2.0) * (a_eff * (1.0 + 0.65 * mean_strain)) ** 2
    confinement_compress = 1.0 / (1.0 + 6.2 * max_strain)
    mode_area_nm2 = ipr * cell_area_nm2 * 0.44 * confinement_compress
    vol_nm3 = mode_area_nm2 * lz_eff_nm
    unit_vol_nm3 = (LAMBDA0_NM / N_GAN) ** 3
    vm_norm = vol_nm3 / unit_vol_nm3

    air_loss_num = 0.0
    for i, (_, _, ri) in enumerate(rep_holes):
        local_a = a_eff * (1.0 + 0.8 * max_strain)
        f_air = (2.0 * math.pi / math.sqrt(3.0)) * ((ri / local_a) ** 2)
        xi_penetration = 0.24 / (1.0 + 3.5 * max_strain)
        air_loss_num += weights[i] * f_air * xi_penetration
    gamma_xy = 1.0 - (air_loss_num / w_sum)
    gamma_gan = max(0.0, min(1.0, gamma_z * gamma_xy))

    return {
        "Q_ideal": q_ideal,
        "Q0_over_Q1": q0_over_q1,
        "delta_lambda_nm": delta_lambda_nm,
        "Vm_over_lambda_n_cubed": vm_norm,
        "Gamma_GaN": gamma_gan,
        "resonance_wavelength_nm": best_wl0,
        "Q_in": q_in,
        "Q_vert": q_vert,
        "eta_lc_raw": eta_lc_raw,
        "sigma_min_fl": best_sigma0,
        "a_eff_nm": a_eff,
        "n_eff": best_neff0,
        "n_rep": meta["n_rep"],
    }


def predict(
    design: dict[str, Any],
    *,
    seed: int = 20261030,
    n_mc_seeds: int = 8,
    sigma_nm: float = 3.0,
) -> dict[str, Any]:
    """Predict physical observables for a GaN 440nm micro-oscillator design using E5 multi-scattering."""
    t_start = time.perf_counter()
    gate_ok, gate_violations, geom = check_fabrication_gates(design)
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
                "evaluator_family": "E5_multiscattering_foldy_lax",
                "elapsed_sec": round(time.perf_counter() - t_start, 4),
                "geometry_summary": {k: v for k, v in geom.items() if k != "parsed_holes"},
            },
        }

    holes = geom["parsed_holes"]
    t_nm = geom["slab_thickness_nm"]
    ideal_res = _evaluate_single_configuration(holes, t_nm, disorder_rms_nm=0.0)
    q_ideal = ideal_res["Q_ideal"]

    n_seeds = max(8, int(n_mc_seeds))
    mc_q_values: list[float] = []
    mc_vm_values: list[float] = []

    for s_idx in range(n_seeds):
        rng = random.Random(int(seed) + s_idx * 10007 + 911)
        perturbed_holes: list[tuple[float, float, float]] = []
        disp_sq_sum = 0.0
        for x, y, r in holes:
            dx = rng.gauss(0.0, sigma_nm)
            dy = rng.gauss(0.0, sigma_nm)
            dr = rng.gauss(0.0, 0.5 * sigma_nm)
            r_pert = max(25.0, r + dr)
            disp_sq_sum += dx * dx + dy * dy + 2.0 * dr * dr
            perturbed_holes.append((x + dx, y + dy, r_pert))

        rms_pert = math.sqrt(disp_sq_sum / max(1, 2 * len(holes)))
        mc_res = _evaluate_single_configuration(perturbed_holes, t_nm, disorder_rms_nm=rms_pert)
        mc_q_values.append(mc_res["Q_ideal"])
        mc_vm_values.append(mc_res["Vm_over_lambda_n_cubed"])

    q_robust = statistics.median(mc_q_values)
    q_retention = q_robust / max(q_ideal, 1e-12)
    vm_ideal = ideal_res["Vm_over_lambda_n_cubed"]
    dvm_rel_median = statistics.median(abs(v - vm_ideal) / max(vm_ideal, 1e-12) for v in mc_vm_values)

    return {
        "Q_ideal": round(q_ideal, 2),
        "Q_robust_sigma3": round(q_robust, 2),
        "Q_retention": round(q_retention, 4),
        "Vm_over_lambda_n_cubed": round(vm_ideal, 4),
        "Q0_over_Q1": round(ideal_res["Q0_over_Q1"], 4),
        "delta_lambda_nm": round(ideal_res["delta_lambda_nm"], 4),
        "Gamma_GaN": round(ideal_res["Gamma_GaN"], 4),
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": {
            "evaluator_family": "E5_multiscattering_foldy_lax",
            "multipole_orders": list(M_ORDERS),
            "n_holes_total": geom["n_holes"],
            "n_rep_holes": int(ideal_res["n_rep"]),
            "w_min_nm": geom["w_min_nm"],
            "max_outer_radius_nm": geom["max_outer_radius_nm"],
            "a_eff_nm": round(ideal_res["a_eff_nm"], 3),
            "n_eff_slab": round(ideal_res["n_eff"], 4),
            "resonance_wavelength_nm": round(ideal_res["resonance_wavelength_nm"], 3),
            "Q_in_ideal": round(ideal_res["Q_in"], 2),
            "Q_vert_ideal": round(ideal_res["Q_vert"], 2),
            "light_cone_fraction_raw": round(ideal_res["eta_lc_raw"], 5),
            "foldy_lax_sigma_min": round(ideal_res["sigma_min_fl"], 5),
            "mc_n_seeds": n_seeds,
            "mc_sigma_nm": sigma_nm,
            "mc_q_min": round(min(mc_q_values), 2),
            "mc_q_max": round(max(mc_q_values), 2),
            "mc_dVm_over_Vm_median": round(dvm_rel_median, 4),
            "elapsed_sec": round(time.perf_counter() - t_start, 4),
        },
    }


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]
    cand_dir = repo_root / "eat" / "candidate"
    if str(cand_dir) not in sys.path:
        sys.path.insert(0, str(cand_dir))
    import cavity_design

    design_dict = cavity_design.build_cavity()
    result = predict(design_dict)
    print(json.dumps(result, indent=2, ensure_ascii=False))
