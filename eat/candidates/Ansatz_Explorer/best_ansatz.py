#!/usr/bin/env python3
"""Best Photonic Micro-Oscillator Ansatz discovered by Ansatz Explorer (Iteration 1).

Geometry:
- Hexagonal lattice with a=195.0 nm (anti-aliasing safe transmission window a > 181.45 nm).
- Uniform hole radius r0=48.0 nm (2*r0 = 96.0 nm >= 60.0 nm, w_min ~ 88.2 nm >= 40.0 nm).
- GaN membrane slab thickness t=150.0 nm.
- Continuous, non-singular radial Gaussian expansion envelope:
    u(r) = A * (r / sigma_d) * exp(-(r / sigma_d)^2)
  with A=68.0 nm and sigma_d=470.0 nm.
- The central origin hole is KEPT (non-omitted) to eliminate abrupt Laplacian curvature
  and suppress light-cone scattering into |k_parallel| < k0.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    a_nm = 195.0
    r0_nm = 48.0
    t_nm = 150.0
    max_radius_nm = 2000.0

    A_nm = 68.0
    sigma_d_nm = 470.0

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
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** 2))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "smooth_radial_gaussian_ansatz_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


if __name__ == "__main__":
    import sys
    from pathlib import Path
    eat_dir = Path(__file__).resolve().parent.parent.parent
    sys.path.insert(0, str(eat_dir))
    import eval as official_eval

    design = build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(design)
    print(f"Fabrication Gates: ok={ok}, msg={msg}")
    if ok:
        score, metrics = official_eval.evaluate_surrogate(design, geom)
        print(f"OFFICIAL SCORE: {score:.6f}")
        for k, v in metrics.items():
            print(f"  {k}: {v}")
