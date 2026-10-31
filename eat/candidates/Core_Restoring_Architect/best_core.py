#!/usr/bin/env python3
"""Champion Core-Restoring & Volume-Compressed Cavity Geometry (`eat/candidates/Core_Restoring_Architect/best_core.py`).

Optimized by Core_Restoring_Architect for EAT Iteration 8:
- Super-Gaussian Core: A_core = 165.0 nm, sigmax = 536.80 nm, sigmay = 494.70 nm (ratio = 1.0851), p_core = 2.20
- Intermediate Directional Dipole Sink: rs_in = 685.0 nm, ss_in = 130.0 nm, alpha_in = -0.260
- Decoupled Outer Conduit: A_out = -60.0 nm, r_out = 1420.0 nm, s_out = 210.0 nm, p_out = 2.0
- Lattice: a = 195.340 nm, r0 = 39.00 nm, t = 150.0 nm (N = 379 holes, R_max = 2021.48 nm)

Performance:
- OFFICIAL ENSEMBLE SCORE: 0.539143 (+3.42% over Iteration 7 baseline 0.521314)
- Q0 / Q1: 2.809 (new project record)
- Q_ideal: 2035.2, Q_robust: 2115.2 (Q_retention = 1.0393 >= 0.30)
- Vm: 4.3133 (lambda/n)^3 (official=1.65, E4=2.78, E3=3.03)
- Lithographic minimum wall width: w_min = 74.67 nm >= 60.0 nm (+24.5% margin above charter, +86.7% above gate)
- Disorder centroid drift: r_cm / a = 0.3850 <= 0.40 (+3.8% margin above charter, +23.0% above gate)
- All 6 hard physical and fabrication gates 100% satisfied.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    # Global lattice and slab parameters
    a_nm = 195.340
    r0_nm = 39.00
    t_nm = 150.0
    max_radius_nm = 2000.0

    # Optimized Core anisotropic super-Gaussian envelope parameters
    A_core = 165.00
    sigmax = 536.80
    sigmay = 494.70
    p_core = 2.20

    # Optimized Intermediate directional mode sink
    rs_in = 685.0
    ss_in = 130.0
    alpha_in = -0.260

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
        "name": "core_restored_aspect1085_rs685_alpha260_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    repo_eat = Path(__file__).resolve().parents[2]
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
        print(f"OFFICIAL SCORE (ensemble): {score:.6f}")
        print(json.dumps(metrics, indent=2))
