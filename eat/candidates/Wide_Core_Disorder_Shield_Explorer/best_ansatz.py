#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`wide_core_barrier_c2v_n7_l3_v1`).

Wide-Core Disorder-Shield Explorer Verified Winner (EAT Iteration 20, Evaluator v4).
Combines a widened central solid-GaN pocket (dy_1_05=10.95 nm, dy_2_00=8.05 nm),
mode-repelling inward inner-x shift (dx_1_05=-2.91230 nm), tightened waveguide flanks
(dy_1_15=6.23484 nm, dy_1_25=6.80000 nm, dy_2_10=4.35000 nm, dy_2_20=3.90069 nm),
strong inward n=3..7 barrier/cladding optimization (dy_3_05=-5.80 nm, dy_3_15=-13.70 nm,
dy_4=(-4.61396, -9.95453, -2.24671, 0.30), dy_5=(-5.00348, -5.00348, -3.75261, -0.50),
dy_6=(-1.89134, -1.89134, -1.34212), dy_7=(-0.93475, -0.99659, -0.85475)), and
corridor-widening axial taper (dx_0_3=18.79772 nm, dx_0_4=9.47738 nm) centered inside
a wide [442.81, 443.64] nm single-mode corridor (a=141.35 nm, r0=33.54 nm,
R_max=2120.5423 nm, +-4.7867 nm shell-gap margin, N=790).

Verified 39/39 pass across neighborhood, +/-0.05 nm tolerance, dense-pitch, and
5-axis corner checks (cc25, co25, cc50, co50).
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, float] = {
    "R_max_nm": 2120.5423,
    "a_nm": 141.35,
    "dx_0_2": 42.36373,
    "dx_0_3": 18.79772,
    "dx_0_4": 9.47738,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -2.9123,
    "dx_1_25": -1.26086,
    "dx_2_10": 3.30666,
    "dx_3_05": 0.2971,
    "dy_1_05": 10.95,
    "dy_1_15": 6.23484,
    "dy_1_25": 6.8,
    "dy_1_35": 0.34131,
    "dy_2_00": 8.05,
    "dy_2_10": 4.35,
    "dy_2_20": 3.90069,
    "dy_2_30": 4.20321,
    "dy_2_40": 2.19196,
    "dy_3_05": -5.8,
    "dy_3_15": -13.7,
    "dy_3_25": 0.39733,
    "dy_3_35": -2.82691,
    "dy_4_00": -4.61396,
    "dy_4_10": -9.95453,
    "dy_4_20": -2.24671,
    "dy_4_30": 0.3,
    "dy_5_05": -5.00348,
    "dy_5_15": -5.00348,
    "dy_5_25": -3.75261,
    "dy_5_35": -0.5,
    "dy_6_00": -1.89134,
    "dy_6_10": -1.89134,
    "dy_6_20": -1.34212,
    "dy_7_05": -0.93475,
    "dy_7_15": -0.99659,
    "dy_7_25": -0.85475,
    "r0_nm": 33.54,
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
    """Construct the deterministic wide-core barrier-engineered C2v n=7 L3 cavity."""
    p = PARAMS
    a_nm = float(p["a_nm"])
    r0_nm = float(p["r0_nm"])
    t_nm = float(p.get("t_nm", 160.0))
    R_max_nm = float(p.get("R_max_nm", 2120.5423))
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
        "name": "wide_core_barrier_c2v_n7_l3_v1",
        "ansatz_family": "Wide-Core Mode-Splitting-Barrier C2v Multi-Shell Tapered L3 Cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    cand1 = build_cavity()
    cand2 = build_cavity()
    assert cand1 == cand2, "Non-deterministic build_cavity()"
    holes = cand1["holes_nm"]
    r0 = cand1["hole_radius_nm"]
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
    print(f"=== {cand1['name']} ===")
    print(
        f"N={len(holes)}, 2r0={2*r0:.3f}nm, w_min={w_min:.3f}nm, "
        f"max_r={max_r:.3f}nm, t={cand1['slab_thickness_nm']:.1f}nm, c2v={c2v}, deterministic=True"
    )
