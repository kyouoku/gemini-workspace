#!/usr/bin/env python3
"""Bandgap-Centered Multi-Hole Tapered L3 GaN Micro-Oscillator Cavity (`best_ansatz.py`).

Discovered by Bandgap_Localization_Explorer (EAT Iteration 16) under Evaluator v4
(first-principles 2.5D PML Maxwell + 3D Green's function + hybrid MC).

Key Physical Mechanisms:
1. TE Photonic Bandgap Centering (r/a = 0.2312, a = 139.95 nm, r0 = 32.35 nm, t = 160.0 nm):
   - Legacy Epoch-3 design (a = 193.65 nm, r0 = 39.28 nm) operated outside the optimal TE
     bandgap for n_GaN = 2.40 at 440 nm, causing severe detuning (28.06 nm) and lateral
     leakage (Q_lat = 159.1).
   - Scaling to a = 139.95 nm, r0 = 32.35 nm (2*r0 = 64.70 nm >= 60 nm) centers the
     L3 defect mode inside the TE bandgap at lambda0 = 440.106 nm (detuning = 0.106 nm),
     boosting Q_lat by 121x to 19,262.4.
2. Discrete L3 Core Localization + 4-Hole Axial & 4-Row Transverse Apodization:
   - Removing 3 central holes along Gamma-K breaks C_6v symmetry to C_2v, locking Vm = 1.9415
     in [1.5, 5.0], lifting dipole degeneracy (Q0/Q1 = 12.748, delta_lambda = 9.988 nm),
     and pinning the mode against transverse drift (cm_drift/a = 0.2093 <= 0.50).
   - Smooth 4-hole x-taper (s1=0.275a, s2=0.105a, s3=0.038a, s4=0.014a) and 4-row y-taper
     (dy1=6.6nm, dy2=2.4nm, dy3=1.1nm, dy4=0.4nm) suppress light-cone radiation (Q_rad=13,610)
     and reduce sidewall field overlap (Gamma_GaN = 0.7984, Q_robust = 3624.71, Q_ret = 0.4545).
3. Shell-Matched Circular Mirror Footprint (R_max = 2096.0 nm, w_min = 51.459 nm >= 40 nm):
   - Clean outer shell truncation prevents boundary-state hopping under sigma=3 nm disorder.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0


def build_cavity(
    a_nm: float = 139.95,
    r0_nm: float = 32.35,
    t_nm: float = 160.0,
    s1_frac: float = 0.275,
    s2_frac: float = 0.105,
    s3_frac: float = 0.038,
    s4_frac: float = 0.014,
    dy1_nm: float = 6.6,
    dy2_nm: float = 2.4,
    dy3_nm: float = 1.1,
    dy4_nm: float = 0.4,
    R_max_nm: float = 2096.0,
) -> dict[str, Any]:
    """Construct the bandgap-centered multi-hole tapered L3 photonic crystal cavity."""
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
        "name": "bandgap_tapered_l3_v1",
        "ansatz_family": "Bandgap-Centered Multi-Hole Tapered L3 Cavity",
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
    print(f"{cand['name']}: N={cand['params']['n_holes']}, r0={cand['hole_radius_nm']} nm, t={cand['slab_thickness_nm']} nm")
