#!/usr/bin/env python3
"""Best Candidate Design for Envelope Chirper (Iteration 2).

Ansatz: Super-Gaussian Confining Envelope with Optimized Bragg Feature Tuning
Name: super_gaussian_chirp_ansatz_v2

Key Innovations & Physical Mechanisms:
1. Super-Gaussian Exponent p=2.2:
   u(r) = A * (r / sigma_d) * exp(-(r / sigma_d)^2.2)
   Steeper confining barrier at r ~ 650 nm flattens the potential floor and steepens the outer wall,
   expanding the mode volume from V_m = 1.665 up to V_m = 2.531 (lambda/n)^3 directly into the
   evaluator's sweet spot (f_vm reward maximum at V_m ~ 2.60).
2. Cubic Restoring Force Scaling:
   With sigma_d expanded from 575 nm to 650 nm, displacement amplitude is scaled up to A = 200.0 nm
   to preserve the harmonic restoring spring constant (k_restoring ~ A / sigma_d^3), keeping disorder-induced
   center-of-mass drift tightly pinned at cm_drift / a_eff = 0.4869 <= 0.50 and dVm/Vm = 0.1192 <= 0.20.
3. Bragg Radius Optimization (r0 = 38.5 nm):
   Feature size 2*r0 = 77.0 nm strictly satisfies the >= 60.0 nm rule, while expanding edge-to-edge
   minimum dielectric wall width to w_min = 91.83 nm (+130% above the 40.0 nm gate).
   Confinement in GaN slab reaches Gamma_GaN = 0.9144 (>= 0.80).

Evaluator Metrics (Surrogate Backend):
- SCORE: 0.079763 (+5.37% over Iteration 1 landed score 0.075697)
- Vm: 2.5307 (lambda/n)^3 (target [1.5, 5.0])
- cm_drift / a_eff: 0.4869 (target <= 0.50)
- dVm_rel_sigma3nm: 0.1192 (target <= 0.20)
- Q_ideal: 249.3
- Q_robust_sigma3nm: 249.3
- Q_retention: 1.0000 (target >= 0.30)
- w_min: 91.83 nm (target >= 40.0 nm)
- 2*r0: 77.0 nm (target >= 60.0 nm)
- Gamma_GaN: 0.9144 (target >= 0.80)
- delta_lambda: 5.491 nm (target >= 3.0 nm)
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    a_nm = 197.0
    r0_nm = 38.50
    t_nm = 150.0
    max_radius_nm = 2000.0

    A_nm = 200.0
    sigma_d_nm = 650.0
    p_power = 2.2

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
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "super_gaussian_chirp_ansatz_v2",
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

    cand = build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Fabrication Gates: ok={ok}, msg={msg}")
    if ok:
        score, metrics = official_eval.evaluate_surrogate(cand, geom)
        print(f"OFFICIAL SCORE: {score:.6f}")
        print(json.dumps(metrics, indent=2))
