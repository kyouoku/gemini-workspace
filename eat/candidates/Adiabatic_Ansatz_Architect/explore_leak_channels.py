#!/usr/bin/env python3
"""Systematic exploration of isotropic core + peripheral leak channel architectures.
"""
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import fast_ansatz_screener as screener

print("=== Experiment 1: Core Aspect Ratio Sweep (sigma_x vs sigma_y) ===", flush=True)
# Keep geometric mean sigma = sqrt(sx * sy) ~ 515 nm, A = 168.5, p = 2.20
sigma_geom = 515.35
for ratio in [1.000, 1.030, 1.060, 1.090, 1.120, 1.150]:
    sx = sigma_geom * math.sqrt(ratio)
    sy = sigma_geom / math.sqrt(ratio)
    def disp_core(x0, y0, r0, sx_v=sx, sy_v=sy):
        s = math.hypot(x0 / sx_v, y0 / sy_v)
        u = 168.50 * s * math.exp(-(s ** 2.20))
        return u * (x0 / r0), u * (y0 / r0)

    cand = screener.build_cand_from_disp(disp_core, f"core_ratio_{ratio:.3f}")
    res = screener.fast_eval_design(cand)
    print(f"ratio={ratio:5.3f} (sx={sx:5.1f}, sy={sy:5.1f}) | Q01={res['Q0_over_Q1']:.3f} | E1_Q01={res['E1_Q01']:.3f} | E6_Q01={res['E6_Q01']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)

print("\n=== Experiment 2: Directional Dipole Sink along x-axis for r > 3a ===", flush=True)
# Form: u = u_base * [1 + alpha * (x^2 / r^2) * w(r)]
# where w(r) = exp(-((r - r_sink)/150)^2)
for r_sink in [550.0, 650.0, 750.0]:
    for alpha in [-0.25, -0.15, -0.08, +0.08, +0.15, +0.25]:
        sx_nom = 538.20
        sy_nom = 493.40
        def disp_dipole(x0, y0, r0, rs=r_sink, al=alpha):
            s = math.hypot(x0 / sx_nom, y0 / sy_nom)
            u_base = 168.50 * s * math.exp(-(s ** 2.20))
            w = math.exp(-(((r0 - rs) / 150.0) ** 2))
            cos2_theta = (x0 * x0) / (r0 * r0)
            u = u_base * (1.0 + al * cos2_theta * w)
            return u * (x0 / r0), u * (y0 / r0)

        cand = screener.build_cand_from_disp(disp_dipole, f"dipole_rs{r_sink:.0f}_al{alpha:+.2f}")
        res = screener.fast_eval_design(cand)
        print(f"rs={r_sink:4.0f}, al={alpha:+5.2f} | Q01={res['Q0_over_Q1']:.3f} | E1_Q01={res['E1_Q01']:.3f} | E6_Q01={res['E6_Q01']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f})", flush=True)
