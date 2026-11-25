#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`shielded_c2v_n7_l3_v2`).

Phase 2 Breakthrough Synthesis Champion (Breakthrough_Synthesizer_Lander, EAT Iteration 19, Evaluator v4).
Synthesizes Disorder_Shielded_Cavity_Architect's elevated-fill disorder-shielded C2v core
with full n=3..7 outer-barrier/transition-shell optimization (dx_3_05=0.297, dy_3_05=-0.288,
dy_3_25=0.410, dy_3_35=-2.924, dy_4_20=-3.633, dy_5=(-3.699,-3.699,-2.743,-0.5),
dy_6=(-1.7,-1.7,-1.2), dy_7=(-0.7,-0.8,-0.7)), expanded dy_2_30=4.337 nm, and
window-centered pitch/radius co-scaling (a=141.30 nm, r0=33.49 nm, r0/a=0.23701) with
symmetric N=790 shell-gap cutoff R_max=2119.754 nm (+/-4.785 nm margin).

Achieves SCORE=1.604009 (+0.862% over Iter 18's 1.590301; +0.329% over Phase 1's 1.598747),
with implied Q_dis=7,617.3, Q_robust=4,259.9, Q_retention=0.4408, Q_ideal=9,665.1,
delta_lambda=11.56 nm, w_min=51.205 nm, and 37/37 verified neighborhood, manufacturing
tolerance, dense-pitch, and 5-axis combined corner stability.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2119.754,
    "a_nm": 141.3,
    "dx_0_2": 42.61247,
    "dx_0_3": 19.49772,
    "dx_0_4": 9.87738,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -1.14886,
    "dx_1_25": -1.26086,
    "dx_2_10": 3.30666,
    "dx_3_05": 0.2971,
    "dy_1_05": 9.55285,
    "dy_1_15": 6.46807,
    "dy_1_25": 8.68032,
    "dy_1_35": 0.34131,
    "dy_2_00": 6.71163,
    "dy_2_10": 4.75299,
    "dy_2_20": 4.3064,
    "dy_2_30": 4.33721,
    "dy_2_40": 2.19196,
    "dy_3_05": -0.2883,
    "dy_3_15": -11.74059,
    "dy_3_25": 0.41006,
    "dy_3_35": -2.92389,
    "dy_4_00": -2.30269,
    "dy_4_10": -4.78672,
    "dy_4_20": -3.63346,
    "dy_4_30": 0.3,
    "dy_5_05": -3.6987,
    "dy_5_15": -3.6987,
    "dy_5_25": -2.74344,
    "dy_5_35": -0.5,
    "dy_6_00": -1.7,
    "dy_6_10": -1.7,
    "dy_6_20": -1.2,
    "dy_7_05": -0.7,
    "dy_7_15": -0.8,
    "dy_7_25": -0.7,
    "r0_nm": 33.49,
    "t_nm": 160.0,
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
    """Construct the deterministic window-centered disorder-shielded C2v n=7 L3 cavity."""
    p = PARAMS
    a_nm = float(p["a_nm"])
    r0_nm = float(p["r0_nm"])
    t_nm = float(p.get("t_nm", 160.0))
    R_max_nm = float(p.get("R_max_nm", 2119.754))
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
        "name": "shielded_c2v_n7_l3_v2",
        "ansatz_family": "Window-Centered Disorder-Shielded C2v Multi-Hole Tapered L3 Cavity",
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
    tol = 1e-4
    c2v = all(
        any(abs(hx - tx) < tol and abs(hy - ty) < tol for hx, hy in holes)
        for x, y in holes
        for tx, ty in ((-x, y), (x, -y), (-x, -y))
    )
    print(f"=== {cand['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.3f}nm, w_min={w_min:.3f}nm, "
        f"max_r={max_r:.3f}nm, t={cand['slab_thickness_nm']:.1f}nm, c2v={c2v}"
    )
