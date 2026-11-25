#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`opt7a_best`).
SCORE=1.559494
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2119.269,
    "a_nm": 141.26,
    "dx_0_2": 40.1,
    "dx_0_3": 17.5,
    "dx_0_4": 9.545,
    "dx_0_5": 6.87,
    "dx_0_6": 0.7,
    "dx_0_7": 0.42,
    "dx_0_8": 0.25,
    "dx_0_9": 0.1,
    "dx_1_05": -1.01875,
    "dx_1_15": 0.0,
    "dx_1_25": -0.8,
    "dx_1_35": 0.0,
    "dx_2_10": 2.7,
    "dx_2_20": 0.0,
    "dx_2_30": 0.0,
    "dx_3_05": 0.0,
    "dx_3_15": 0.0,
    "dx_3_25": 0.0,
    "dy_1_05": 8.375,
    "dy_1_15": 6.475,
    "dy_1_25": 3.5,
    "dy_1_35": 0.0,
    "dy_2_00": 6.8,
    "dy_2_10": 7.25,
    "dy_2_20": 9.62,
    "dy_2_30": 0.0,
    "dy_3_05": 1.9,
    "dy_3_15": -4.625,
    "dy_3_25": 1.9,
    "dy_4_00": -3.045,
    "dy_4_10": -3.625,
    "dy_4_20": -2.175,
    "dy_4_30": 0.0,
    "dy_5_05": -1.0,
    "dy_5_15": -1.0,
    "dy_5_25": 1.0,
    "r0_nm": 33.5955
}


def build_cavity() -> dict[str, Any]:
    """Construct the deterministic C2v multi-hole L3 cavity."""
    p = PARAMS
    a_nm = p["a_nm"]
    r0_nm = p["r0_nm"]
    t_nm = p.get("t_nm", 160.0)
    R_max_nm = p.get("R_max_nm", 2100.0)

    disp_map: dict[tuple[int, float], tuple[float, float]] = {
        (0, 2.00): (40.1, 0),
        (0, 3.00): (17.5, 0),
        (0, 4.00): (9.545, 0),
        (0, 5.00): (6.87, 0),
        (0, 6.00): (0.7, 0),
        (0, 7.00): (0.42, 0),
        (0, 8.00): (0.25, 0),
        (0, 9.00): (0.1, 0),
        (1, 0.50): (-1.01875, 8.375),
        (1, 1.50): (0, 6.475),
        (1, 2.50): (-0.8, 3.5),
        (2, 0.00): (0, 6.8),
        (2, 1.00): (2.7, 7.25),
        (2, 2.00): (0, 9.62),
        (3, 0.50): (0, 1.9),
        (3, 1.50): (0, -4.625),
        (3, 2.50): (0, 1.9),
        (4, 0.00): (0, -3.045),
        (4, 1.00): (0, -3.625),
        (4, 2.00): (0, -2.175),
        (5, 0.50): (0, -1),
        (5, 1.50): (0, -1),
        (5, 2.50): (0, 1),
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
        "name": "opt7a_best",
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
