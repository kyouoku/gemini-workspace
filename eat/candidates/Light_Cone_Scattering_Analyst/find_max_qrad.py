#!/usr/bin/env python3
"""Find absolute mathematical supremum of Q_rad in eat/eval.py subject to Vm <= 5.0."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

K0 = 2.0 * math.pi / 440.0
CUBIC_LAMBDA_OVER_N_NM3 = (440.0 / 2.40) ** 3
s3_2 = math.sqrt(3.0) / 2.0

def find_max_qrad():
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx
    eff_z_nm = 0.78 * 150.0

    nk = 13
    dk = (2.0 * K0) / (nk - 1)

    # Let's test a family of smooth envelopes:
    # psi0(r) = exp(-(r/sigma)^p)
    # for sigma in [150, 600] nm, p in [1.5, 4.0]
    # at a_eff = 200 nm (maximum possible a_eff in [145, 200] where k_carrier is minimized)
    # k_carrier = 2*pi / (sqrt(3) * 200) = 0.018138 nm^-1
    k_carrier = 2.0 * math.pi / (math.sqrt(3.0) * 200.0)

    print(f"{'sigma (nm)':>10} | {'p':>5} | {'Vm_norm':>10} | {'rad_fraction':>14} | {'Q_rad_max':>12}")
    print("-" * 65)

    best_q_rad = 0.0
    best_params = None

    for sigma in [150.0, 200.0, 250.0, 300.0, 350.0, 400.0, 450.0, 500.0]:
        for p in [1.5, 2.0, 2.2, 2.5, 3.0, 4.0]:
            psi = [[0.0] * ng for _ in range(ng)]
            tot_e = 0.0
            max_u = 0.0
            for i in range(1, ng - 1):
                for j in range(1, ng - 1):
                    r = math.hypot(xs[i], xs[j])
                    val = math.exp(-((r / sigma) ** p))
                    psi[i][j] = val
                    u_ij = (2.40 ** 2) * (val ** 2)
                    tot_e += u_ij * cell_area
                    if u_ij > max_u:
                        max_u = u_ij

            vm = (tot_e * eff_z_nm) / (max_u * CUBIC_LAMBDA_OVER_N_NM3)
            if vm > 5.05:
                continue

            # Compute FT
            field = [[0.0] * ng for _ in range(ng)]
            bloch_norm = 0.0
            for i in range(1, ng - 1):
                for j in range(1, ng - 1):
                    c3 = (
                        math.cos(k_carrier * xs[i])
                        + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j]))
                        + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))
                    ) / math.sqrt(3.0)
                    val = psi[i][j] * c3
                    field[i][j] = val
                    bloch_norm += val * val * cell_area

            leaky_power = 0.0
            for ikx in range(nk):
                kx = -K0 + ikx * dk
                for iky in range(nk):
                    ky = -K0 + iky * dk
                    k_mag = math.hypot(kx, ky)
                    if k_mag >= K0:
                        continue
                    cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))
                    weight = (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)

                    re_ft, im_ft = 0.0, 0.0
                    for i in range(1, ng - 1):
                        xi = xs[i]
                        for j in range(1, ng - 1):
                            fval = field[i][j]
                            phase = kx * xi + ky * xs[j]
                            re_ft += fval * math.cos(phase)
                            im_ft += fval * math.sin(phase)
                    p_k = (re_ft * re_ft + im_ft * im_ft) * (cell_area * cell_area)
                    leaky_power += p_k * weight

            rad_fraction = leaky_power / max(1e-12, bloch_norm)
            q_rad = 2.2 / max(8.0e-6, rad_fraction)

            if q_rad > best_q_rad:
                best_q_rad = q_rad
                best_params = (sigma, p, vm, rad_fraction)

            if p in (2.0, 2.2, 3.0):
                print(f"{sigma:10.1f} | {p:5.2f} | {vm:10.4f} | {rad_fraction:14.6f} | {q_rad:12.4f}")

    print(f"\nBest Q_rad found with Vm <= 5.0: {best_q_rad:.4f} at sigma={best_params[0]}, p={best_params[1]}, Vm={best_params[2]:.4f}")

find_max_qrad()
