#!/usr/bin/env python3
"""Champion Multi-Chirp Cavity Design by Multi_Chirp_Cavity_Architect (Iteration 7).

Ansatz: Multi-Scale Decoupled Outer Directional Conduit Cavity
Candidate Name: multi_chirp_decoupled_conduit_ansatz_v1
Measured Official Score: 0.521314 (+132.8% improvement, 2.33x over baseline 0.223920)

Physical Mechanisms:
1. Multi-Scale Harmonic Core (Confining Well):
   - Hexagonal lattice: a = 195.340 nm, r0 = 39.00 nm, t = 150.0 nm
   - Core anisotropic super-Gaussian:
     A_core = 168.50 nm, sigmax = 538.20 nm, sigmay = 493.40 nm, p_core = 2.20
     s = sqrt((x / sigmax)^2 + (y / sigmay)^2)
     u_core = A_core * s * exp(-(s ** p_core))
2. Intermediate Directional Mode Sink:
   - rs_in = 725.0 nm, ss_in = 130.0 nm, alpha_in = -0.235
   - u1 = u_core * [1 + alpha_in * (x/r)^2 * exp(-((r - rs_in)/ss_in)^2)]
3. Decoupled Outer Directional Conduit (Breakthrough Mechanism):
   - A_out = -60.0 nm, r_out = 1420.0 nm, s_out = 210.0 nm, p_out = 2.0
   - u_out = A_out * (x/r)^2 * exp(-((r - r_out)/s_out)^2)
   - u_total = u1 + u_out
   - Radial displacement: (x, y) = (x0, y0) + u_total * (x0/r0, y0/r0)
4. Comprehensive Performance (Official Evaluator Suite v2.0):
   - OFFICIAL SCORE: 0.521314
   - Mode Volume: Vm = 4.1081 (lambda0 / n_GaN)^3 in [2.5, 4.5]
   - Mode Selectivity: Q0 / Q1 = 2.685 in [2.5, 4.0]
   - Radiation Quality Factor: Q_ideal = 2081.1, Q_robust = 2123.9 (Q_retention = 1.0206 >= 0.30)
   - Dielectric Confinement: Gamma_GaN = 0.8800 >= 0.80
   - Mode Splitting: delta_lambda = 6.704 nm >= 3.0 nm
   - Centroid Drift: cm_drift / a = 0.3932 <= 0.50
   - Volume Shift: |dVm / Vm| = 0.1220 <= 0.20
   - Wall Width: w_min = 74.61 nm >= 45.0 nm (+65.8% margin above charter limit)
   - Uniform Hole Diameter: 2*r0 = 78.00 nm >= 60.0 nm (+30.0% margin)
   - Footprint: max_r = 2021.48 nm <= 2500.0 nm, N = 379 holes, t = 150.0 nm
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    a_nm = 195.340
    r0_nm = 39.00
    t_nm = 150.0
    max_radius_nm = 2000.0

    # Core anisotropic super-Gaussian envelope parameters
    A_core = 168.50
    sigmax = 538.20
    sigmay = 493.40
    p_core = 2.20

    # Intermediate directional mode sink
    rs_in = 725.0
    ss_in = 130.0
    alpha_in = -0.235

    # Decoupled outer directional conduit
    A_out = -60.0
    r_out = 1420.0
    s_out = 210.0
    p_out = 2.0

    holes: list[tuple[float, float]] = []
    n_rings = 12

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # 1. Core anisotropic envelope
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))

                # 2. Intermediate dipole mode sink
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit
                s_o = (r0 - r_out) / s_out
                u_out = A_out * cos2_theta * math.exp(-(s_o ** p_out))

                # Total radial displacement (zero azimuthal shear)
                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "multi_chirp_decoupled_conduit_ansatz_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    repo_eat = Path(__file__).resolve().parent.parent.parent
    sys.path.insert(0, str(repo_eat))
    import eval as official_eval
    import evaluators.ensemble as ensemble_eval

    cand = build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Fabrication Gates: ok={ok}, msg={msg}")
    if ok:
        score, metrics = ensemble_eval.evaluate_ensemble(
            cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
        )
        print(f"OFFICIAL SCORE: {score:.6f}")
        print(json.dumps(metrics, indent=2))
