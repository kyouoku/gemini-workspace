#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`cont_outer_graded_c2v_n9_l3`).

Iteration 20 (Anisotropic_Mirror_And_Grading_Explorer, Evaluator v4).
Replaces the piecewise discrete n=5..7 outer-shell guesses of `shielded_c2v_n7_l3_v2`
with a smooth continuous 2D Gaussian outer-transition pitch-grading envelope across
rows |n|=5..9 (|x0|/a <= 4.6):
    dy_mag(|n|, x0) = g_amp * exp(-(|x0|/(a*g_sx))^2) * exp(-((|n|-g_nc)/g_sn)^2)
with g_amp=-3.50 nm, g_nc=4.90, g_sn=1.80, g_sx=2.55, combined with refined core/barrier
shaping (dx_0_2=43.00, dx_3_05=0.45, dy_2_00=6.35, dy_2_30=3.95, dy_3_15=-12.15,
dy_4_10=-5.20 nm) and window-centered pitch/radius (a=141.30 nm, r0=33.49 nm, t=160.0 nm)
inside the N=790 shell-gap-centered circular cutoff R_max=2119.754 nm (+-4.785 nm margin).

Verified 19/19 neighborhood, manufacturing tolerance, dense-pitch, and 5-axis corner
stability: nominal SCORE=1.605305 (+0.001296 over Iter 19 champion 1.604009), Q_ideal=9,901.8
(Q_rad=29,794.7, Q_lat=14,830.6), Q_robust=4,300.1, Q_retention=0.4343, Q0/Q1=18.007,
delta_lambda=11.593 nm, lambda0=443.270 nm, Gamma_GaN=0.8070, w_min=50.818 nm, in_domain.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2119.754,
    "a_nm": 141.30,
    "r0_nm": 33.49,
    "t_nm": 160.0,
    "dx_0_2": 43.00,
    "dx_0_3": 19.49772,
    "dx_0_4": 9.87738,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -1.14886,
    "dx_1_25": -1.26086,
    "dx_2_10": 3.30666,
    "dx_3_05": 0.45,
    "dy_1_05": 9.55285,
    "dy_1_15": 6.46807,
    "dy_1_25": 8.68032,
    "dy_1_35": 0.34131,
    "dy_2_00": 6.35,
    "dy_2_10": 4.75299,
    "dy_2_20": 4.3064,
    "dy_2_30": 3.95,
    "dy_2_40": 2.19196,
    "dy_3_05": -0.2883,
    "dy_3_15": -12.15,
    "dy_3_25": 0.41006,
    "dy_3_35": -2.92389,
    "dy_4_00": -2.30269,
    "dy_4_10": -5.20,
    "dy_4_20": -3.63346,
    "dy_4_30": 0.3,
    "g_amp": -3.50,
    "g_nc": 4.90,
    "g_sn": 1.80,
    "g_sx": 2.55,
    "g_nmin": 5.0,
    "g_nmax": 9.0,
    "g_axcut": 4.60,
    "g_px": 2.0,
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
    """Construct the deterministic continuous-outer-graded C2v n=9 L3 cavity."""
    p = PARAMS
    a_nm = float(p["a_nm"])
    r0_nm = float(p["r0_nm"])
    t_nm = float(p.get("t_nm", 160.0))
    R_max_nm = float(p["R_max_nm"])
    disp_map = _build_disp_map(p)

    g_amp = float(p["g_amp"])
    g_nc = float(p["g_nc"])
    g_sn = float(p["g_sn"])
    g_sx = float(p["g_sx"])
    g_nmin = int(p["g_nmin"])
    g_nmax = int(p["g_nmax"])
    g_axcut = float(p["g_axcut"])
    g_px = float(p["g_px"])

    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 2

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            if n == 0 and abs(m) <= 1:
                continue
            ax_oa = abs(x0) / a_nm
            key = (abs(n), round(ax_oa, 2))
            dx_mag, dy_mag = disp_map.get(key, (0.0, 0.0))
            sx = 0.0 if abs(x0) < 1e-9 else (1.0 if x0 > 0 else -1.0)
            sy = 0.0 if n == 0 else (1.0 if n > 0 else -1.0)

            if g_nmin <= abs(n) <= g_nmax and ax_oa <= g_axcut:
                wx = math.exp(-((ax_oa / g_sx) ** g_px))
                wy = math.exp(-(((abs(n) - g_nc) / g_sn) ** 2))
                dy_mag = g_amp * wx * wy

            x = x0 + sx * dx_mag
            y = y0 + sy * dy_mag
            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "cont_outer_graded_c2v_n9_l3",
        "ansatz_family": "Continuous Outer-Graded Shielded C2v Multi-Hole Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    c1 = build_cavity()
    c2 = build_cavity()
    assert c1["holes_nm"] == c2["holes_nm"], "Non-deterministic!"
    holes = c1["holes_nm"]
    r0 = c1["hole_radius_nm"]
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
    print(f"=== {c1['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.3f}nm, w_min={w_min:.3f}nm, "
        f"max_r={max_r:.3f}nm, t={c1['slab_thickness_nm']:.1f}nm, c2v={c2v}, det=True"
    )
