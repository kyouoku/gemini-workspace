#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`c2v_scaled_deep_n7_l3_v1`).

Phase 2 Cross-Synthesis Champion (Stability_Auditor_Lander, EAT Iteration 18, Evaluator v4).
Synthesizes Deep_C2v's unlocked 2D C2v orbits (Q_rad ~ 37.6k) with Bandgap_Qlat's
upward fill-ratio co-scaling (r0/a = 0.2335), n=7 outer transition-shell matching,
and symmetric N=790 shell-gap-centered cutoff R_max.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2105.549,
    "a_nm": 140.386,
    "dx_0_2": 41.885637,
    "dx_0_3": 15.987005,
    "dx_0_4": 9.911125,
    "dx_0_5": 8.17,
    "dx_0_6": 0.7,
    "dx_0_7": 0.42,
    "dx_1_05": -0.917384,
    "dx_1_25": -1.435268,
    "dx_2_10": 3.078807,
    "dx_3_05": 1.2,
    "dy_1_05": 7.30849,
    "dy_1_15": 6.56947,
    "dy_1_25": 8.012446,
    "dy_1_35": 0.699107,
    "dy_2_00": 5.692498,
    "dy_2_10": 5.053654,
    "dy_2_20": 4.844086,
    "dy_2_30": 5.648926,
    "dy_2_40": 2.232714,
    "dy_3_05": 1.2,
    "dy_3_15": -11.249858,
    "dy_3_25": 1.5,
    "dy_3_35": -1.2,
    "dy_4_00": -2.515799,
    "dy_4_10": -5.058992,
    "dy_4_20": -3.9,
    "dy_4_30": 0.3,
    "dy_5_05": -2.481166,
    "dy_5_15": -2.481166,
    "dy_5_25": -1.741816,
    "dy_5_35": -0.5,
    "dy_6_00": -1.2,
    "dy_6_10": -1.2,
    "dy_6_20": -0.84,
    "dy_7_05": -0.4,
    "dy_7_15": -0.5,
    "dy_7_25": -0.4,
    "r0_nm": 32.7801,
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
    """Construct the deterministic cliff-buffered C2v multi-hole L3 cavity."""
    p = PARAMS
    a_nm = float(p["a_nm"])
    r0_nm = float(p["r0_nm"])
    t_nm = float(p.get("t_nm", 160.0))
    R_max_nm = float(p.get("R_max_nm", 2100.0))
    disp_map = _build_disp_map(p)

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
        "name": "c2v_scaled_deep_n7_l3_v1",
        "ansatz_family": "Deep C2v Co-Scaled Multi-Hole Tapered L3 Cavity",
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
    print(f"=== {cand['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.3f}nm, w_min={w_min:.3f}nm, "
        f"max_r={max_r:.3f}nm, t={cand['slab_thickness_nm']:.1f}nm"
    )
