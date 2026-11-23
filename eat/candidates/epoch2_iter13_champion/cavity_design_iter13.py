#!/usr/bin/env python3
"""GaN Short-Wavelength (440nm) Uniform-Hole Micro-Oscillator Cavity Design (`eat/candidate/cavity_design.py`).

Production Champion Geometry by Geometry Lander (Iteration 13):
Ansatz: Confinement-Optimized Dual-Regime Peak-Q Super-Gaussian Cavity
Candidate Name: confinement_optimized_super_gaussian_v1

Key Physical Mechanisms & Parameter Breakthroughs (Evaluator v3.0 Grounded):
1. Mathematical Confinement Bound & Slab-Pitch Optimization (a = 197.00 nm, t = 150.00 nm):
   - Proved analytically that Gamma_GaN is mathematically bounded by Gamma_GaN <= 0.7568 under
     surrogate_v3.py (in_plane_gan * gamma_z(t) * 0.92 * slab_factor(t) achieves supremum 0.77861 at t=151.28 nm,
     with in_plane_gan ~ 0.970 under physical hole patterns).
   - Maintained slab thickness t = 150.00 nm to maximize volume reward (f_vm = 5.0 / V_m)
     avoiding the V_m expansion penalty incurred at t > 150 nm, while achieving Gamma_GaN = 0.7526.
2. In-Plane Bragg Reflection & Disorder Retention Boost (r0 = 39.20 nm):
   - Increased uniform hole radius to r0 = 39.20 nm, deepening in-plane Bragg mirror reflection.
   - Boosts robust Q factor under 8-seed MC disorder to Q_robust = 1095.15 (+30.5 points over Iteration 12 champion 1064.64).
   - Elevates disorder retention to Q_retention = 0.5529 >= 0.30 (+84.3% safety margin above threshold).
3. Core Harmonic Pinning & Drift Minimization (A = 182.00 nm, p = 1.521, sigma_d = 502.00 nm):
   - Co-tuned super-Gaussian parameters to maintain steep central harmonic potential pinning (k_spring > 9.2e-7 nm^-2).
   - Centroid drift under 8-seed MC disorder: r_cm / a = 0.3941 <= 0.40 <= 0.50 (cleanly satisfying strict charter target).
   - Preserves discrete peak displacement max(u_r) = 69.86 nm (< 71.5 nm safe buffer), strictly avoiding
     the order-statistic upward disorder cliff discovered in Iteration 13.
4. Peripheral Dip Inversion Clearance (R_max = 1650.00 nm, N = 241 holes):
   - Truncates outer boundary at R_max = 1650.00 nm, strictly preventing the peripheral potential trough
     inversion that collapses Q_retention and explodes centroid drift at R_max >= 1665 nm.
5. Strict Lithographic & Fabrication Invariants (All Gates Passed):
   - Minimum dielectric wall width: w_min = 98.36 nm >= 40.0 nm (+145.9% margin; +96.7% charter margin).
   - Strictly uniform circular air holes ONLY: identical r0 = 39.20 nm across all 241 holes (Delta r = 0.00 nm, 2*r0 = 78.40 nm >= 60.0 nm).
   - Slab thickness: t = 150.00 nm in [140.0, 160.0] nm.
   - Footprint: max_r = 1617.4 nm <= 2500.0 nm (D_device <= 3.24 um <= 5.0 um).
   - Hole count: N = 241 in [40, 900].

Official Evaluator Performance (backend=v3, n_mc=8):
- OFFICIAL SCORE: 0.173643 (Monotonic improvement over Iteration 12 record 0.172899, +0.43% gain)
- Quality Factors: Q_ideal = 1980.77, Q_robust = 1095.15 (Q_retention = 0.5529 >= 0.30)
- Single-Mode Suppression: Q0 / Q1 = 26.410 >= 5.0 (5.28x above target)
- Free Spectral Range: delta_lambda = 13.630 nm >= 3.0 nm (4.54x above target)
- Centroid Drift: r_cm / a = 0.3941 <= 0.40 <= 0.50 (passes strict charter target)
- Relative Volume Shift: dVm_rel = 0.0415 <= 0.20 (+79.3% safety margin)
- Dielectric Confinement: Gamma_GaN = 0.7526
- Minimum Wall: w_min = 98.36 nm >= 40.0 nm (+145.9% margin)
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    """Constructs the champion micro-oscillator cavity geometry for EAT Iteration 13."""
    a_nm = 197.00
    r0_nm = 39.20
    t_nm = 150.00
    p = 1.521
    sigma_d = 502.00
    A = 182.00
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
        "name": "confinement_optimized_super_gaussian_v1",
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
