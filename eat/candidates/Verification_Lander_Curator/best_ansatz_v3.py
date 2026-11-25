#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity Design (`c2v_multi_hole_6ax_l3_v1`)."""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2100.0,
    "a_nm": 140.12,
    "dx_0_2": 41.8,
    "dx_0_3": 16.1,
    "dx_0_4": 10.345,
    "dx_0_5": 7.67,
    "dx_0_6": 0.7,
    "dx_0_7": 0.42,
    "dx_1_05": -0.61875,
    "dx_1_15": 0.0,
    "dx_1_25": -1.975,
    "dx_1_35": 0.0,
    "dx_2_10": 2.7,
    "dx_2_20": 0.0,
    "dx_2_30": 0.0,
    "dx_3_05": 0.0,
    "dx_3_15": 0.0,
    "dx_3_25": 0.0,
    "dy_1_05": 8.025,
    "dy_1_15": 5.325,
    "dy_1_25": 7.9,
    "dy_1_35": 0.0,
    "dy_2_00": 5.4,
    "dy_2_10": 6.12,
    "dy_2_20": 7.92,
    "dy_2_30": 5.5,
    "dy_3_05": 1.2,
    "dy_3_15": -8.6,
    "dy_3_25": 1.5,
    "dy_4_00": -2.8,
    "dy_4_10": -4.5,
    "dy_4_20": -3.6,
    "dy_4_30": 0.1,
    "r0_nm": 32.63
}


def build_cavity() -> dict[str, Any]:
    """Construct the cliff-buffered 6-axial-hole C2v multi-hole tapered L3 cavity."""
    p = PARAMS
    a_nm = p["a_nm"]
    r0_nm = p["r0_nm"]
    t_nm = 160.0
    R_max_nm = p.get("R_max_nm", 2100.0)

    disp_map: dict[tuple[int, float], tuple[float, float]] = {
        (0, 2.00): (p["dx_0_2"], 0.0),
        (0, 3.00): (p["dx_0_3"], 0.0),
        (0, 4.00): (p["dx_0_4"], 0.0),
        (0, 5.00): (p["dx_0_5"], 0.0),
        (0, 6.00): (p["dx_0_6"], 0.0),
        (0, 7.00): (p.get("dx_0_7", 0.0), 0.0),
        (1, 0.50): (p["dx_1_05"], p["dy_1_05"]),
        (1, 1.50): (p["dx_1_15"], p["dy_1_15"]),
        (1, 2.50): (p["dx_1_25"], p["dy_1_25"]),
        (1, 3.50): (p["dx_1_35"], p["dy_1_35"]),
        (2, 0.00): (0.0, p["dy_2_00"]),
        (2, 1.00): (p["dx_2_10"], p["dy_2_10"]),
        (2, 2.00): (p["dx_2_20"], p["dy_2_20"]),
        (2, 3.00): (p["dx_2_30"], p["dy_2_30"]),
        (3, 0.50): (p["dx_3_05"], p["dy_3_05"]),
        (3, 1.50): (p["dx_3_15"], p["dy_3_15"]),
        (3, 2.50): (p["dx_3_25"], p["dy_3_25"]),
        (4, 0.00): (0.0, p["dy_4_00"]),
        (4, 1.00): (0.0, p["dy_4_10"]),
        (4, 2.00): (0.0, p["dy_4_20"]),
        (4, 3.00): (0.0, p["dy_4_30"]),
    }

    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 2

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            if n == 0 and abs(m) <= 1:
                continue
            key = (abs(n), round(abs(x0) / a_nm, 2))
            dx_mag, dy_mag = disp_map.get(key, (0.0, 0.0))
            sx = 0.0 if abs(x0) < 1e-9 else (1.0 if x0 > 0 else -1.0)
            sy = 0.0 if n == 0 else (1.0 if n > 0 else -1.0)
            x = x0 + sx * dx_mag
            y = y0 + sy * dy_mag
            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "c2v_multi_hole_6ax_l3_v1",
        "ansatz_family": "C2v Multi-Hole Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }
