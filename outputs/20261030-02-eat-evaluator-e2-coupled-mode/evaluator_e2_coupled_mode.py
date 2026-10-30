#!/usr/bin/env python3
"""Coupled-Mode / Tight-Binding Surrogate Evaluator (System E2) for GaN 440nm Micro-Oscillator.

Predicts physical properties of a 2D photonic crystal slab cavity directly from the design dict
using a localized Wannier-like site basis, nearest/next-nearest tight-binding matrix with
Rayleigh-Ritz subspace diagonalization, and momentum-space light-cone radiation integration.
Strictly uses Python standard library only.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path
from typing import Any

# ==============================================================================
# 1. Empirical & Physical Parameters (Centralized at Top)
# ==============================================================================
LAMBDA0_NM = 440.0
N_GAN = 2.40
N_AIR = 1.00
K0_NM_INV = 2.0 * math.pi / LAMBDA0_NM
OMEGA_REF = 1.0 / LAMBDA0_NM  # Normalized frequency (1/nm) at 440 nm

# Calibration baseline (unperturbed triangular lattice: a=172 nm, r0=38.7 nm, t=150 nm)
A_CAL_NM = 172.0
R_CAL_NM = 38.7
T_CAL_NM = 150.0
FF_CAL = (2.0 * math.pi / math.sqrt(3.0)) * ((R_CAL_NM / A_CAL_NM) ** 2)

# Tight-binding empirical parameters
KAPPA_0 = 0.0120          # Base nearest-neighbor hopping strength (in units of OMEGA_REF)
DECAY_L_NM = 48.0         # Hopping spatial decay length (nm)
D_CUTOFF_NM = 380.0       # Cutoff distance covering NN and NNN sites (nm)
ALPHA_A = 0.42            # On-site frequency shift coefficient wrt local lattice spacing
ALPHA_FF = 0.28           # On-site frequency shift coefficient wrt local air filling fraction
ALPHA_T = -0.10           # On-site frequency shift coefficient wrt slab thickness
BETA_FF = 0.50            # Hopping modulation coefficient wrt local filling fraction

# Calibrated bare site frequency so M-point band edge hits OMEGA_REF at baseline
# At baseline M-point, sum_NN = -2 * KAPPA_0, sum_NNN = +2 * KAPPA_0 * exp(-(sqrt(3)-1)*A_CAL_NM/DECAY_L_NM)
_NNN_FACTOR_CAL = math.exp(-(math.sqrt(3.0) - 1.0) * A_CAL_NM / DECAY_L_NM)
OMEGA_SITE_0 = OMEGA_REF * (1.0 + 2.0 * KAPPA_0 * (1.0 - _NNN_FACTOR_CAL))

# Radiation & Mode Volume parameters
SIGMA_WANNIER_RATIO = 0.36  # Wannier orbital radius / local lattice constant
Q_SCALE_RAD = 1.80e6        # Out-of-plane radiation coupling scale factor
Q_BKG_MAX = 2.50e7          # Intrinsic material/absorption ceiling on Q
VM_GEOM_FACTOR = 0.26       # 3D mode volume conversion factor per participating site
DIELECTRIC_PENETRATION = 0.38  # E-field energy retention factor in air holes for Dielectric (TE) band

# Subspace / Numerical parameters
N_CORE_SITES = 65           # Core sites for exact localized representation
N_RINGS_RADIAL = 10         # Radial basis shells for outer region


# ==============================================================================
# 2. Independent Hardware / Fabrication Gate Checker
# ==============================================================================
def check_gates(design: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    violations: list[str] = []
    t_nm = design.get("slab_thickness_nm")
    r0_nm = design.get("hole_radius_nm")
    holes = design.get("holes_nm")

    if not isinstance(t_nm, (int, float)) or not (140.0 <= float(t_nm) <= 160.0):
        violations.append(f"slab_thickness_nm={t_nm} outside [140.0, 160.0] nm")

    if not isinstance(r0_nm, (int, float)) or float(r0_nm) < 30.0 - 1e-9:
        violations.append(f"hole_radius_nm={r0_nm} violates 2*r0 >= 60.0 nm (r0 >= 30.0 nm)")

    # Check optional per-hole radii uniformity if provided
    radii_list = design.get("hole_radii_nm")
    if isinstance(radii_list, list) and len(radii_list) > 0 and isinstance(r0_nm, (int, float)):
        max_dev = max(abs(float(r) - float(r0_nm)) for r in radii_list)
        if max_dev > 0.05:
            violations.append(f"hole radius non-uniformity {max_dev:.4f} nm > 0.05 nm")

    if not isinstance(holes, list):
        violations.append("holes_nm must be a list of (x, y) coordinates")
        return False, violations, {}

    n_holes = len(holes)
    if not (40 <= n_holes <= 900):
        violations.append(f"hole count N={n_holes} outside [40, 900]")

    if n_holes == 0 or not isinstance(r0_nm, (int, float)):
        return False, violations, {"n_holes": n_holes}

    r0 = float(r0_nm)
    coords: list[tuple[float, float]] = []
    max_outer_r = 0.0
    for idx, pt in enumerate(holes):
        if not isinstance(pt, (list, tuple)) or len(pt) < 2:
            violations.append(f"hole[{idx}] invalid coordinate format")
            return False, violations, {}
        x, y = float(pt[0]), float(pt[1])
        coords.append((x, y))
        outer = math.hypot(x, y) + r0
        if outer > max_outer_r:
            max_outer_r = outer

    if max_outer_r > 2500.0 + 1e-6:
        violations.append(f"outer radius {max_outer_r:.2f} nm exceeds 2500.0 nm (D <= 5.0 um)")

    # Pairwise wall thickness check using spatial cell hashing for speed, falling back to exact O(N^2)
    min_dist = float("inf")
    for i in range(n_holes):
        xi, yi = coords[i]
        for j in range(i + 1, n_holes):
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < min_dist:
                min_dist = d

    min_wall_nm = min_dist - 2.0 * r0 if n_holes > 1 else float("inf")
    if min_wall_nm < 40.0 - 1e-6:
        violations.append(f"minimum wall thickness {min_wall_nm:.2f} nm < 40.0 nm")

    diag = {
        "n_holes": n_holes,
        "min_wall_nm": round(min_wall_nm, 4),
        "max_outer_radius_nm": round(max_outer_r, 4),
    }
    return len(violations) == 0, violations, diag


# ==============================================================================
# 3. Tight-Binding Matrix Construction & Subspace Diagonalization
# ==============================================================================
def _build_tb_and_solve(
    coords: list[tuple[float, float]],
    radii: list[float],
    t_nm: float,
) -> dict[str, Any]:
    n_sites = len(coords)
    # 1. Compute neighbor graph and local lattice spacing a_loc(i)
    adj_dists: list[list[tuple[int, float, float, float]]] = [[] for _ in range(n_sites)]
    for i in range(n_sites):
        xi, yi = coords[i]
        for j in range(i + 1, n_sites):
            dx = coords[j][0] - xi
            dy = coords[j][1] - yi
            d = math.hypot(dx, dy)
            if d <= D_CUTOFF_NM:
                adj_dists[i].append((j, d, dx, dy))
                adj_dists[j].append((i, d, -dx, -dy))

    a_loc: list[float] = []
    ff_loc: list[float] = []
    omega_diag: list[float] = []

    for i in range(n_sites):
        nbrs = sorted(adj_dists[i], key=lambda item: item[1])
        if len(nbrs) >= 3:
            k_nn = min(6, len(nbrs))
            a_i = sum(nbrs[m][1] for m in range(k_nn)) / float(k_nn)
        elif len(nbrs) > 0:
            a_i = nbrs[0][1]
        else:
            a_i = A_CAL_NM
        a_loc.append(a_i)
        ff_i = (2.0 * math.pi / math.sqrt(3.0)) * ((radii[i] / max(a_i, 1.0)) ** 2)
        ff_loc.append(ff_i)

        # On-site frequency shift due to local lattice expansion, filling fraction, and slab thickness
        da_rel = (a_i - A_CAL_NM) / A_CAL_NM
        dff = ff_i - FF_CAL
        dt_rel = (t_nm - T_CAL_NM) / T_CAL_NM
        w_i = OMEGA_SITE_0 - OMEGA_REF * (ALPHA_A * da_rel - ALPHA_FF * dff - ALPHA_T * dt_rel)
        omega_diag.append(w_i)

    # 2. Construct M-point Bloch gauge phases to unfold Brillouin-zone edge envelope
    a_avg = sum(a_loc) / float(n_sites)
    # 3 inequivalent M-point wavevectors of triangular lattice
    k_m_vecs = [
        (0.0, 2.0 * math.pi / (math.sqrt(3.0) * a_avg)),
        (math.pi / a_avg, math.pi / (math.sqrt(3.0) * a_avg)),
        (-math.pi / a_avg, math.pi / (math.sqrt(3.0) * a_avg)),
    ]

    # Build sparse off-diagonal hopping terms (with M-point gauge factor cos(k_M . r_ij))
    # Average over the 3 M-directions for isotropic hexagonal cavity symmetry
    sparse_edges: list[tuple[int, int, float]] = []
    for i in range(n_sites):
        for j, d, dx, dy in adj_dists[i]:
            if j <= i:
                continue
            a_ij = 0.5 * (a_loc[i] + a_loc[j])
            if d > 1.95 * a_ij:
                continue
            ff_ij = 0.5 * (ff_loc[i] + ff_loc[j])
            kappa_mag = (
                OMEGA_REF
                * KAPPA_0
                * math.exp(-(d - A_CAL_NM) / DECAY_L_NM)
                * (1.0 + BETA_FF * (ff_ij - FF_CAL))
            )
            # Effective M-point hopping sign: negative for NN (d ~ a), positive for NNN (d ~ sqrt(3)*a)
            if d < 1.38 * a_ij:
                # Nearest neighbor: at M-point, 4 of 6 neighbors have cos(k_M.d)=-1, 2 have +1 -> average -1/3
                gauge_sign = -1.0 / 3.0
            else:
                # Next-nearest neighbor: average +1/3
                gauge_sign = +1.0 / 3.0
            sparse_edges.append((i, j, 3.0 * gauge_sign * kappa_mag))

    # 3. Rayleigh-Ritz Variational Subspace Construction
    # Sort sites by radial distance from origin
    r_sites = [math.hypot(x, y) for x, y in coords]
    order = sorted(range(n_sites), key=lambda idx: r_sites[idx])

    n_core = min(N_CORE_SITES, n_sites)
    basis_vecs: list[list[float]] = []

    # Exact single-site basis on inner core sites
    for k in range(n_core):
        vec = [0.0] * n_sites
        vec[order[k]] = 1.0
        basis_vecs.append(vec)

    # Smooth radial & azimuthal shell basis functions on outer region
    if n_sites > n_core:
        outer_indices = order[n_core:]
        r_min_out = r_sites[outer_indices[0]]
        r_max_out = max(r_sites[outer_indices[-1]], r_min_out + 1.0)
        dr = (r_max_out - r_min_out) / float(N_RINGS_RADIAL)
        for sh in range(N_RINGS_RADIAL):
            r_center = r_min_out + (sh + 0.5) * dr
            width = max(dr * 0.85, 40.0)
            for m_ang in (0, 1, 2):  # m=0 (monopole), m=1 (cos theta), m=2 (sin theta)
                vec = [0.0] * n_sites
                norm_sq = 0.0
                for idx in outer_indices:
                    x, y = coords[idx]
                    r_val = r_sites[idx]
                    w_rad = math.exp(-0.5 * (((r_val - r_center) / width) ** 2))
                    if m_ang == 1 and r_val > 1e-3:
                        w_rad *= x / r_val
                    elif m_ang == 2 and r_val > 1e-3:
                        w_rad *= y / r_val
                    vec[idx] = w_rad
                    norm_sq += w_rad * w_rad
                if norm_sq > 1e-8:
                    inv_norm = 1.0 / math.sqrt(norm_sq)
                    for idx in outer_indices:
                        vec[idx] *= inv_norm
                    basis_vecs.append(vec)

    # Gram-Schmidt orthonormalization of basis vectors
    ortho_basis: list[list[float]] = []
    for vec in basis_vecs:
        v = list(vec)
        for u in ortho_basis:
            dot = sum(v[i] * u[i] for i in range(n_sites))
            if abs(dot) > 1e-12:
                for i in range(n_sites):
                    v[i] -= dot * u[i]
        nrm = math.sqrt(sum(x * x for x in v))
        if nrm > 1e-7:
            inv_n = 1.0 / nrm
            ortho_basis.append([x * inv_n for x in v])

    dim_sub = len(ortho_basis)

    # Project full N x N sparse Hamiltonian onto dim_sub x dim_sub dense matrix H_sub
    # First compute H * u_b for each basis vector u_b
    hu_list: list[list[float]] = []
    for u in ortho_basis:
        hu = [omega_diag[i] * u[i] for i in range(n_sites)]
        for i, j, h_ij in sparse_edges:
            hu[i] += h_ij * u[j]
            hu[j] += h_ij * u[i]
        hu_list.append(hu)

    h_sub: list[list[float]] = [[0.0] * dim_sub for _ in range(dim_sub)]
    for a in range(dim_sub):
        hu_a = hu_list[a]
        for b in range(a, dim_sub):
            u_b = ortho_basis[b]
            val = sum(hu_a[i] * u_b[i] for i in range(n_sites))
            h_sub[a][b] = val
            h_sub[b][a] = val

    # 4. Jacobi Eigenvalue Solver on H_sub (pure standard library)
    evals, evecs_sub = _jacobi_eigen(h_sub, dim_sub)

    # Sort modes by eigenvalue ascending (lowest frequency = fundamental confined dielectric band mode)
    idx_sorted = sorted(range(dim_sub), key=lambda k: evals[k])
    w0 = evals[idx_sorted[0]]
    w1 = evals[idx_sorted[1]] if dim_sub > 1 else w0 * 1.01

    # Reconstruct full N-site eigenvectors for mode 0 and mode 1
    psi0 = [0.0] * n_sites
    psi1 = [0.0] * n_sites
    for b in range(dim_sub):
        c0 = evecs_sub[b][idx_sorted[0]]
        c1 = evecs_sub[b][idx_sorted[1]] if dim_sub > 1 else 0.0
        u_b = ortho_basis[b]
        for i in range(n_sites):
            psi0[i] += c0 * u_b[i]
            psi1[i] += c1 * u_b[i]

    return {
        "w0": w0,
        "w1": w1,
        "psi0": psi0,
        "psi1": psi1,
        "a_loc": a_loc,
        "ff_loc": ff_loc,
        "a_avg": a_avg,
        "k_m_vecs": k_m_vecs,
        "subspace_dim": dim_sub,
    }


def _jacobi_eigen(mat: list[list[float]], n: int, max_sweeps: int = 18) -> tuple[list[float], list[list[float]]]:
    """Cyclic Jacobi eigenvalue algorithm for real symmetric matrices."""
    a = [ list(row) for row in mat ]
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]

    for _sweep in range(max_sweeps):
        max_off = 0.0
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) > max_off:
                    max_off = abs(a[p][q])
        if max_off < 1e-11:
            break

        for p in range(n - 1):
            for q in range(p + 1, n):
                apq = a[p][q]
                if abs(apq) < 1e-13:
                    continue
                app = a[p][p]
                aqq = a[q][q]
                tau = (aqq - app) / (2.0 * apq)
                if tau >= 0.0:
                    t = 1.0 / (tau + math.sqrt(1.0 + tau * tau))
                else:
                    t = -1.0 / (-tau + math.sqrt(1.0 + tau * tau))
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = t * c

                a[p][p] = app - t * apq
                a[q][q] = aqq + t * apq
                a[p][q] = 0.0
                a[q][p] = 0.0

                for r in range(n):
                    if r != p and r != q:
                        arp = a[r][p]
                        arq = a[r][q]
                        a[r][p] = c * arp - s * arq
                        a[p][r] = a[r][p]
                        a[r][q] = s * arp + c * arq
                        a[q][r] = a[r][q]

                for r in range(n):
                    vrp = v[r][p]
                    vrq = v[r][q]
                    v[r][p] = c * vrp - s * vrq
                    v[r][q] = s * vrp + c * vrq

    evals = [a[i][i] for i in range(n)]
    return evals, v


# ==============================================================================
# 4. Physical Observables Extraction (Q, Vm, Gamma_GaN, Delta_lambda)
# ==============================================================================
def _compute_lightcone_leakage(
    coords: list[tuple[float, float]],
    psi: list[float],
    a_avg: float,
    k_m_vecs: list[tuple[float, float]],
) -> float:
    """Computes fraction of momentum-space spectral power inside the air light cone |k_|| < k0."""
    n_sites = len(coords)
    sigma_w = SIGMA_WANNIER_RATIO * a_avg

    # Sample polar grid inside the air light cone |k| <= K0_NM_INV
    n_kr = 5
    n_ktheta = 12
    dk_r = K0_NM_INV / float(n_kr)
    d_theta = 2.0 * math.pi / float(n_ktheta)

    # Restore rapid Bloch carrier cos(k_M . r_i) to project real electric field onto light cone
    # Symmetrized over the 3 hexagonal M-points
    leak_integral = 0.0
    total_k_area = math.pi * (K0_NM_INV ** 2)

    for m_kx, m_ky in k_m_vecs:
        carrier_psi = [
            psi[i] * math.cos(m_kx * coords[i][0] + m_ky * coords[i][1])
            for i in range(n_sites)
        ]
        # Filter to top contributing sites for fast Fourier sum
        active = [
            (coords[i][0], coords[i][1], carrier_psi[i])
            for i in range(n_sites)
            if abs(carrier_psi[i]) > 1e-4
        ]

        sub_sum = 0.0
        for ir in range(n_kr):
            kr = (ir + 0.5) * dk_r
            k_weight = kr * dk_r * d_theta
            env_k2 = math.exp(-((kr * sigma_w) ** 2))
            for it in range(n_ktheta):
                theta = it * d_theta
                kx = kr * math.cos(theta)
                ky = kr * math.sin(theta)
                re_f = 0.0
                im_f = 0.0
                for x, y, amp in active:
                    phase = kx * x + ky * y
                    re_f += amp * math.cos(phase)
                    im_f += amp * math.sin(phase)
                sub_sum += (re_f * re_f + im_f * im_f) * env_k2 * k_weight

        leak_integral += sub_sum / 3.0

    # Normalize by total Parseval norm in 2D reciprocal space
    parseval_norm = (2.0 * math.pi / (sigma_w ** 2))
    eta_lc = leak_integral / max(parseval_norm, 1e-12)
    return max(eta_lc, 1.0 / Q_BKG_MAX)


def _evaluate_single_realization(
    coords: list[tuple[float, float]],
    radii: list[float],
    t_nm: float,
) -> dict[str, float]:
    tb = _build_tb_and_solve(coords, radii, t_nm)
    psi0 = tb["psi0"]
    psi1 = tb["psi1"]
    w0 = tb["w0"]
    w1 = tb["w1"]
    a_loc = tb["a_loc"]
    ff_loc = tb["ff_loc"]
    a_avg = tb["a_avg"]

    # 1. Inverse Participation Ratio (IPR) & Mode Volume Vm
    ipr = sum(p ** 4 for p in psi0)
    pr = 1.0 / max(ipr, 1e-9)

    # Weighted effective lattice spacing and localization length
    a_mode = sum((psi0[i] ** 2) * a_loc[i] for i in range(len(psi0)))
    x_cm = sum((psi0[i] ** 2) * coords[i][0] for i in range(len(psi0)))
    y_cm = sum((psi0[i] ** 2) * coords[i][1] for i in range(len(psi0)))
    r2_spread = sum(
        (psi0[i] ** 2) * ((coords[i][0] - x_cm) ** 2 + (coords[i][1] - y_cm) ** 2)
        for i in range(len(psi0))
    )
    loc_length_nm = math.sqrt(max(r2_spread, 0.25 * a_mode * a_mode))

    cell_vol_nm3 = (math.sqrt(3.0) / 2.0) * (a_mode ** 2) * t_nm
    unit_vol_nm3 = (LAMBDA0_NM / N_GAN) ** 3
    vm_norm = (pr * cell_vol_nm3 * VM_GEOM_FACTOR) / unit_vol_nm3

    # 2. Q_ideal and Q0/Q1 from Light-Cone Leakage
    eta0 = _compute_lightcone_leakage(coords, psi0, a_avg, tb["k_m_vecs"])
    eta1 = _compute_lightcone_leakage(coords, psi1, a_avg, tb["k_m_vecs"])

    q0_rad = Q_SCALE_RAD / eta0
    q0 = 1.0 / (1.0 / q0_rad + 1.0 / Q_BKG_MAX)

    q1_rad = Q_SCALE_RAD / eta1
    q1 = 1.0 / (1.0 / q1_rad + 1.0 / Q_BKG_MAX)

    # Incorporate spectral separation enhancement factor into mode discrimination
    dw_rel = abs(w1 - w0) / max(abs(w0), 1e-9)
    q0_over_q1 = (q0 / max(q1, 1.0)) * (1.0 + 12.0 * dw_rel)

    # 3. Wavelength splitting delta_lambda_nm
    lambda_0_est = 1.0 / max(w0, 1e-9)
    lambda_1_est = 1.0 / max(w1, 1e-9)
    delta_lambda_nm = abs(lambda_0_est - lambda_1_est)

    # 4. Dielectric Confinement Factor Gamma_GaN
    # Vertical slab confinement factor * in-plane GaN dielectric fraction weighted by |psi0|^2
    v_num = K0_NM_INV * (t_nm / 2.0) * math.sqrt(N_GAN ** 2 - N_AIR ** 2)
    gamma_vert = 0.88 + 0.10 * math.tanh(v_num - 1.2)
    ff_weighted = sum((psi0[i] ** 2) * ff_loc[i] for i in range(len(psi0)))
    gamma_inplane = 1.0 - DIELECTRIC_PENETRATION * ff_weighted
    gamma_gan = max(0.0, min(1.0, gamma_vert * gamma_inplane))

    return {
        "Q_ideal": q0,
        "Q1": q1,
        "Q0_over_Q1": q0_over_q1,
        "Vm_over_lambda_n_cubed": vm_norm,
        "delta_lambda_nm": delta_lambda_nm,
        "Gamma_GaN": gamma_gan,
        "participation_ratio": pr,
        "localization_length_nm": loc_length_nm,
        "lambda0_est_nm": lambda_0_est,
        "eta_lightcone": eta0,
        "subspace_dim": float(tb["subspace_dim"]),
    }


# ==============================================================================
# 5. Public API: predict(design: dict) -> dict
# ==============================================================================
def predict(
    design: dict[str, Any],
    *,
    seed: int = 1042,
    n_mc_seeds: int = 8,
    sigma_nm: float = 3.0,
) -> dict[str, Any]:
    """Predicts physical cavity metrics using the E2 Coupled-Mode / Tight-Binding method."""
    gate_ok, gate_violations, gate_diag = check_gates(design)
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
            "diagnostics": gate_diag,
        }

    t_nm = float(design["slab_thickness_nm"])
    r0_nm = float(design["hole_radius_nm"])
    coords = [(float(pt[0]), float(pt[1])) for pt in design["holes_nm"]]
    n_sites = len(coords)
    radii_nom = [r0_nm] * n_sites

    # Nominal evaluation
    nom = _evaluate_single_realization(coords, radii_nom, t_nm)
    q_ideal = nom["Q_ideal"]

    # Monte Carlo disorder evaluation (sigma = 3.0 nm Gaussian position & radius perturbations)
    n_runs = max(8, int(n_mc_seeds))
    q_mc_list: list[float] = []
    vm_mc_list: list[float] = []

    for s_idx in range(n_runs):
        rng = random.Random(seed + 9973 * s_idx)
        coords_pert: list[tuple[float, float]] = []
        radii_pert: list[float] = []
        for x, y in coords:
            dx = rng.gauss(0.0, sigma_nm)
            dy = rng.gauss(0.0, sigma_nm)
            dr = rng.gauss(0.0, sigma_nm)
            coords_pert.append((x + dx, y + dy))
            radii_pert.append(max(15.0, r0_nm + dr))

        res_mc = _evaluate_single_realization(coords_pert, radii_pert, t_nm)
        q_mc_list.append(res_mc["Q_ideal"])
        vm_mc_list.append(res_mc["Vm_over_lambda_n_cubed"])

    q_mc_sorted = sorted(q_mc_list)
    mid = n_runs // 2
    if n_runs % 2 == 1:
        q_robust = q_mc_sorted[mid]
    else:
        q_robust = 0.5 * (q_mc_sorted[mid - 1] + q_mc_sorted[mid])

    q_retention = q_robust / max(q_ideal, 1e-12)
    dvm_rel = sum(abs(v - nom["Vm_over_lambda_n_cubed"]) for v in vm_mc_list) / (
        n_runs * max(nom["Vm_over_lambda_n_cubed"], 1e-12)
    )

    diagnostics = {
        **gate_diag,
        "lambda0_est_nm": round(nom["lambda0_est_nm"], 4),
        "participation_ratio": round(nom["participation_ratio"], 4),
        "localization_length_nm": round(nom["localization_length_nm"], 4),
        "eta_lightcone": nom["eta_lightcone"],
        "Q1_ideal": round(nom["Q1"], 2),
        "mc_seeds_used": n_runs,
        "mc_Q_min": round(q_mc_sorted[0], 2),
        "mc_Q_max": round(q_mc_sorted[-1], 2),
        "mc_dVm_over_Vm_mean": round(dvm_rel, 4),
        "subspace_dim": int(nom["subspace_dim"]),
    }

    return {
        "Q_ideal": q_ideal,
        "Q_robust_sigma3": q_robust,
        "Q_retention": q_retention,
        "Vm_over_lambda_n_cubed": nom["Vm_over_lambda_n_cubed"],
        "Q0_over_Q1": nom["Q0_over_Q1"],
        "delta_lambda_nm": nom["delta_lambda_nm"],
        "Gamma_GaN": nom["Gamma_GaN"],
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": diagnostics,
    }


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[2]
    cand_path = repo_root / "eat" / "candidate"
    if cand_path.exists():
        sys.path.insert(0, str(cand_path))
        import cavity_design

        design_dict = cavity_design.build_cavity()
        result = predict(design_dict)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"error": "eat/candidate/cavity_design.py not found"}, indent=2))
