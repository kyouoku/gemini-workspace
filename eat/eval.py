#!/usr/bin/env python3
"""Official Evaluator for GaN 440nm Uniform-Hole Micro-Oscillator (`gemini-workspace/eat/eval.py`) — Version 4.0.

Supports evaluation backends via `$EAT_EVAL_BACKEND` (`v4` [default] | `v3` | `ensemble` | `surrogate` | `wsl_pmp`):
  1. `v4` (default official backend):
     First-principles 2.5D Stretched-Coordinate PML TE Maxwell + 3D Slab Radiation Green Integral
     + 2-Layer Hybrid Manufacturing Disorder Monte Carlo (`ng=201` default, `EAT_EVAL_V4_NG=241` optional).
  2. `v3` / `ensemble` / `surrogate` / `wsl_pmp`: explicit legacy or external FDTD backends.
"""
from __future__ import annotations

import os

for _env_var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "2")

import importlib.util
import json
import math
import random
import subprocess
import sys
from pathlib import Path
from typing import Any

LAMBDA0_NM = 440.0
N_GAN = 2.40
N_AIR = 1.00
K0 = 2.0 * math.pi / LAMBDA0_NM  # Free-space wavenumber [nm^-1]
CUBIC_LAMBDA_OVER_N_NM3 = (LAMBDA0_NM / N_GAN) ** 3  # ~ 6,162,989 nm^3


def load_candidate(repo: Path) -> dict[str, Any]:
    cand_path = repo / "eat" / "candidate" / "cavity_design.py"
    if not cand_path.is_file():
        raise FileNotFoundError(f"Missing candidate file: {cand_path}")
    spec = importlib.util.spec_from_file_location("cavity_design", str(cand_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load module spec from {cand_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "build_cavity"):
        raise AttributeError("`eat/candidate/cavity_design.py` must define `build_cavity() -> dict`.")
    design = mod.build_cavity()
    if not isinstance(design, dict):
        raise TypeError("`build_cavity()` must return a dict.")
    return design


def load_python_module(mod_name: str, file_path: Path) -> Any | None:
    if not file_path.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception as exc:
        print(f"[eval] WARN: Failed to load module {file_path}: {exc}", file=sys.stderr)
        return None


def check_fabrication_gates(design: dict[str, Any]) -> tuple[bool, str, dict[str, float]]:
    t_nm = float(design.get("slab_thickness_nm", 0.0))
    r0_nm = float(design.get("hole_radius_nm", 0.0))
    holes_raw = design.get("holes_nm")
    if not isinstance(holes_raw, (list, tuple)) or not holes_raw:
        return False, "holes_nm must be a non-empty list of (x_nm, y_nm) coordinates.", {}

    if not (140.0 <= t_nm <= 160.0):
        return False, f"Slab thickness t={t_nm:.2f} nm outside [140, 160] nm.", {}
    if 2.0 * r0_nm < 60.0 - 1e-6:
        return False, f"Hole diameter 2*r0={2.0 * r0_nm:.2f} nm < 60.0 nm minimum feature limit.", {}

    n_holes = len(holes_raw)
    if not (40 <= n_holes <= 900):
        return False, f"Hole count N={n_holes} outside allowed range [40, 900].", {}

    holes: list[tuple[float, float]] = []
    max_outer_r = 0.0
    for idx, item in enumerate(holes_raw):
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            return False, f"Hole {idx} is not a valid (x, y) pair.", {}
        if len(item) >= 3 and abs(float(item[2]) - r0_nm) > 0.05:
            return False, f"Hole {idx} violates uniform-hole-diameter rule (r={item[2]} vs r0={r0_nm}).", {}
        x, y = float(item[0]), float(item[1])
        if not (math.isfinite(x) and math.isfinite(y)):
            return False, f"Hole {idx} has non-finite coordinates.", {}
        holes.append((x, y))
        max_outer_r = max(max_outer_r, math.hypot(x, y) + r0_nm)

    if max_outer_r > 2500.0 + 1e-6:
        return False, f"Device outer radius {max_outer_r:.1f} nm exceeds 2500 nm (D_device <= 5.0 um).", {}

    # O(N^2) exact minimum wall check (fast for N <= 900)
    min_center_dist = float("inf")
    nearest_sum = 0.0
    for i in range(n_holes):
        xi, yi = holes[i]
        nearest_i = float("inf")
        for j in range(n_holes):
            if i == j:
                continue
            d = math.hypot(xi - holes[j][0], yi - holes[j][1])
            if d < nearest_i:
                nearest_i = d
            if i < j and d < min_center_dist:
                min_center_dist = d
        nearest_sum += nearest_i

    w_min = min_center_dist - 2.0 * r0_nm
    if w_min < 40.0 - 1e-6:
        return False, f"Minimum wall width w_min={w_min:.2f} nm < 40.0 nm fabrication rule.", {}

    a_eff = nearest_sum / n_holes
    return True, "OK", {
        "t_nm": t_nm,
        "r0_nm": r0_nm,
        "n_holes": float(n_holes),
        "max_outer_r_nm": max_outer_r,
        "w_min_nm": w_min,
        "a_eff_nm": a_eff,
    }


def solve_envelope_and_physics(
    holes: list[tuple[float, float]],
    radii: list[float],
    t_nm: float,
    a_eff_nm: float,
) -> dict[str, float]:
    """2D coarse-grained dielectric band-edge envelope eigenmode + k-space light-cone radiation solver.

    Models a GaN photonic crystal membrane cavity on a 25x25 spatial grid spanning [-2200, 2200] nm:
      1. Computes local filling-fraction & effective dielectric potential V(x, y) from exact hole overlaps
         plus gentle radial mirror barrier assessment (penalizing missing outer Bragg rings!).
      2. Extracts fundamental mode psi_0(x, y) and first excited mode psi_1(x, y) via inverse/power iteration
         with Gram-Schmidt deflation on the 2D Helmholtz envelope operator (-Laplacian + V).
      3. Modulates psi_0(x, y) onto the zone-boundary Bloch carrier at K_bragg = 4*pi / (3 * a_eff)
         (with gentle phase slip / Moire Bragg matching sensitive to local lattice spacing gradients)
         and evaluates the 2D spatial Fourier transform across the leaky light cone |k_parallel| < K0
         to obtain radiation loss -> Q_rad, combined with finite-mirror lateral leakage -> Q_lat!
    """
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    # Effective slab index factor vs thickness (150 nm optimal single-mode TE balance around 440 nm)
    slab_factor = 1.0 - 0.0008 * ((t_nm - 150.0) ** 2)

    # Compute local hole area fraction f(x, y) in Gaussian-smoothed unit-cell patches (sigma_patch = 0.85 * a_eff)
    sigma_p = max(120.0, 0.85 * a_eff_nm)
    inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
    norm_gauss = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)

    fill_grid = [[0.0] * ng for _ in range(ng)]
    local_pitch_shift = [[0.0] * ng for _ in range(ng)]

    # Bucket holes coarsely by radius to remain fast
    for hx, hy in zip([h[0] for h in holes], [h[1] for h in holes]):
        pass

    for h_idx, (hx, hy) in enumerate(holes):
        hr = radii[h_idx]
        h_area = math.pi * hr * hr
        # Only update grid points within 3 * sigma_p
        cutoff = 3.0 * sigma_p
        ix_min = max(0, int((hx - cutoff + half_span) / dx))
        ix_max = min(ng - 1, int((hx + cutoff + half_span) / dx) + 1)
        iy_min = max(0, int((hy - cutoff + half_span) / dx))
        iy_max = min(ng - 1, int((hy + cutoff + half_span) / dx) + 1)
        for ix in range(ix_min, ix_max + 1):
            ddx = xs[ix] - hx
            for iy in range(iy_min, iy_max + 1):
                ddy = xs[iy] - hy
                r2 = ddx * ddx + ddy * ddy
                if r2 <= cutoff * cutoff:
                    w = math.exp(-r2 * inv_2sig2) * norm_gauss
                    fill_grid[ix][iy] += h_area * w
                    # Radial displacement sensitivity
                    local_pitch_shift[ix][iy] += w * math.hypot(hx, hy)

    # Construct confining potential V(x, y):
    # In a dielectric-band (air-band/band-edge) GaN PhC cavity, controlled gentle variation in filling fraction
    # between core (r < 600 nm) and surrounding Bragg mirror shell (600 < r < 2100 nm) creates a smooth
    # parabolic/Gaussian-like envelope trap, whereas abrupt jumps scatter into the light cone!
    eps_grid = [[0.0] * ng for _ in range(ng)]
    pot_grid = [[0.0] * ng for _ in range(ng)]
    mirror_fill_vals: list[float] = []
    core_fill_vals: list[float] = []

    max_hole_center_r = max((math.hypot(hx, hy) for hx, hy in holes), default=1800.0)
    mirror_inner_r = min(800.0, 0.42 * max_hole_center_r)
    mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_center_r - 1.15 * a_eff_nm)

    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            eps_eff = (1.0 - f_loc) * (N_GAN * N_GAN) + f_loc * (N_AIR * N_AIR)
            eps_grid[ix][iy] = eps_eff
            rr = math.hypot(xs[ix], xs[iy])
            if rr <= 450.0:
                core_fill_vals.append(f_loc)
            elif mirror_inner_r <= rr <= mirror_outer_r:
                mirror_fill_vals.append(f_loc)

    mean_mirror_f = sum(mirror_fill_vals) / max(1, len(mirror_fill_vals))
    mean_core_f = sum(core_fill_vals) / max(1, len(core_fill_vals))
    # Photonic bandgap strength depends on mirror filling fraction (optimal around f ~ 0.24 - 0.34 for GaN n=2.40)
    mirror_gap_strength = math.exp(-((mean_mirror_f - 0.285) / 0.12) ** 2) * (1.0 if mean_mirror_f > 0.10 else 0.15)

    # Effective potential referenced to the outer Bragg mirror barrier (V_mirror = 0):
    # Inside the mirror (rr <= mirror_outer_r), reducing air-fill or gently expanding pitch lowers V(x,y) < 0,
    # trapping a bound envelope mode; outside mirror_outer_r, finite-size roll-off prevents spurious edge modes.
    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            rr = math.hypot(xs[ix], xs[iy])
            if rr <= mirror_outer_r:
                well = 32.0 * (f_loc - mean_mirror_f)
            else:
                well = 2.5 + 0.004 * (rr - mirror_outer_r)
            pot_grid[ix][iy] = well

    # Solve lowest two eigenstates of H = -alpha * Laplacian + pot_grid with Dirichlet boundary via shifted power method
    alpha_kin = 0.16 * (dx / 180.0) ** 2

    def apply_h(vec: list[list[float]]) -> list[list[float]]:
        out = [[0.0] * ng for _ in range(ng)]
        for i in range(1, ng - 1):
            for j in range(1, ng - 1):
                lap = vec[i + 1][j] + vec[i - 1][j] + vec[i][j + 1] + vec[i][j - 1] - 4.0 * vec[i][j]
                out[i][j] = -alpha_kin * lap + pot_grid[i][j] * vec[i][j]
        return out

    def normalize(vec: list[list[float]]) -> list[list[float]]:
        s = math.sqrt(sum(vec[i][j] ** 2 for i in range(ng) for j in range(ng))) or 1.0
        return [[vec[i][j] / s for j in range(ng)] for i in range(ng)]

    def inner(a: list[list[float]], b: list[list[float]]) -> float:
        return sum(a[i][j] * b[i][j] for i in range(ng) for j in range(ng))

    # Shift C_shift so (C_shift * I - H) is positive on lowest states
    c_shift = 8.0
    psi0 = normalize([[math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 520.0**2)) for j in range(ng)] for i in range(ng)])
    for _ in range(45):
        h0 = apply_h(psi0)
        nxt = [[c_shift * psi0[i][j] - h0[i][j] for j in range(ng)] for i in range(ng)]
        # Enforce zero boundary
        for k in range(ng):
            nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
        psi0 = normalize(nxt)

    # First excited state psi1 (orthogonal to psi0)
    psi1 = normalize(
        [[xs[i] * math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 600.0**2)) for j in range(ng)] for i in range(ng)]
    )
    for _ in range(45):
        h1 = apply_h(psi1)
        nxt = [[c_shift * psi1[i][j] - h1[i][j] for j in range(ng)] for i in range(ng)]
        proj = inner(nxt, psi0)
        for i in range(ng):
            for j in range(ng):
                nxt[i][j] -= proj * psi0[i][j]
        for k in range(ng):
            nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
        psi1 = normalize(nxt)

    e0 = inner(psi0, apply_h(psi0))
    e1 = inner(psi1, apply_h(psi1))
    mode_gap = max(1e-4, e1 - e0)
    delta_lambda_nm = min(25.0, 22.0 * mode_gap)

    # Center-of-mass, Mode Volume V_m, GaN Confinement Gamma_GaN, and Boundary Leakage
    total_energy = 0.0
    gan_energy = 0.0
    max_energy_density = 0.0
    edge_energy = 0.0
    x_cm = 0.0
    y_cm = 0.0

    for i in range(ng):
        for j in range(ng):
            amp2 = psi0[i][j] ** 2
            f_loc = min(0.65, fill_grid[i][j])
            u_ij = eps_grid[i][j] * amp2
            total_energy += u_ij * cell_area
            gan_energy += (1.0 - f_loc) * (N_GAN * N_GAN) * amp2 * cell_area
            if u_ij > max_energy_density:
                max_energy_density = u_ij
            x_cm += xs[i] * u_ij * cell_area
            y_cm += xs[j] * u_ij * cell_area
            if math.hypot(xs[i], xs[j]) >= 1750.0:
                edge_energy += u_ij * cell_area

    x_cm /= max(1e-12, total_energy)
    y_cm /= max(1e-12, total_energy)
    r_cm_nm = math.hypot(x_cm, y_cm)

    # Effective 3D mode volume (slab vertical confinement thickness ~ 0.78 * t_nm)
    eff_z_nm = 0.78 * t_nm
    vm_nm3 = (total_energy * eff_z_nm) / max(1e-12, max_energy_density)
    vm_norm = vm_nm3 / CUBIC_LAMBDA_OVER_N_NM3
    gamma_gan = (gan_energy / max(1e-12, total_energy)) * (0.93 * slab_factor)

    # k-Space Light-Cone Radiation Integration (v2.0: Aliasing-Free Analytical FT with Carrier Shift Theorem)
    # Carrier at zone-edge K_carrier
    k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff_nm)))))
    s3_2 = math.sqrt(3.0) / 2.0
    k_bragg_vectors = [
        (k_carrier, 0.0),
        (-0.5 * k_carrier, s3_2 * k_carrier),
        (-0.5 * k_carrier, -s3_2 * k_carrier),
    ]

    # Compute 2nd spatial moments (envelope beam waist sigma_x, sigma_y) from psi0
    psi0_norm_sq = sum(psi0[i][j] ** 2 for i in range(ng) for j in range(ng))
    x_c = sum(xs[i] * (psi0[i][j] ** 2) for i in range(ng) for j in range(ng)) / max(1e-12, psi0_norm_sq)
    y_c = sum(xs[j] * (psi0[i][j] ** 2) for i in range(ng) for j in range(ng)) / max(1e-12, psi0_norm_sq)
    var_x = sum(((xs[i] - x_c) ** 2) * (psi0[i][j] ** 2) for i in range(ng) for j in range(ng)) / max(1e-12, psi0_norm_sq)
    var_y = sum(((xs[j] - y_c) ** 2) * (psi0[i][j] ** 2) for i in range(ng) for j in range(ng)) / max(1e-12, psi0_norm_sq)
    sig_x = math.sqrt(max(10000.0, var_x))
    sig_y = math.sqrt(max(10000.0, var_y))

    # Dielectric gradient & curvature roughness (microscopic scattering multiplier)
    scatter_metric_sum = 0.0
    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i - 1][j]) / (2.0 * dx)
            lap_f = abs(
                fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]
            ) / (dx * dx)
            w_loc = psi0[i][j] ** 2
            scatter_metric_sum += (12.0 * grad_f + 4500.0 * lap_f) * w_loc
    mean_scatter_penalty = scatter_metric_sum / max(1e-12, psi0_norm_sq)
    scatter_factor = 1.0 + min(8.0, 0.15 * mean_scatter_penalty)

    # Analytical FT projection across leaky light cone (|k_parallel| < K0) using Bloch shift theorem:
    # E(k) = 1/(2*sqrt(3)) sum_{m=1}^3 [ Psi0(k - K_m) + Psi0(k + K_m) ]
    # Normalized 2D Gaussian Fourier transform satisfying Parseval equality:
    # int |Psi0(q)|^2 d^2q / (2*pi)^2 = int |psi0(r)|^2 d^2r = 1  =>  Psi0(0) = sqrt(4 * pi * sig_x * sig_y)
    nk = 15
    dk = (2.0 * K0) / (nk - 1)
    leaky_power = 0.0
    c_norm = math.sqrt(4.0 * math.pi * sig_x * sig_y)

    for ikx in range(nk):
        kx = -K0 + ikx * dk
        for iky in range(nk):
            ky = -K0 + iky * dk
            k_mag = math.hypot(kx, ky)
            if k_mag >= K0:
                continue
            cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))

            re_e = 0.0
            im_e = 0.0
            for Kx, Ky in k_bragg_vectors:
                for sign in (-1.0, 1.0):
                    qx = kx + sign * Kx
                    qy = ky + sign * Ky
                    arg = 0.5 * (qx * qx * sig_x * sig_x + qy * qy * sig_y * sig_y)
                    amp = c_norm * math.exp(-min(75.0, arg))
                    phase = -(qx * x_c + qy * y_c)
                    re_e += amp * math.cos(phase)
                    im_e += amp * math.sin(phase)

            re_e /= (2.0 * math.sqrt(3.0))
            im_e /= (2.0 * math.sqrt(3.0))
            p_k = (re_e * re_e + im_e * im_e) * (scatter_factor * scatter_factor)
            leaky_power += p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)

    # Average norm of modulated Bloch carrier <c3^2> = 0.5
    norm_total = 0.5
    rad_fraction = leaky_power / max(1e-12, norm_total)
    edge_fraction = edge_energy / max(1e-12, total_energy)

    # Combine vertical radiation Q_rad and lateral finite-mirror Q_lat (v2.0: Calibrated to FDTD ground truth)
    # Physically calibrated radiation prefactor Q0_rad = 550.0 matching Parseval-normalized k-space power
    q_rad = min(3.2e5, (550.0 * slab_factor * mirror_gap_strength) / max(1.0e-5, rad_fraction))
    q_lat = min(3.5e5, (45.0 * mirror_gap_strength) / max(1.2e-4, edge_fraction))
    q_ideal = 1.0 / (1.0 / max(50.0, q_rad) + 1.0 / max(50.0, q_lat))

    # Higher-order mode suppression Q0 / Q1 (v2.0: unclamp artificial 200.0 limit)
    edge1_energy = sum(
        eps_grid[i][j] * (psi1[i][j] ** 2) * cell_area
        for i in range(ng)
        for j in range(ng)
        if math.hypot(xs[i], xs[j]) >= 1650.0
    )
    tot1_energy = sum(eps_grid[i][j] * (psi1[i][j] ** 2) * cell_area for i in range(ng) for j in range(ng))
    edge1_frac = edge1_energy / max(1e-12, tot1_energy)
    q1_est = max(30.0, q_ideal / (1.3 + 16.0 * (edge1_frac / max(1e-4, edge_fraction)) * (0.6 + mode_gap)))
    q0_over_q1 = q_ideal / q1_est

    return {
        "q_ideal": q_ideal,
        "q_rad": q_rad,
        "q_lat": q_lat,
        "vm_norm": vm_norm,
        "gamma_gan": gamma_gan,
        "q0_over_q1": q0_over_q1,
        "delta_lambda_nm": delta_lambda_nm,
        "r_cm_nm": r_cm_nm,
        "mean_core_fill": mean_core_f,
        "mean_mirror_fill": mean_mirror_f,
    }


def evaluate_surrogate(design: dict[str, Any], geom_meta: dict[str, float]) -> tuple[float, dict[str, Any]]:
    holes = [(float(h[0]), float(h[1])) for h in design["holes_nm"]]
    r0 = geom_meta["r0_nm"]
    t_nm = geom_meta["t_nm"]
    a_eff = geom_meta["a_eff_nm"]

    ideal = solve_envelope_and_physics(holes, [r0] * len(holes), t_nm, a_eff)

    # Monte Carlo Fabrication Disorder Suite (sigma_pos = 3.0 nm, sigma_r = 3.0 nm; 8 deterministic trials)
    rng = random.Random(20261029)
    q_pert_list: list[float] = []
    vm_rel_shifts: list[float] = []
    cm_drifts: list[float] = []

    for _trial in range(8):
        p_holes = [(hx + rng.gauss(0.0, 3.0), hy + rng.gauss(0.0, 3.0)) for hx, hy in holes]
        p_radii = [max(20.0, r0 + rng.gauss(0.0, 3.0)) for _ in holes]
        res_p = solve_envelope_and_physics(p_holes, p_radii, t_nm, a_eff)
        q_pert_list.append(res_p["q_ideal"])
        vm_rel_shifts.append(abs(res_p["vm_norm"] - ideal["vm_norm"]) / max(1e-6, ideal["vm_norm"]))
        cm_drifts.append(res_p["r_cm_nm"] / max(1.0, a_eff))

    # P20 conservative robust Q (2nd worst of 8 realizations) + mean shifts
    q_pert_sorted = sorted(q_pert_list)
    q_robust = q_pert_sorted[1]
    q_retention = q_robust / max(1.0, ideal["q_ideal"])
    max_vm_shift = sum(vm_rel_shifts) / len(vm_rel_shifts)
    max_cm_drift = max(cm_drifts)

    # Composite Figure-of-Merit Score (normalized so naive baseline ~ 1.0, meeting all 6 targets yields > 3.0+)
    q_ideal = ideal["q_ideal"]
    vm = ideal["vm_norm"]
    gamma = ideal["gamma_gan"]
    q_ratio = ideal["q0_over_q1"]
    dlam = ideal["delta_lambda_nm"]

    # Strictly positive smooth rewards (log10(Q / 100): Q=1e3 -> 1.0, Q=5e4 -> 2.70, Q=2e5 -> 3.30)
    f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_ideal) / 100.0)))
    f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_robust) / 100.0))) * min(1.15, q_retention / 0.30)

    # Target V_m in [1.5, 5.0] (lambda/n)^3
    if 1.5 <= vm <= 5.0:
        f_vm = 1.0 + 0.12 * math.exp(-((vm - 2.6) / 1.1) ** 2)
    elif vm < 1.5:
        f_vm = max(0.25, vm / 1.5)
    else:
        f_vm = max(0.20, 5.0 / vm)

    f_stability = (1.0 if max_vm_shift <= 0.20 else max(0.3, 0.20 / max_vm_shift)) * (
        1.0 if max_cm_drift <= 0.50 else max(0.3, 0.50 / max_cm_drift)
    )
    f_single_mode = min(1.20, q_ratio / 5.0) * min(1.10, dlam / 3.0)
    f_gamma = min(1.10, gamma / 0.80) if gamma >= 0.80 else max(0.25, (gamma / 0.80) ** 2)

    all_targets_met = (
        q_ideal >= 5.0e4
        and q_robust >= 1.5e4
        and q_retention >= 0.30
        and (1.5 <= vm <= 5.0)
        and max_vm_shift <= 0.20
        and max_cm_drift <= 0.50
        and q_ratio >= 5.0
        and dlam >= 3.0
        and gamma >= 0.80
    )
    milestone_bonus = 1.25 if all_targets_met else 1.0
    score = 0.55 * (0.45 * f_q_ideal + 0.55 * f_q_robust) * f_vm * f_stability * f_single_mode * f_gamma * milestone_bonus

    metrics = {
        **geom_meta,
        "Q_ideal": round(q_ideal, 1),
        "Q_robust_sigma3nm": round(q_robust, 1),
        "Q_retention": round(q_retention, 4),
        "Vm_lambda_n3": round(vm, 4),
        "dVm_rel_sigma3nm": round(max_vm_shift, 4),
        "cm_drift_over_a": round(max_cm_drift, 4),
        "Q0_over_Q1": round(q_ratio, 3),
        "delta_lambda_nm": round(dlam, 3),
        "Gamma_GaN": round(gamma, 4),
        "all_6_targets_met": all_targets_met,
    }
    return score, metrics


METRICS_JSON_KEYS_V4 = (
    "SCORE",
    "Q_ideal",
    "Q_rad",
    "Q_lat",
    "Q_sub",
    "Q_robust_sigma3",
    "Q_sys_min",
    "Q_worst",
    "Q_retention",
    "Vm_over_lambda_n_cubed",
    "dVm_rel_sigma3nm",
    "dVm_sys_max",
    "cm_drift_over_a",
    "Q0_over_Q1",
    "Q0_over_Q1_sys_min",
    "delta_lambda_nm",
    "delta_lambda_sys_min",
    "lambda0_nm",
    "detuning_nm",
    "Gamma_GaN",
    "S_wall",
    "w_min_nm",
    "aspect_ratio",
    "slab_shape",
    "regime",
    "all_6_targets_met",
    "trust_region_status",
    "ood_distance",
    "solver_converged",
    "elapsed_sec",
    "peak_ram_mb",
)


def main() -> int:
    repo = Path(__file__).resolve().parent.parent
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    backend = os.environ.get("EAT_EVAL_BACKEND", "v4").lower()

    try:
        design = load_candidate(repo)
    except Exception as exc:
        print(f"[eval] Candidate Load Error: {exc}", file=sys.stderr)
        print("SCORE: 0")
        return 1

    if backend in ("v4", "default", "auto"):
        try:
            from eat.evaluators.v4 import evaluate_cavity_v4

            ng = int(os.environ.get("EAT_EVAL_V4_NG", "201"))
            seed_offset = int(os.environ.get("EAT_EVAL_SEED_OFFSET", "0"))
            regime = os.environ.get("EAT_REGIME", "A_airbridge")
            run_sys = os.environ.get("EAT_EVAL_RUN_SYSTEMATIC", "1").strip().lower() not in ("0", "false", "no")
            res = evaluate_cavity_v4(
                design,
                ng=ng,
                n_mc=16,
                n_direct_mc=2,
                run_systematic=run_sys,
                seed_offset=seed_offset,
                regime=regime,
            )
            compact = {k: res[k] for k in METRICS_JSON_KEYS_V4 if k in res}
            if not res.get("gate_ok", True):
                print(f"[eval] FABRICATION GATE VIOLATION: {res.get('gate_reason', 'invalid')}")
                print("METRICS_JSON: " + json.dumps(compact, separators=(",", ":")))
                print("SCORE: 0")
                return 0
            if res.get("trust_region_status") == "ood":
                print(
                    f"[eval] WARN: Candidate entered OOD region (ood_distance={res.get('ood_distance')}); "
                    "Colab GPU / HP Z840 3D FDTD checkpoint validation recommended (FR-CAL-04).",
                    file=sys.stderr,
                )
            score = float(res.get("SCORE", 0.0))
            print(f"=== GaN 440nm Uniform-Hole Micro-Oscillator Official Eval (backend=v4.2, ng={ng}, regime={res.get('regime')}) ===")
            print("METRICS_JSON: " + json.dumps(compact, separators=(",", ":")))
            print(json.dumps(compact, indent=2))
            print(f"SCORE: {score:.6f}")
            return 0
        except Exception as exc:
            print(f"[eval] V4 FAIL-CLOSED ERROR: {exc}", file=sys.stderr)
            print("SCORE: 0")
            return 1

    ok, msg, geom_meta = check_fabrication_gates(design)
    if not ok:
        print(f"[eval] FABRICATION GATE VIOLATION: {msg}")
        print("SCORE: 0")
        return 0

    if backend == "wsl_pmp":
        fdtd_script = repo / "eat" / "candidate" / "run_fdtd_eval.py"
        if not fdtd_script.is_file():
            print("[eval] ERROR: EAT_EVAL_BACKEND=wsl_pmp requires eat/candidate/run_fdtd_eval.py", file=sys.stderr)
            print("SCORE: 0")
            return 1
        cmd = ["conda", "run", "-n", "pmp", "python", str(fdtd_script)]
        if os.name == "nt":
            cmd = ["wsl", "-e", "bash", "-lc", f"/root/anaconda3/envs/pmp/bin/python '{fdtd_script.as_posix()}'"]
        proc = subprocess.run(cmd, cwd=str(repo), capture_output=True, text=True)
        sys.stdout.write(proc.stdout + proc.stderr)
        return proc.returncode

    if backend == "v3":
        try:
            v3_py = repo / "eat" / "evaluators" / "v3" / "surrogate_v3.py"
            if v3_py.is_file():
                v3_mod = load_python_module("eat_surrogate_v3", v3_py)
                if v3_mod is not None and hasattr(v3_mod, "predict"):
                    res = v3_mod.predict(design, n_mc=8)
                    score = float(res.get("SCORE", 0.0))
                    print("=== GaN 440nm Uniform-Hole Micro-Oscillator Official Eval (backend=v3) ===")
                    print(json.dumps(res, indent=2))
                    print(f"SCORE: {score:.6f}")
                    return 0
        except Exception as exc:
            print(f"[eval] WARN: v3 evaluator failed ({exc}); falling back to legacy surrogate", file=sys.stderr)

    if backend == "ensemble":
        try:
            ensemble_py = repo / "eat" / "evaluators" / "ensemble.py"
            if ensemble_py.is_file():
                ens_mod = load_python_module("eat_ensemble_eval", ensemble_py)
                if ens_mod is not None and hasattr(ens_mod, "evaluate_ensemble"):
                    score, metrics = ens_mod.evaluate_ensemble(
                        design, geom_meta, repo, official_eval_fn=evaluate_surrogate
                    )
                    print("=== GaN 440nm Uniform-Hole Micro-Oscillator Official Eval (backend=ensemble) ===")
                    print(json.dumps(metrics, indent=2))
                    print(f"SCORE: {score:.6f}")
                    return 0
        except Exception as exc:
            print(f"[eval] WARN: Ensemble evaluator failed ({exc}); falling back to surrogate", file=sys.stderr)

    score, metrics = evaluate_surrogate(design, geom_meta)
    print("=== GaN 440nm Uniform-Hole Micro-Oscillator Official Eval (backend=surrogate) ===")
    print(json.dumps(metrics, indent=2))
    print(f"SCORE: {score:.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
