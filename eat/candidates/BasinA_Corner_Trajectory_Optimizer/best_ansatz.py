#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`basin_a_guarded_c2_n7_l3_v1`).

Basin A Corner-Trajectory & Full-Orbit Optimizer Champion (EAT Iteration 22, Evaluator v4).
Synthesizes:
  1) Co-scaled pitch & uniform hole radius (a_nm=141.26, r0_nm=33.54) inside the
     symmetric N=790 shell-gap cutoff R_max_nm=2119.2134 nm (+-4.7837 nm margin),
  2) Multi-corner & dVm_rel-guarded core/axial/Q_dis-recovery orbits (dx_0_2, dx_0_3, dx_2_10, dx_3_05,
     dy_1_05, dy_1_15, dy_1_25, dy_2_10, dy_2_20, dy_2_30, dy_2_40, dy_4_40),
  3) Compactly supported C^2 outer-transition apodization (|n|=5..7, g_amp=-7.26,
     g_sx=4.4, g_sn=3.20545),
with strict +-0.05/+-0.06 nm 5-axis corner guarding and worst-corner dVm_rel <= 0.16 control.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, Any] = {
    "R_max_nm": 2119.2134,
    "a_nm": 141.26,
    "dx_0_2": 44.0,
    "dx_0_3": 19.04,
    "dx_0_4": 7.62375,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -1.02015,
    "dx_1_25": -1.0703,
    "dx_2_10": 3.86,
    "dx_3_05": 0.56,
    "dy_1_05": 10.38,
    "dy_1_15": 6.86,
    "dy_1_25": 10.12,
    "dy_1_35": 0.34131,
    "dy_2_00": 5.55,
    "dy_2_10": -0.34,
    "dy_2_20": 3.38,
    "dy_2_30": 2.8,
    "dy_2_40": 3.14,
    "dy_3_05": -5.36604,
    "dy_3_15": -15.3,
    "dy_3_25": 0.12926,
    "dy_3_35": -4.05869,
    "dy_4_00": -4.62,
    "dy_4_10": -9.74298,
    "dy_4_20": -2.76426,
    "dy_4_30": 0.3,
    "dy_4_40": 0.35,
    "g_amp": -7.26,
    "g_axcut": 4.6,
    "g_mode": 'c2_compact',
    "g_nc": 4.8,
    "g_nmax": 7,
    "g_nmin": 5,
    "g_sn": 3.20545,
    "g_sx": 4.4,
    "r0_nm": 33.54,
    "t_nm": 160.0,
}


def _build_disp_map(p: dict[str, Any]) -> dict[tuple[int, float], tuple[float, float]]:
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
    """Construct the deterministic multi-corner & dVm_rel-guarded C^2 C2v n=7 L3 cavity."""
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

    holes: list[tuple[float, float]] = []
    n_rings = int(R_max_nm / (SQRT3_2 * a_nm)) + 2

    for n in range(-n_rings, n_rings + 1):
        y0 = a_nm * SQRT3_2 * n
        for m in range(-n_rings, n_rings + 1):
            if n == 0 and abs(m) <= 1:
                continue
            x0 = a_nm * (m + 0.5 * n)
            ax_oa = abs(x0) / a_nm
            key = (abs(n), round(ax_oa, 2))
            dx_mag, dy_mag = disp_map.get(key, (0.0, 0.0))

            if g_nmin <= abs(n) <= g_nmax and ax_oa <= g_axcut:
                ux = min(1.0, ax_oa / g_sx)
                un = min(1.0, abs(abs(n) - g_nc) / g_sn)
                dy_mag = g_amp * ((1.0 - ux * ux) ** 3) * ((1.0 - un * un) ** 3)

            sx = 0.0 if abs(x0) < 1e-9 else (1.0 if x0 > 0 else -1.0)
            sy = 0.0 if n == 0 else (1.0 if n > 0 else -1.0)
            x = x0 + sx * dx_mag
            y = y0 + sy * dy_mag
            if math.hypot(x, y) + r0_nm > R_max_nm:
                continue
            holes.append((x, y))

    return {
        "name": "basin_a_guarded_c2_n7_l3_v1",
        "ansatz_family": "Multi-Corner & dVm_rel-Guarded Compact-C2 Outer-Apodized C2v n=7 L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    c1 = build_cavity()
    c2 = build_cavity()
    assert c1 == c2, "Non-deterministic build_cavity()"
    holes = c1["holes_nm"]
    r0 = c1["hole_radius_nm"]
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(len(holes))
        for j in range(i + 1, len(holes))
    )
    max_r = max(math.hypot(x, y) + r0 for x, y in holes)
    tol = 1e-6
    c2v = all(
        any(abs(hx - tx) < tol and abs(hy - ty) < tol for hx, hy in holes)
        for x, y in holes
        for tx, ty in ((-x, y), (x, -y), (-x, -y))
    )
    print(f"=== {c1['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.4f}nm, w_min={w_min:.4f}nm, "
        f"max_r={max_r:.4f}nm, t={c1['slab_thickness_nm']:.1f}nm, c2v={c2v}, deterministic=True"
    )
