#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`c2v_scaled_n7_l3_v1`).

Promoted by Bandgap_Qlat_Scaling_Explorer (EAT Iteration 18, Evaluator v4).
Co-scaled deeper-bandgap C2v L3 (r0/a=0.23574, a=140.81 nm, r0=33.195 nm, R_max=2112.224 nm)
with 8-hole axial Gamma-K taper (dx_0_2..9) and smooth n=5..7 outer transition-shell impedance matching.
SCORE=1.584193, Q_ideal=9709.3 (Q_rad=28464.5, Q_lat=14735.6),
Q_robust=4171.1 (Q_ret=0.4296), Gamma_GaN=0.8070, dl=12.032 nm.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2112.224,
    "a_nm": 140.81,
    "dx_0_2": 41.98794,
    "dx_0_3": 16.57239,
    "dx_0_4": 9.74151,
    "dx_0_5": 8.35449,
    "dx_0_6": 0.70315,
    "dx_0_7": 0.67189,
    "dx_0_8": 0.25112,
    "dx_0_9": 0.10045,
    "dx_1_05": -0.62153,
    "dx_1_15": 0.0,
    "dx_1_25": -1.43388,
    "dx_1_35": 0.0,
    "dx_2_10": 3.11214,
    "dx_2_20": 0.0,
    "dx_2_30": 0.0,
    "dx_3_05": 0.0,
    "dx_3_15": 0.0,
    "dx_3_25": 0.0,
    "dy_1_05": 8.21108,
    "dy_1_15": 5.89894,
    "dy_1_25": 8.63552,
    "dy_1_35": 0.0,
    "dy_2_00": 5.02428,
    "dy_2_10": 5.6263,
    "dy_2_20": 7.85561,
    "dy_2_30": 5.52473,
    "dy_3_05": 0.8054,
    "dy_3_15": -8.59047,
    "dy_3_25": 1.10674,
    "dy_4_00": -3.86416,
    "dy_4_10": -5.22023,
    "dy_4_20": -4.26776,
    "dy_4_30": -0.25112,
    "dy_5_05": -2.00674,
    "dy_5_15": -2.50899,
    "dy_5_25": -1.00674,
    "dy_5_35": -0.50225,
    "dy_6_00": -0.80315,
    "dy_6_10": -1.60405,
    "dy_6_20": -0.70315,
    "dy_7_05": -0.4,
    "dy_7_15": -0.5,
    "dy_7_25": -0.4,
    "r0_nm": 33.195
}


def build_cavity() -> dict[str, Any]:
    """Construct the deterministic C2v multi-hole L3 cavity."""
    p = PARAMS
    a_nm = p["a_nm"]
    r0_nm = p["r0_nm"]
    t_nm = p.get("t_nm", 160.0)
    R_max_nm = p.get("R_max_nm", 2100.0)

    disp_map: dict[tuple[int, float], tuple[float, float]] = {
        (0, 2.00): (41.98794, 0),
        (0, 3.00): (16.57239, 0),
        (0, 4.00): (9.74151, 0),
        (0, 5.00): (8.35449, 0),
        (0, 6.00): (0.70315, 0),
        (0, 7.00): (0.67189, 0),
        (0, 8.00): (0.25112, 0),
        (0, 9.00): (0.10045, 0),
        (1, 0.50): (-0.62153, 8.21108),
        (1, 1.50): (0, 5.89894),
        (1, 2.50): (-1.43388, 8.63552),
        (2, 0.00): (0, 5.02428),
        (2, 1.00): (3.11214, 5.6263),
        (2, 2.00): (0, 7.85561),
        (2, 3.00): (0, 5.52473),
        (3, 0.50): (0, 0.8054),
        (3, 1.50): (0, -8.59047),
        (3, 2.50): (0, 1.10674),
        (4, 0.00): (0, -3.86416),
        (4, 1.00): (0, -5.22023),
        (4, 2.00): (0, -4.26776),
        (4, 3.00): (0, -0.25112),
        (5, 0.50): (0, -2.00674),
        (5, 1.50): (0, -2.50899),
        (5, 2.50): (0, -1.00674),
        (5, 3.50): (0, -0.50225),
        (6, 0.00): (0, -0.80315),
        (6, 1.00): (0, -1.60405),
        (6, 2.00): (0, -0.70315),
        (7, 0.50): (0, -0.4),
        (7, 1.50): (0, -0.5),
        (7, 2.50): (0, -0.4),
    }

    outer_dr_amp = p.get("outer_dr_amp", 0.0)
    outer_dr_r0 = p.get("outer_dr_r0", 1400.0)
    outer_dr_w = p.get("outer_dr_w", 300.0)
    row5_scale = p.get("row5_scale", 0.0)
    row6_scale = p.get("row6_scale", 0.0)
    dy_outer_n_amp = p.get("dy_outer_n_amp", 0.0)
    dy_outer_n_r0 = p.get("dy_outer_n_r0", 1500.0)
    dy_outer_n_w = p.get("dy_outer_n_w", 250.0)
    chirp_amp = p.get("chirp_amp", 0.0)
    chirp_r_start = p.get("chirp_r_start", 1200.0)

    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 3

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            if n == 0 and abs(m) <= 1:
                continue
            an = abs(n)
            ax_a = round(abs(x0) / a_nm, 2)
            key = (an, ax_a)
            dx_mag, dy_mag = disp_map.get(key, (0.0, 0.0))

            if an == 5 and key not in disp_map and row5_scale != 0.0:
                dy_mag += row5_scale * (p.get("dy_4_00", 0.0) * math.exp(-((ax_a / 2.2) ** 2)))
            if an == 6 and key not in disp_map and row6_scale != 0.0:
                dy_mag += row6_scale * (p.get("dy_4_00", 0.0) * math.exp(-((ax_a / 2.2) ** 2)))

            sx = 0.0 if abs(x0) < 1e-9 else (1.0 if x0 > 0 else -1.0)
            sy = 0.0 if n == 0 else (1.0 if n > 0 else -1.0)
            x = x0 + sx * dx_mag
            y = y0 + sy * dy_mag

            r0_dist = math.hypot(x0, y0)
            if outer_dr_amp != 0.0 and r0_dist > 1e-6 and an >= 5:
                prof = math.exp(-0.5 * ((r0_dist - outer_dr_r0) / outer_dr_w) ** 2)
                x += outer_dr_amp * prof * (x0 / r0_dist)
                y += outer_dr_amp * prof * (y0 / r0_dist)

            if dy_outer_n_amp != 0.0 and an >= 5:
                prof = math.exp(-0.5 * ((r0_dist - dy_outer_n_r0) / dy_outer_n_w) ** 2)
                y += sy * dy_outer_n_amp * prof

            if chirp_amp != 0.0 and r0_dist > chirp_r_start:
                u = (r0_dist - chirp_r_start) / max(1.0, (R_max_nm - chirp_r_start))
                dr = chirp_amp * (u ** 2)
                x += dr * (x0 / r0_dist)
                y += dr * (y0 / r0_dist)

            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "c2v_scaled_n7_l3_v1",
        "ansatz_family": "C2v Multi-Hole Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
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
    print(f"{cand['name']}: N={len(holes)}, 2r0={2*r0:.3f}, w_min={w_min:.3f}, max_r={max_r:.3f}")
