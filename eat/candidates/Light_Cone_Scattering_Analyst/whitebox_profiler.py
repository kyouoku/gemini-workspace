#!/usr/bin/env python3
"""Whitebox Profiler for Light Cone Scattering and Evaluator Bottlenecks.
Team 6: Light_Cone_Scattering_Analyst.
"""
import sys
import math
import json
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import candidate.cavity_design as current_design
import evaluators.evaluator_e4_gauss_bragg as e4_eval

LAMBDA0_NM = 440.0
N_GAN = 2.40
N_AIR = 1.00
K0 = 2.0 * math.pi / LAMBDA0_NM
CUBIC_LAMBDA_OVER_N_NM3 = (LAMBDA0_NM / N_GAN) ** 3


def instrumented_solve_physics(holes, radii, t_nm, a_eff_nm, force_scatter_defect_zero=False, force_bloch_c3_zero=False):
    """Instrumented version of solve_envelope_and_physics from eat/eval.py."""
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    slab_factor = 1.0 - 0.0008 * ((t_nm - 150.0) ** 2)
    sigma_p = max(120.0, 0.85 * a_eff_nm)
    inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
    norm_gauss = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)

    fill_grid = [[0.0] * ng for _ in range(ng)]
    local_pitch_shift = [[0.0] * ng for _ in range(ng)]

    for h_idx, (hx, hy) in enumerate(holes):
        hr = radii[h_idx]
        h_area = math.pi * hr * hr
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
                    local_pitch_shift[ix][iy] += w * math.hypot(hx, hy)

    eps_grid = [[0.0] * ng for _ in range(ng)]
    pot_grid = [[0.0] * ng for _ in range(ng)]
    mirror_fill_vals = []
    core_fill_vals = []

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
    mirror_gap_strength = math.exp(-((mean_mirror_f - 0.285) / 0.12) ** 2) * (1.0 if mean_mirror_f > 0.10 else 0.15)

    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            rr = math.hypot(xs[ix], xs[iy])
            if rr <= mirror_outer_r:
                well = 32.0 * (f_loc - mean_mirror_f)
            else:
                well = 2.5 + 0.004 * (rr - mirror_outer_r)
            pot_grid[ix][iy] = well

    alpha_kin = 0.16 * (dx / 180.0) ** 2

    def apply_h(vec):
        out = [[0.0] * ng for _ in range(ng)]
        for i in range(1, ng - 1):
            for j in range(1, ng - 1):
                lap = vec[i + 1][j] + vec[i - 1][j] + vec[i][j + 1] + vec[i][j - 1] - 4.0 * vec[i][j]
                out[i][j] = -alpha_kin * lap + pot_grid[i][j] * vec[i][j]
        return out

    def normalize(vec):
        s = math.sqrt(sum(vec[i][j] ** 2 for i in range(ng) for j in range(ng))) or 1.0
        return [[vec[i][j] / s for j in range(ng)] for i in range(ng)]

    def inner(a, b):
        return sum(a[i][j] * b[i][j] for i in range(ng) for j in range(ng))

    c_shift = 8.0
    psi0 = normalize([[math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 520.0**2)) for j in range(ng)] for i in range(ng)])
    for _ in range(45):
        h0 = apply_h(psi0)
        nxt = [[c_shift * psi0[i][j] - h0[i][j] for j in range(ng)] for i in range(ng)]
        for k in range(ng):
            nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
        psi0 = normalize(nxt)

    psi1 = normalize([[xs[i] * math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 600.0**2)) for j in range(ng)] for i in range(ng)])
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

    eff_z_nm = 0.78 * t_nm
    vm_nm3 = (total_energy * eff_z_nm) / max(1e-12, max_energy_density)
    vm_norm = vm_nm3 / CUBIC_LAMBDA_OVER_N_NM3
    gamma_gan = (gan_energy / max(1e-12, total_energy)) * (0.93 * slab_factor)

    k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff_nm)))))

    grad_f_grid = [[0.0] * ng for _ in range(ng)]
    lap_f_grid = [[0.0] * ng for _ in range(ng)]
    scatter_defect_grid = [[0.0] * ng for _ in range(ng)]
    field_bloch = [[0.0] * ng for _ in range(ng)]
    field_defect = [[0.0] * ng for _ in range(ng)]
    field_samples = [[0.0] * ng for _ in range(ng)]

    total_bloch_norm = 0.0
    s3_2 = math.sqrt(3.0) / 2.0

    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
            lap_f = abs(
                fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]
            ) / (dx * dx)
            scatter_defect = 22.0 * grad_f + 9500.0 * lap_f
            if force_scatter_defect_zero:
                scatter_defect = 0.0
            grad_f_grid[i][j] = grad_f
            lap_f_grid[i][j] = lap_f
            scatter_defect_grid[i][j] = scatter_defect

            c3 = (
                math.cos(k_carrier * xs[i])
                + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j]))
                + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))
            ) / math.sqrt(3.0)
            if force_bloch_c3_zero:
                c3 = 0.0

            field_bloch[i][j] = psi0[i][j] * c3
            field_defect[i][j] = psi0[i][j] * scatter_defect
            val = psi0[i][j] * (c3 + scatter_defect)
            field_samples[i][j] = val
            total_bloch_norm += val * val * cell_area

    nk = 13
    dk = (2.0 * K0) / (nk - 1)
    leaky_power_tot = 0.0
    leaky_power_bloch_only = 0.0
    leaky_power_defect_only = 0.0

    for ikx in range(nk):
        kx = -K0 + ikx * dk
        for iky in range(nk):
            ky = -K0 + iky * dk
            k_mag = math.hypot(kx, ky)
            if k_mag >= K0:
                continue
            cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))
            weight = (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)

            re_tot, im_tot = 0.0, 0.0
            re_bloch, im_bloch = 0.0, 0.0
            re_defect, im_defect = 0.0, 0.0

            for i in range(1, ng - 1):
                xi = xs[i]
                for j in range(1, ng - 1):
                    fval = field_samples[i][j]
                    bval = field_bloch[i][j]
                    dval = field_defect[i][j]
                    phase = kx * xi + ky * xs[j]
                    c_ph = math.cos(phase)
                    s_ph = math.sin(phase)

                    re_tot += fval * c_ph
                    im_tot += fval * s_ph

                    re_bloch += bval * c_ph
                    im_bloch += bval * s_ph

                    re_defect += dval * c_ph
                    im_defect += dval * s_ph

            p_tot = (re_tot * re_tot + im_tot * im_tot) * (cell_area * cell_area)
            p_bloch = (re_bloch * re_bloch + im_bloch * im_bloch) * (cell_area * cell_area)
            p_defect = (re_defect * re_defect + im_defect * im_defect) * (cell_area * cell_area)

            leaky_power_tot += p_tot * weight
            leaky_power_bloch_only += p_bloch * weight
            leaky_power_defect_only += p_defect * weight

    rad_fraction = leaky_power_tot / max(1e-12, total_bloch_norm)
    edge_fraction = edge_energy / max(1e-12, total_energy)

    q_rad = min(3.2e5, (2.2 * slab_factor * mirror_gap_strength) / max(8.0e-6, rad_fraction))
    q_lat = min(3.5e5, (45.0 * mirror_gap_strength) / max(1.2e-4, edge_fraction))
    q_ideal = 1.0 / (1.0 / max(250.0, q_rad) + 1.0 / max(250.0, q_lat))

    edge1_energy = sum(
        eps_grid[i][j] * (psi1[i][j] ** 2) * cell_area
        for i in range(ng)
        for j in range(ng)
        if math.hypot(xs[i], xs[j]) >= 1650.0
    )
    tot1_energy = sum(eps_grid[i][j] * (psi1[i][j] ** 2) * cell_area for i in range(ng) for j in range(ng))
    edge1_frac = edge1_energy / max(1e-12, tot1_energy)
    d_denom = 1.3 + 16.0 * (edge1_frac / max(1e-4, edge_fraction)) * (0.6 + mode_gap)
    q1_est = max(200.0, q_ideal / d_denom)
    q0_over_q1 = q_ideal / q1_est

    # Weighted core averages for grad_f and lap_f
    psi_sum = sum(psi0[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1)) or 1.0
    core_grad_f = sum(psi0[i][j] * grad_f_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1)) / psi_sum
    core_lap_f = sum(psi0[i][j] * lap_f_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1)) / psi_sum
    core_scatter_defect = sum(psi0[i][j] * scatter_defect_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1)) / psi_sum

    max_grad_f = max(grad_f_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1))
    max_lap_f = max(lap_f_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1))
    max_scatter_defect = max(scatter_defect_grid[i][j] for i in range(1, ng - 1) for j in range(1, ng - 1))

    return {
        "q_ideal": q_ideal,
        "q_rad": q_rad,
        "q_lat": q_lat,
        "q1_est": q1_est,
        "q0_over_q1": q0_over_q1,
        "d_denom": d_denom,
        "vm_norm": vm_norm,
        "gamma_gan": gamma_gan,
        "rad_fraction": rad_fraction,
        "leaky_power_tot": leaky_power_tot,
        "leaky_power_bloch_only": leaky_power_bloch_only,
        "leaky_power_defect_only": leaky_power_defect_only,
        "total_bloch_norm": total_bloch_norm,
        "core_grad_f": core_grad_f,
        "core_lap_f": core_lap_f,
        "core_scatter_defect": core_scatter_defect,
        "max_grad_f": max_grad_f,
        "max_lap_f": max_lap_f,
        "max_scatter_defect": max_scatter_defect,
        "mean_mirror_f": mean_mirror_f,
        "mirror_gap_strength": mirror_gap_strength,
        "k_carrier": k_carrier,
    }


def main():
    print("=" * 70)
    print("1. PROFILING PRODUCTION LANDED GEOMETRY IN OFFICIAL EVALUATOR")
    print("=" * 70)
    cand = current_design.build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    assert ok, f"Gate failed: {msg}"

    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    res_nominal = instrumented_solve_physics(holes, radii, t_nm, a_eff)
    print(f"Nominal q_rad: {res_nominal['q_rad']:.4f}")
    print(f"Nominal q_lat: {res_nominal['q_lat']:.4f}")
    print(f"Nominal q_ideal: {res_nominal['q_ideal']:.4f}")
    print(f"Nominal q1_est: {res_nominal['q1_est']:.4f}")
    print(f"Nominal q0/q1: {res_nominal['q0_over_q1']:.4f}")
    print(f"Nominal D_denom: {res_nominal['d_denom']:.4f}")
    print(f"Nominal rad_fraction: {res_nominal['rad_fraction']:.6e}")
    print(f"Nominal leaky_power_tot: {res_nominal['leaky_power_tot']:.6e}")
    print(f"Nominal leaky_power_bloch_only: {res_nominal['leaky_power_bloch_only']:.6e}")
    print(f"Nominal leaky_power_defect_only: {res_nominal['leaky_power_defect_only']:.6e}")
    print(f"Core grad_f: {res_nominal['core_grad_f']:.6e}")
    print(f"Core lap_f: {res_nominal['core_lap_f']:.6e}")
    print(f"Core scatter_defect: {res_nominal['core_scatter_defect']:.6e}")
    print(f"Max grad_f: {res_nominal['max_grad_f']:.6e}")
    print(f"Max lap_f: {res_nominal['max_lap_f']:.6e}")
    print(f"Max scatter_defect: {res_nominal['max_scatter_defect']:.6e}")

    # Test what happens if scatter_defect = 0
    res_no_defect = instrumented_solve_physics(holes, radii, t_nm, a_eff, force_scatter_defect_zero=True)
    print("\n--- If scatter_defect == 0 (Pure Bloch carrier + envelope) ---")
    print(f"q_rad: {res_no_defect['q_rad']:.4f}")
    print(f"q_ideal: {res_no_defect['q_ideal']:.4f}")
    print(f"q0_over_q1: {res_no_defect['q0_over_q1']:.4f}")
    print(f"rad_fraction: {res_no_defect['rad_fraction']:.6e}")
    print(f"leaky_power_tot: {res_no_defect['leaky_power_tot']:.6e}")

    # Test what happens if bloch c3 = 0 (Pure scatter defect)
    res_defect_only = instrumented_solve_physics(holes, radii, t_nm, a_eff, force_bloch_c3_zero=True)
    print("\n--- If c3 == 0 (Pure scatter defect term) ---")
    print(f"q_rad: {res_defect_only['q_rad']:.4f}")
    print(f"rad_fraction: {res_defect_only['rad_fraction']:.6e}")
    print(f"leaky_power_tot: {res_defect_only['leaky_power_tot']:.6e}")


if __name__ == "__main__":
    main()
