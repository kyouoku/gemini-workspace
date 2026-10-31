#!/usr/bin/env python3
"""Investigate the exact origin of the leaky power in eat/eval.py."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

K0 = 2.0 * math.pi / 440.0
s3_2 = math.sqrt(3.0) / 2.0

def test_c3_ft():
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    # Test for different a_eff values from 180 to 200 nm
    nk = 13
    dk = (2.0 * K0) / (nk - 1)

    print(f"{'a_eff':>6} | {'k_carrier':>10} | {'k_alias':>10} | {'bloch_norm':>12} | {'leaky_power':>12} | {'rad_fraction':>12} | {'q_rad_ideal':>12}")
    print("-" * 88)

    for a_eff in [180.0, 181.45, 185.0, 190.0, 195.0, 197.0, 199.0, 200.0]:
        k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff)))))
        k_s = 2.0 * math.pi / dx
        k_alias = k_s - k_carrier

        # Assume a Gaussian envelope psi0 of width sigma = 500 nm
        sigma_mode = 500.0
        psi0 = [[math.exp(-(xs[i]**2 + xs[j]**2) / (2.0 * sigma_mode**2)) for j in range(ng)] for i in range(ng)]
        # zero out boundary
        for k in range(ng):
            psi0[0][k] = psi0[ng-1][k] = psi0[k][0] = psi0[k][ng-1] = 0.0
        s = math.sqrt(sum(psi0[i][j]**2 for i in range(ng) for j in range(ng))) or 1.0
        psi0 = [[psi0[i][j] / s for j in range(ng)] for i in range(ng)]

        field = [[0.0] * ng for _ in range(ng)]
        bloch_norm = 0.0
        for i in range(1, ng - 1):
            for j in range(1, ng - 1):
                c3 = (
                    math.cos(k_carrier * xs[i])
                    + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j]))
                    + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))
                ) / math.sqrt(3.0)
                val = psi0[i][j] * c3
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
        print(f"{a_eff:6.2f} | {k_carrier:10.6f} | {k_alias:10.6f} | {bloch_norm:12.4e} | {leaky_power:12.4e} | {rad_fraction:12.6f} | {q_rad:12.4f}")

test_c3_ft()
