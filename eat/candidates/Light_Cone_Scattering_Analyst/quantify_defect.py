#!/usr/bin/env python3
"""Isolate defect scattering vs carrier leakage scaling."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

K0 = 2.0 * math.pi / 440.0
CUBIC_LAMBDA_OVER_N_NM3 = (440.0 / 2.40) ** 3

def quantify_defect_thresholds():
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    nk = 13
    dk = (2.0 * K0) / (nk - 1)

    # Let's take an envelope psi0 of width sigma = 500 nm (normalized)
    sigma_mode = 500.0
    psi0 = [[math.exp(-(xs[i]**2 + xs[j]**2) / (2.0 * sigma_mode**2)) for j in range(ng)] for i in range(ng)]
    for k in range(ng):
        psi0[0][k] = psi0[ng-1][k] = psi0[k][0] = psi0[k][ng-1] = 0.0
    s = math.sqrt(sum(psi0[i][j]**2 for i in range(ng) for j in range(ng))) or 1.0
    psi0 = [[psi0[i][j] / s for j in range(ng)] for i in range(ng)]

    bloch_norm = sum(psi0[i][j]**2 for i in range(ng) for j in range(ng)) * cell_area

    # Suppose scatter_defect is uniform or centered
    # scatter_defect = 22 * grad_f + 9500 * lap_f
    # Let's test different values of scatter_defect_peak S_0
    # where scatter_defect(r) = S_0 * exp(-r^2 / (2 * sigma_s^2))
    print(f"{'S_0':>10} | {'grad_equiv':>12} | {'lap_equiv':>12} | {'leaky_power':>14} | {'rad_fraction':>14} | {'q_rad_defect':>14}")
    print("-" * 88)

    for S_0 in [1.0, 0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 0.0005, 0.0001]:
        # grad_equiv = S_0 / 22.0 if only grad_f
        # lap_equiv = S_0 / 9500.0 if only lap_f
        grad_equiv = S_0 / 22.0
        lap_equiv = S_0 / 9500.0

        field = [[psi0[i][j] * S_0 * math.exp(-(xs[i]**2 + xs[j]**2)/(2.0 * 500.0**2)) for j in range(ng)] for i in range(ng)]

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

        print(f"{S_0:10.5f} | {grad_equiv:12.4e} | {lap_equiv:12.4e} | {leaky_power:14.4e} | {rad_fraction:14.6e} | {q_rad:14.1f}")

quantify_defect_thresholds()
