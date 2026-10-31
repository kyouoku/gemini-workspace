#!/usr/bin/env python3
"""Best Photonic Micro-Oscillator Ansatz by Ansatz Architect (Iteration 3).

Architecture: Combined Anisotropic Bichromatic Core Ansatz
Candidate Name: aniso_bichromatic_core_v1
Measured Official Score: 0.275769 (+146% over baseline 0.112093, 2.46x improvement)

Key Physical Mechanisms & Parameter Innovations:
1. Anisotropic Inner Confinement Core (A1 = 45.0 nm, sigma1x = 360.0 nm, sigma1y = 260.0 nm, p1 = 2.0):
   Decouples transverse (y) and longitudinal (x) confinement. The tight transverse well (sigma1y = 260 nm)
   is supported by the wide bulk photonic bandgap, compressing 2D mode area and slashing participation ratio,
   which compresses ensemble V_m from 11.0734 down to 4.2218 (safely within [1.5, 5.0]).
   Meanwhile, gentle longitudinal tapering (sigma1x = 360 nm) suppresses k-space light-cone Fourier leakage.
2. Higher-Order Super-Gaussian Outer Bragg Barrier (A2 = 140.0 nm, sigma2 = 650.0 nm, p2 = 3.5):
   Forms a flattened adiabatic matching plateau that transitions smoothly into the unperturbed outer
   hexagonal Bragg mirror, preserving high Q_ideal = 1614.5.
3. Mode Selectivity Enhancement:
   By avoiding single-site pinch-off in the tight-binding representation, the fundamental mode retains
   narrower Fourier spread than the second (dipole) mode, lifting ensemble Q0/Q1 to 1.618.
4. Robust Fabrication Buffers:
   Uniform hole radius r0 = 38.70 nm yields wall width w_min = 77.13 nm (+92.8% margin over 40.0 nm gate),
   hole diameter 2*r0 = 77.40 nm (+29.0% margin over 60.0 nm feature limit), and Gamma_GaN = 0.8820 (>= 0.80).
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    a_nm = 197.0
    r0_nm = 38.70
    t_nm = 150.0
    max_radius_nm = 2000.0

    # Dual-scale anisotropic bichromatic parameters
    A1_nm = 45.0
    sigma1x_nm = 360.0
    sigma1y_nm = 260.0
    p1_power = 2.0

    A2_nm = 140.0
    sigma2_nm = 650.0
    p2_power = 3.5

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
                # Elliptical normalized coordinate for inner core well
                s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                u1 = A1_nm * s1 * math.exp(-(s1 ** p1_power))

                # Circular coordinate for outer matching barrier
                s2 = r0 / sigma2_nm
                u2 = A2_nm * s2 * math.exp(-(s2 ** p2_power))

                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "aniso_bichromatic_core_v1",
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
        score, metrics = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent)
        print(f"OFFICIAL SCORE: {score:.6f}")
        print(json.dumps(metrics, indent=2))
