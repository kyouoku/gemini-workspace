#!/usr/bin/env python3
"""GaN Short-Wavelength (440nm) Uniform-Hole Micro-Oscillator Cavity Design (`best_ansatz.py`).

Promoted Champion Geometry by Geometry_Lander_Curator (Iteration 16, Evaluator v4):
Ansatz: Bandgap-Centered 5-Hole Axial & 4-Row Transverse Tapered L3 Cavity
Candidate Name: bandgap_tapered_l3_5x4y_v1

Key Physical Mechanisms (Evaluator v4 Grounded — 2.5D PML Maxwell + 3D Green's Function):
1. TE Photonic Bandgap Centering (r0/a = 0.2311, a = 140.00 nm, r0 = 32.35 nm, t = 160.0 nm):
   - Legacy Epoch-3 design (a = 193.65 nm, r0 = 39.28 nm) was blue-detuned by 28.06 nm
     (lambda0 = 411.938 nm) and laterally unbound (Q_lat = 159.1, SCORE = 0.010644).
   - Centering the L3 defect inside the GaN TE photonic bandgap at lambda0 = 440.538 nm
     (detuning = 0.538 nm) raises Q_lat by 112x to 17,866.97.
2. Smooth 5-Hole Axial & 4-Row Transverse Apodization:
   - Removing 3 central holes along Gamma-K breaks C_6v symmetry to C_2v, locking
     Vm = 1.9496 (lambda0/n)^3 in [1.5, 5.0] and lifting dipole degeneracy
     (Q0/Q1 = 12.807 >= 5.0, delta_lambda = 9.651 nm >= 3.0 nm).
   - Extending the axial Gamma-K taper to 5 holes (s1=0.275a, s2=0.105a, s3=0.038a,
     s4=0.014a, s5=0.005a) and refining the 4-row transverse y-taper (dy1=7.2 nm,
     dy2=2.8 nm, dy3=1.2 nm, dy4=0.45 nm) suppresses light-cone radiation (Q_rad = 13,935.63),
     improves sigma=3nm volume stability (dVm_rel = 0.0507 vs 0.0840 in 4-hole Phase 1 best),
     and achieves Q_robust = 3,615.62 (Q_retention = 0.4618 >= 0.30, cm_drift/a = 0.2086 <= 0.50).
3. Fabrication & Trust-Region Compliance (in_domain, ood_distance = 0.0):
   - Uniform circular air holes ONLY: r0 = 32.35 nm (2*r0 = 64.70 nm >= 60.0 nm).
   - Minimum dielectric wall width: w_min = 51.500 nm >= 40.0 nm.
   - Slab thickness t = 160.0 nm in [140.0, 160.0] nm, R_max = 2096.0 nm <= 2500.0 nm, N = 790.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0


def build_cavity(
    a_nm: float = 140.00,
    r0_nm: float = 32.35,
    t_nm: float = 160.0,
    s1_frac: float = 0.275,
    s2_frac: float = 0.105,
    s3_frac: float = 0.038,
    s4_frac: float = 0.014,
    s5_frac: float = 0.005,
    dy1_nm: float = 7.2,
    dy2_nm: float = 2.8,
    dy3_nm: float = 1.2,
    dy4_nm: float = 0.45,
    R_max_nm: float = 2096.0,
) -> dict[str, Any]:
    """Construct the bandgap-centered 5-hole axial & 4-row transverse tapered L3 cavity."""
    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 2

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            if n == 0 and abs(m) <= 1:
                continue

            x, y = x0, y0
            if n == 0:
                if abs(m) == 2:
                    x += math.copysign(s1_frac * a_nm, m)
                elif abs(m) == 3:
                    x += math.copysign(s2_frac * a_nm, m)
                elif abs(m) == 4:
                    x += math.copysign(s3_frac * a_nm, m)
                elif abs(m) == 5:
                    x += math.copysign(s4_frac * a_nm, m)
                elif abs(m) == 6:
                    x += math.copysign(s5_frac * a_nm, m)
            elif abs(n) == 1 and abs(x0) <= 1.6 * a_nm:
                y += math.copysign(dy1_nm, n)
            elif abs(n) == 2 and abs(x0) <= 2.1 * a_nm:
                y += math.copysign(dy2_nm, n)
            elif abs(n) == 3 and abs(x0) <= 2.6 * a_nm:
                y += math.copysign(dy3_nm, n)
            elif abs(n) == 4 and abs(x0) <= 3.1 * a_nm:
                y += math.copysign(dy4_nm, n)

            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "bandgap_tapered_l3_5x4y_v1",
        "ansatz_family": "Bandgap-Centered 5-Hole Axial & 4-Row Transverse Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "s1_frac": s1_frac,
            "s2_frac": s2_frac,
            "s3_frac": s3_frac,
            "s4_frac": s4_frac,
            "s5_frac": s5_frac,
            "dy1_nm": dy1_nm,
            "dy2_nm": dy2_nm,
            "dy3_nm": dy3_nm,
            "dy4_nm": dy4_nm,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


if __name__ == "__main__":
    cand = build_cavity()
    print(f"=== {cand['name']} ===")
    print(f"Holes: N = {cand['params']['n_holes']}, r0 = {cand['hole_radius_nm']} nm, t = {cand['slab_thickness_nm']} nm")
