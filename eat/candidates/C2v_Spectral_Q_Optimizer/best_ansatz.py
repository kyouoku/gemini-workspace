#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`corridor_widened_c2v_n7_l3_v2`).

Corridor-Widened Multi-Shell C2v Spectral & Q Optimizer Champion (EAT Iteration 20, Evaluator v4).
Jointly optimizes n=0..7 core, barrier, and outer transition-shell orbits together with
window-centered pitch/radius (a_nm=141.28, r0_nm=33.53) and symmetric N=790
shell-gap cutoff R_max_nm=2119.4987 nm.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2119.4987,
    "a_nm": 141.28,
    "dx_0_2": 43.20542,
    "dx_0_3": 18.02546,
    "dx_0_4": 7.62375,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -1.02015,
    "dx_1_25": -1.16879,
    "dx_2_10": 3.27067,
    "dx_3_05": 0.49089,
    "dy_1_05": 10.43727,
    "dy_1_15": 6.74029,
    "dy_1_25": 9.25737,
    "dy_1_35": 0.34131,
    "dy_2_00": 5.66273,
    "dy_2_10": 2.88,
    "dy_2_20": 3.97935,
    "dy_2_30": 3.82822,
    "dy_2_40": 2.19196,
    "dy_3_05": -0.2883,
    "dy_3_15": -13.15886,
    "dy_3_25": 0.12926,
    "dy_3_35": -4.05869,
    "dy_4_00": -2.07536,
    "dy_4_10": -6.9808,
    "dy_4_20": -2.76426,
    "dy_4_30": 0.3,
    "dy_4_40": 0.5,
    "dy_5_05": -5.4808,
    "dy_5_15": -3.4647,
    "dy_5_25": -2.69424,
    "dy_5_35": -0.5,
    "dy_6_00": -1.9808,
    "dy_6_10": -1.7,
    "dy_6_20": -1.2,
    "dy_6_30": -1.0,
    "dy_7_05": -0.7,
    "dy_7_15": -1.4,
    "dy_7_25": -0.7,
    "r0_nm": 33.53,
    "t_nm": 160.0
}


def _build_disp_map(p: dict[str, float]) -> dict[tuple[int, float], tuple[float, float]]:
    orbits: dict[tuple[int, float], list[float]] = {}
    for k, v in p.items():
        if not (k.startswith("dx_") or k.startswith("dy_")):
            continue
        parts = k.split("_")
        if len(parts) != 3:
            continue
        axis, n_str, x_str = parts
        n_abs = int(n_str)
        x_oa = float(int(x_str)) if n_abs == 0 else int(x_str) / 10.0
        key = (n_abs, round(x_oa, 2))
        if key not in orbits:
            orbits[key] = [0.0, 0.0]
        if axis == "dx":
            orbits[key][0] = 0.0 if key[1] == 0.0 else float(v)
        else:
            orbits[key][1] = 0.0 if n_abs == 0 else float(v)
    return {k: (val[0], val[1]) for k, val in orbits.items()}


def build_cavity() -> dict[str, Any]:
    """Construct the deterministic corridor-widened C2v n=7 L3 cavity."""
    p = PARAMS
    a_nm = float(p["a_nm"])
    r0_nm = float(p["r0_nm"])
    t_nm = float(p.get("t_nm", 160.0))
    R_max_nm = float(p["R_max_nm"])
    disp_map = _build_disp_map(p)

    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 2

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            if n == 0 and abs(m) <= 1:
                continue
            x0 = a_nm * (m + 0.5 * n)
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
        "name": "corridor_widened_c2v_n7_l3_v2",
        "ansatz_family": "Window-Centered Corridor-Widened C2v Multi-Shell Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }
