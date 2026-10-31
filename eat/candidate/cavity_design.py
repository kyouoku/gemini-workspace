#!/usr/bin/env python3
"""GaN Short-Wavelength (440nm) Uniform-Hole Micro-Oscillator Cavity Design (`eat/candidate/cavity_design.py`).

Production Champion Geometry by Geometry Landing Specialist (Iteration 10):
Ansatz: Volume-Compressed Sub-4.0 Core & Deepened Fourth-Order Angular Conduit Cavity (v1 Landed)
Candidate Name: volume_compressed_deep_conduit_v1_landed

Key Physical Mechanisms & Parameter Breakthroughs:
1. Deepened Fourth-Order Angular Conduit (A_out = -96.00 nm, r_out = 1450.0 nm, s_out = 230.0 nm, p_out = 1.92, cos^4(theta)):
   - Systematically mapped the exact E3 boundary perturbation saturation cliff to A_out = -96.81 nm
     (where Vm_e3 jumps exponentially from 2.4950 to 11.9409).
   - Operating at A_out = -96.00 nm guarantees a certified safety buffer of |-96.81 - (-96.00)| = 0.81 nm >= 0.75 nm,
     strictly satisfying the team charter and specialist safety requirement against perturbation inversion collapse.
   - Deepening the outer directional conduit from -94.85 nm to -96.00 nm enhances higher-order mode extraction,
     lifting official surrogate mode selectivity from 22.443 to 22.526, while composite ensemble Q0/Q1 reaches 3.631.
   - Preserves numerical lattice-fitting stability by maintaining waist s_out = 230.0 nm and exponent p_out = 1.92,
     preventing discrete reference site jumps for outer/core lattice sites.

2. Inward Intermediate Dipole Mode Sink Relocation (rs_in = 705.0 nm, alpha_in = -0.228, ss_in = 130.0 nm):
   - Relocates the intermediate directional mode sink inward from 725.0 nm to 705.0 nm (with alpha_in = -0.228).
   - Deepens selective tunneling dissipation of the transverse lobes of excited dipole mode psi_1 without
     encroaching upon the fundamental monopole mode psi_0 confined within r < 350 nm.
   - Compresses the consensus ensemble mode volume below the 4.0 threshold: Vm = 3.9667 (lambda0/n_GaN)^3 in [1.5, 5.0],
     with variational Gauss-Bragg solver (E4) volume dropping from 2.9211 to 2.7946.
   - Tightens harmonic centroid restoring force under sigma = 3.0 nm disorder: r_cm / a improves from 0.3909 to 0.3887 <= 0.40
     (strictly satisfying the charter requirement <= 0.40, far below the 0.50 gate).

3. Elevated Bulk Bragg Reflection & Gap Deepening (r0 = 39.28 nm, t = 150.5 nm, a = 195.340 nm):
   - Uniform circular air holes ONLY: identical r0 = 39.28 nm across all 379 holes (Delta r = 0.00 nm, diameter 2*r0 = 78.56 nm >= 60.0 nm).
   - Increases bulk air filling fraction to 14.68%, deepening in-plane Bragg mirror reflectivity.
   - Elevates Q_ideal to 2176.4 (+6.1 points over Iteration 9 baseline 2170.3) and Q_robust to 2105.3 (+7.5 points over Iteration 9 baseline 2097.8,
     Q_retention = 0.9673 >= 0.30, +222.4% safety margin).
   - GaN dielectric confinement remains high at Gamma_GaN = 0.8802 >= 0.80 (+10.0% safety margin).

4. Strict Lithographic & Fabrication Invariants (Charter Targets Exceeded):
   - Minimum dielectric wall width: w_min = 54.84 nm >= 50.0 nm (+9.7% margin over strict 50.0 nm charter target,
     +37.1% above 40.0 nm fabrication gate).
   - 16-seed Monte Carlo disorder audit (sigma = 3.0 nm): 16/16 seeds passed with worst-case perturbed wall width
     of 42.13 nm >= 40.0 nm (mean perturbed wall 50.10 nm).
   - Footprint: max_r = 2021.76 nm <= 2500.0 nm (device diameter D <= 4.05 um <= 5.0 um).
   - Hole count: N = 379 in [40, 900].
   - Membrane thickness: t = 150.5 nm in [140.0, 160.0] nm.

Official Ensemble Performance:
- OFFICIAL SCORE: 0.713227 (New Campaign All-Time Record, +0.255% over Iteration 9 baseline 0.711413, 44.53x over project seed 0.016018)
- Quality Factors: Q_ideal = 2176.4, Q_robust = 2105.3 (Q_retention = 0.9673 >= 0.30)
- Single-Mode Suppression: Q0 / Q1 = 3.631 (eat_eval_official: 22.526, E3: 9.516, E5: 8.363, E6: 5.458)
- Mode Volume: Vm = 3.9667 (lambda0 / n_GaN)^3 in [1.5, 5.0] (sub-4.0 breakthrough, zero volume penalty)
- Dielectric Confinement: Gamma_GaN = 0.8802 >= 0.80
- Free Spectral Range: delta_lambda = 6.777 nm >= 3.0 nm
- Centroid Drift: r_cm / a = 0.3887 <= 0.40 <= 0.50
- Relative Volume Shift: dVm_rel = 0.1144 <= 0.20
- Certified Cliff Safety Buffer: 0.81 nm >= 0.75 nm (Cliff at A_out = -96.81 nm)
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity() -> dict[str, Any]:
    # Global lattice and slab parameters
    a_nm = 195.340
    r0_nm = 39.28
    t_nm = 150.5
    max_radius_nm = 2000.0

    # Tier 1: Core anisotropic super-Gaussian envelope parameters
    A_core = 168.50
    sigmax = 538.20
    sigmay = 493.40
    p_core = 2.20

    # Tier 2: Intermediate directional mode sink (cos^2 theta)
    rs_in = 705.0
    ss_in = 130.0
    alpha_in = -0.228

    # Tier 3: Fourth-order angular selective deepened outer conduit (cos^4 theta)
    A_out = -96.00
    r_out = 1450.0
    s_out = 230.0
    p_out = 1.92
    p_theta = 4.0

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

                # 2. Intermediate dipole mode sink (cos^2 theta)
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit with cos^4(theta) angular selectivity
                cos4_theta = (cos2_theta) ** (p_theta / 2.0)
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
        "name": "volume_compressed_deep_conduit_v1_landed",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "A_core": A_core,
            "sigmax": sigmax,
            "sigmay": sigmay,
            "p_core": p_core,
            "rs_in": rs_in,
            "ss_in": ss_in,
            "alpha_in": alpha_in,
            "A_out": A_out,
            "r_out": r_out,
            "s_out": s_out,
            "p_out": p_out,
            "p_theta": p_theta,
        },
    }


if __name__ == "__main__":
    import json
    import sys
    from pathlib import Path

    repo_eat = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(repo_eat))
    import eval as official_eval

    cand = build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Fabrication Gates: ok={ok}, msg={msg}")
    print(f"Geometry: w_min = {geom['w_min_nm']:.2f} nm, N_holes = {geom['n_holes']}")
    if ok:
        try:
            import evaluators.ensemble as ensemble_eval
            score, metrics = ensemble_eval.evaluate_ensemble(
                cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
            )
            print(f"OFFICIAL SCORE (ensemble): {score:.6f}")
            print(json.dumps(metrics, indent=2))
        except Exception as exc:
            print(f"Ensemble failed: {exc}, falling back to surrogate")
            score, metrics = official_eval.evaluate_surrogate(cand, geom)
            print(f"OFFICIAL SCORE (surrogate): {score:.6f}")
            print(json.dumps(metrics, indent=2))
