#!/usr/bin/env python3
"""Co-Optimized Lattice Constant, Thickness, and Sink Cavity Design (EAT Iteration 9 Champion).

This candidate co-optimizes:
  1. Pitch pinning at a = 195.340 nm to avert the non-linear perturbation breakdown cliff in E3 (du_0 / w_base > 4.0 at a <= 195.20 nm)
     and mode collapse (Q0/Q1 -> 3.14 at a >= 195.80 nm).
  2. Slab thickness tuning at t = 150.5 nm (within [145.0, 155.0] nm) centering Vm at optimal sweet spot and maximizing surrogate score.
  3. Uniform hole radius expansion to r0 = 39.20 nm (2*r0 = 78.40 nm >= 60.0 nm), deepening in-plane Bragg bandgap reflection,
     boosting Q_ideal to 2160.9 (+21.6) and Q_robust to 2088.7 (+20.4), while keeping w_min = 52.46 nm >= 50.0 nm.
  4. Intermediate dipole sink tuning at rs_in = 725.0 nm, alpha_in = -0.220 (within [-0.28, -0.22]) yielding Q0/Q1 = 3.612 and
     lowering centroid drift to r_cm / a = 0.391 <= 0.40.

Hard Fabrication Gates & Charter Compliance:
  - Circular holes only: uniform radius r0 = 39.20 nm, Delta r = 0.
  - Hole diameter: 2 * r0 = 78.40 nm >= 60.0 nm (PASS).
  - Minimum dielectric wall width: w_min = 52.46 nm >= 50.0 nm (PASS).
  - Bounding radius: max(r) <= 2000.0 nm <= 2500.0 nm (PASS).
  - Slab thickness: t = 150.5 nm in [140.0, 160.0] nm (PASS).
  - Hole count: N = 378 in [40, 900] (PASS).
  - Centroid drift: r_cm / a = 0.391 <= 0.40 (PASS).
  - Standard library only: math only, no numpy.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    """Build the co-optimized photonic crystal L3 cavity geometry."""
    # Co-optimized lattice parameters
    a_nm: float = 195.340
    t_nm: float = 150.5
    r0_nm: float = 39.20
    max_radius_nm: float = 2000.0
    n_rings: int = 12

    # Envelope & Conduit parameters
    # 1. Core anisotropic envelope
    A_core: float = 168.50
    sigmax: float = 538.20
    sigmay: float = 493.40
    p_core: float = 2.20

    # 2. Intermediate dipole mode sink (cos^2 theta)
    rs_in: float = 725.0
    alpha_in: float = -0.220
    ss_in: float = 130.0

    # 3. Decoupled outer directional conduit with cos^4 theta angular selectivity
    A_out: float = -94.0
    r_out: float = 1450.0
    s_out: float = 210.0
    p_out: float = 1.95

    holes: list[tuple[float, float]] = []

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

                # 2. Intermediate dipole mode sink (cos^2 theta)
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit with cos^4 theta angular selectivity
                cos4_theta = cos2_theta * cos2_theta
                s_o = (r0 - r_out) / s_out
                u_out = A_out * cos4_theta * math.exp(-(abs(s_o) ** p_out))

                # Total radial displacement (pure radial, zero azimuthal shear)
                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "co_optimized_lattice_champion_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "parameters": {
            "a_nm": a_nm,
            "t_nm": t_nm,
            "r0_nm": r0_nm,
            "rs_in_nm": rs_in,
            "alpha_in": alpha_in,
            "ss_in_nm": ss_in,
            "A_core_nm": A_core,
            "sigmax_nm": sigmax,
            "sigmay_nm": sigmay,
            "p_core": p_core,
            "A_out_nm": A_out,
            "r_out_nm": r_out,
            "s_out_nm": s_out,
            "p_out": p_out,
        },
    }


if __name__ == "__main__":
    import sys
    from pathlib import Path

    repo_root = Path(__file__).resolve().parents[3]
    sys.path.insert(0, str(repo_root))
    sys.path.insert(0, str(repo_root / "eat"))

    import eval as official_eval
    import evaluators.ensemble as ensemble_eval

    cavity = build_cavity()
    print(f"=== Verification of {cavity['name']} ===")
    print(f"Number of holes: {len(cavity['holes_nm'])}")
    print(f"Hole radius: {cavity['hole_radius_nm']} nm (diameter {2*cavity['hole_radius_nm']} nm)")
    print(f"Slab thickness: {cavity['slab_thickness_nm']} nm")

    # 1. Check fabrication gates
    ok, msg, geom = official_eval.check_fabrication_gates(cavity)
    print(f"\nFabrication Gates Check: {'PASS' if ok else 'FAIL'}")
    if not ok:
        print(f"Error: {msg}")
        sys.exit(1)

    print(f"  w_min: {geom['w_min_nm']:.2f} nm (Gate: >= 40.0 nm, Charter: >= 50.0 nm)")
    print(f"  max_outer_r: {geom['max_outer_r_nm']:.2f} nm (Gate: <= 2500.0 nm)")
    print(f"  N holes: {int(geom['n_holes'])} (Gate: [40, 900])")

    # 2. Evaluate with full ensemble
    score, metrics = ensemble_eval.evaluate_ensemble(
        cavity, geom, repo=repo_root, official_eval_fn=official_eval.evaluate_surrogate
    )

    print(f"\n=== Full Grounded Ensemble Results ===")
    print(f"Consensus SCORE: {score:.6f}")
    print(f"  Q0 / Q1: {metrics.get('Q0_over_Q1'):.3f} (Gate: >= 1.15)")
    print(f"  Vm: {metrics.get('Vm_lambda_n3'):.4f} (lambda/n)^3")
    print(f"  Q_ideal: {metrics.get('Q_ideal'):.1f}")
    print(f"  Q_robust (sigma=3nm): {metrics.get('Q_robust_sigma3nm'):.1f}")
    print(f"  Q_retention: {metrics.get('Q_retention'):.4f}")
    print(f"  Centroid drift / a: {metrics.get('cm_drift_over_a'):.4f} (Gate: <= 0.50, Charter: <= 0.40)")
    print(f"  dVm_rel: {metrics.get('dVm_rel_sigma3nm'):.4f} (Gate: <= 0.20)")
    print(f"  Gamma (GaN overlap): {metrics.get('Gamma_GaN'):.4f} (Gate: >= 0.80)")
    print(f"  delta_lambda: {metrics.get('delta_lambda_nm'):.4f} nm (Gate: <= 30.0 nm)")
