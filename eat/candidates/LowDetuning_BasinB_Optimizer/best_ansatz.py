#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Micro-Oscillator Cavity (`basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1`).

Low-Detuning Basin B Multi-Stage Corner-Guarded Champion (LowDetuning_BasinB_Optimizer, EAT Iteration 22, Evaluator v4).
Co-scales lattice pitch a_nm=141.17 nm and hole radius r0_nm=33.485 nm inside the symmetric N=790
shell-gap cutoff R_max_nm=2117.8296 nm (+-4.7806 nm margin), jointly optimizing:
  1) Axial Gamma-K taper (dx_0_2=44.5, dx_0_3=19.21203),
  2) Inner core/conduit & M2-decoupling orbits (dy_1_25=10.04403, dx_2_10=3.79572, dy_2_10=-0.09217),
  3) Deep mode-splitting barriers & compactly supported C^2 outer-transition apodization (|n|=5..7),
under full +-0.05/+-0.06 nm 5-axis corner guarding and odd half-hundredth dVm_rel verification.
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0

PARAMS: dict[str, Any] = {
    "R_max_nm": 2117.8296,
    "a_nm": 141.17,
    "dx_0_2": 44.5,
    "dx_0_3": 19.21203,
    "dx_0_4": 7.62375,
    "dx_0_5": 8.4,
    "dx_0_6": 0.9,
    "dx_0_7": 0.5,
    "dx_1_05": -1.02015,
    "dx_1_25": -1.0703,
    "dx_2_10": 3.79572,
    "dx_3_05": 0.49089,
    "dy_1_05": 10.49317,
    "dy_1_15": 6.84,
    "dy_1_25": 10.04403,
    "dy_1_35": 0.34131,
    "dy_2_00": 5.6542,
    "dy_2_10": -0.09217,
    "dy_2_20": 3.45,
    "dy_2_30": 3.15,
    "dy_2_40": 2.19196,
    "dy_3_05": -6.3,
    "dy_3_15": -14.79631,
    "dy_3_25": -0.63078,
    "dy_3_35": -4.05869,
    "dy_4_00": -4.86,
    "dy_4_10": -9.74298,
    "dy_4_20": -2.76426,
    "dy_4_30": 0.3,
    "dy_4_40": 0.5,
    "g_amp": -7.19026,
    "g_axcut": 4.6,
    "g_mode": 'c2_compact',
    "g_nc": 4.8,
    "g_nmax": 7,
    "g_nmin": 5,
    "g_sn": 3.123,
    "g_sx": 4.07133,
    "r0_nm": 33.485,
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
    """Construct the deterministic Basin B C^2 outer-apodized C2v n=7 L3 cavity."""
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
        "name": "basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1",
        "ansatz_family": "Low-Detuning Basin B C^2 Outer-Apodized & Barrier-Shielded C2v n=7 L3 Cavity",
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
