#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator (`best_ansatz.py`).

High_Q_Robust_Architect Best Verified Ansatz (Iteration 17, Evaluator v4):
Ansatz Family: Windowed Exponential Bloch-Tail Apodized L3-L5 Hybrid Cavity
Candidate Name: windowed_exp_bloch_l3_v1

Key Physical Mechanisms (Evaluator v4 Grounded — 2.5D PML Maxwell + 3D Green's Function):
1. Windowed Exponential Bloch-Tail Transverse Envelope (`L_x = 665 nm`, `X_cut = 1230 nm`):
   - Replaces hard 4-row box truncation with a smooth exponential Bloch-tail decay
     exp(-|x0| / L_x) * exp(-(x0 / X_cut)^4) across 5 transverse rows (|n| = 1..5).
   - Matching the exponential evanescent tail inside the core gently expands the mode
     volume (Vm = 2.07 (lambda0/n)^3 vs. 1.950 in Iter 16 champion) while the quartic
     super-Gaussian outer cutoff suppresses peripheral cladding mode traps, lifting
     Q_retention (0.4618 -> 0.472), cutting centroid drift (0.2086 -> 0.195), and
     widening FSR delta_lambda (9.651 nm -> 10.52 nm).
2. Continuous 6-Hole Axial Taper (`s1 = 0.318a .. s6 = 0.003a`):
   - Bridges the L3 defect smoothly toward a gentle L3-L5 hybrid axial well without
     activating the second longitudinal mode (Q0/Q1 = 12.37 >= 5.0).
3. TE Bandgap & Dielectric Confinement Alignment (`a = 140.20 nm`, `r0 = 32.525 nm`, `t = 160.0 nm`):
   - Achieves Gamma_GaN = 0.8001 >= 0.8000, in_domain trust-region status (ood = 0.0),
     and full lithographic compliance (2*r0 = 65.05 nm >= 60 nm, w_min = 50.5 nm >= 40 nm,
     N = 790, max_r = 2097.7 nm <= 2500 nm).
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0


def build_cavity(
    a_nm: float = 140.20,
    r0_nm: float = 32.525,
    t_nm: float = 160.0,
    s_taper: tuple[float, ...] = (0.318, 0.142, 0.059, 0.024, 0.009, 0.003),
    dy_rows_nm: tuple[float, ...] = (8.00, 3.30, 1.38, 0.54, 0.19),
    L_x_nm: float = 665.0,
    X_cut_nm: float = 1230.0,
    R_max_nm: float = 2099.2,
) -> dict[str, Any]:
    """Construct the windowed exponential Bloch-tail apodized L3 cavity."""
    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 3

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        an = abs(n)
        sgn_n = 1.0 if n > 0 else (-1.0 if n < 0 else 0.0)
        for m in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            if n == 0 and abs(m) <= 1:
                continue

            x, y = x0, y0
            if n == 0:
                idx = abs(m) - 2
                if 0 <= idx < len(s_taper):
                    x += math.copysign(s_taper[idx] * a_nm, m)
            elif 1 <= an <= len(dy_rows_nm):
                env = math.exp(-abs(x0) / L_x_nm) * math.exp(-((x0 / X_cut_nm) ** 4))
                y += sgn_n * dy_rows_nm[an - 1] * env

            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "windowed_exp_bloch_l3_v1",
        "ansatz_family": "Windowed_Exponential_BlochTail_L3",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "s_taper": list(s_taper),
            "dy_rows_nm": list(dy_rows_nm),
            "L_x_nm": L_x_nm,
            "X_cut_nm": X_cut_nm,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


if __name__ == "__main__":
    cand = build_cavity()
    holes = cand["holes_nm"]
    r0 = cand["hole_radius_nm"]
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(len(holes))
        for j in range(i + 1, len(holes))
    )
    max_r = max(math.hypot(x, y) + r0 for x, y in holes)
    print(f"=== {cand['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.3f}nm, w_min={w_min:.3f}nm, "
        f"max_r={max_r:.3f}nm, t={cand['slab_thickness_nm']:.1f}nm"
    )
