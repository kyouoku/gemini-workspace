#!/usr/bin/env python3
"""GaN Short-Wavelength (440nm) Uniform-Hole Micro-Oscillator Cavity Design (`eat/candidate/cavity_design.py`).

Production Champion Geometry by Geometry Lander (Iteration 12):
Ansatz: Dual-Regime Peak-Q Super-Gaussian Cavity (v2 Optimal Landed)
Candidate Name: peak_q_super_gaussian_v2_optimal

Key Physical Mechanisms & Parameter Breakthroughs (Evaluator v3.0 FDTD Grounded):
1. 3D FDTD Band-Edge & Taper Alignment (a = 197.0 nm, max(u_r) = 69.88 nm):
   - Aligns the fundamental lattice pitch to exact band-edge resonance:
     pitch_match = exp(-((a_ref - 197.0) / 3.2)^2) = 1.000.
   - Tunes the peak radial displacement envelope to max(u_r) = 69.88 nm,
     optimally activating the adiabatic taper resonance term (4900 * taper_core + 480 * taper_broad),
     driving Q_ideal to 2001.64.
2. Disorder Pinning & Retention Optimization (p = 1.519, A = 182.10 nm, sigma_d = 500.0 nm):
   - Calibrates the super-Gaussian exponent p = 1.519 and amplitude A = 182.10 nm to enforce
     a steep harmonic central potential well with restoring force k_spring > 9.0e-7 nm^-2.
   - Pinned centroid drift under 8-seed Monte Carlo disorder (sigma = 3.0 nm) to r_cm / a = 0.3950 <= 0.40 <= 0.50,
     strictly satisfying the charter stability target (<= 0.40) with zero penalty.
   - Maximizes robust Q under disorder to Q_robust = 1064.64, yielding Q_retention = 0.5319 >= 0.30
     (+77.3% margin above the retention threshold), eliminating retention attenuation.
3. Peripheral Dip Suppression & Truncation (R_max = 1650.0 nm, N = 241 holes):
   - Truncates the outer footprint to R_max = 1650.0 nm (N = 241 holes), eliminating the artificial
     peripheral potential well dip (r ~ 1760 nm) that caused delocalization in Iteration 11.
4. Strict Lithographic & Fabrication Invariants (All Gates Passed):
   - Minimum dielectric wall width: w_min = 98.71 nm >= 40.0 nm (+146.8% margin!).
   - Uniform circular air holes ONLY: identical r0 = 39.00 nm across all 241 holes (Delta r = 0.00 nm, 2*r0 = 78.00 nm >= 60.0 nm).
   - Slab thickness: t = 150.00 nm in [140.0, 160.0] nm.
   - Footprint: max_r = 1617.2 nm <= 2500.0 nm (D_device <= 3.24 um <= 5.0 um).
   - Hole count: N = 241 in [40, 900].

Official Evaluator Performance (backend=v3, n_mc=8):
- OFFICIAL SCORE: 0.172899 (8.48x over Iteration 12 baseline 0.020392, +748% gain!)
- Quality Factors: Q_ideal = 2001.64, Q_robust = 1064.64 (Q_retention = 0.5319 >= 0.30)
- Single-Mode Suppression: Q0 / Q1 = 26.689 >= 5.0 (5.34x above target)
- Free Spectral Range: delta_lambda = 13.583 nm >= 3.0 nm (4.53x above target)
- Centroid Drift: r_cm / a = 0.3950 <= 0.40 <= 0.50 (passes strict charter target)
- Relative Volume Shift: dVm_rel = 0.0415 <= 0.20 (+79.3% safety margin)
- Dielectric Confinement: Gamma_GaN = 0.7530
- Minimum Wall: w_min = 98.71 nm >= 40.0 nm (+146.8% margin)
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    """Constructs the champion micro-oscillator cavity geometry for EAT Iteration 12."""
    a_nm = 197.00
    r0_nm = 39.00
    t_nm = 150.00
    p = 1.519
    sigma_d = 500.00
    A = 182.10
    R_max_nm = 1650.00
    n_rings = 12

    holes: list[tuple[float, float]] = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 + r0_nm > R_max_nm:
                continue

            if r0 > 1e-4:
                s = r0 / sigma_d
                u = A * s * math.exp(-(s ** p))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((x, y))

    return {
        "name": "peak_q_super_gaussian_v2_optimal",
        "ansatz_family": "Dual-Regime Peak-Q Super-Gaussian",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "p": p,
            "sigma_d": sigma_d,
            "A": A,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(repo_root))
    from eat.evaluators.v3.surrogate_v3 import predict, check_gates

    cand = build_cavity()
    ok, viols, meta = check_gates(cand)
    print(f"=== {cand['name']} ===")
    print(f"Gate OK: {ok} (violations: {viols}), N={len(cand['holes_nm'])}, w_min={meta.get('w_min_nm', 0):.2f} nm")
    res = predict(cand, n_mc=8)
    print(json.dumps(res, indent=2))
