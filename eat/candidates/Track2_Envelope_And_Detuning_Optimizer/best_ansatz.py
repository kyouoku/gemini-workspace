#!/usr/bin/env python3
"""Track 2 Iteration 24 Champion: Multi-Basis DFM-1D Solid-Core Nanobeam Ladder.

Design: dfm1d_nx32_hermite_y_endtap_v1 (exported from e6_Ly620_endtap_4_15)
Key improvements over Iteration 23 baseline (dfm1d_nx32_solid_core_w540_t1715_v1):
  - Higher-order Gaussian-Hermite transverse core shaping (dy_m = -1.8 nm, dy2 = +1.5 nm,
    L_y = 620.0 nm) lifting Q_worst (12,385.9 -> 12,619.0) and Q_ideal (213,095 -> 251,214)
    while lowering etched sidewall participation S_wall (1.5332 -> 1.5268) and raising
    Gamma_GaN (0.8361 -> 0.8364).
  - Smooth quadratic outer-mirror adiabatic termination over |n| = 28..32 (end_dx = -4.0 nm,
    end_dy = +1.5 nm), widening systematic-corner single-mode separation delta_lambda_sys_min
    (5.560 nm -> 5.640 nm) and maintaining Q0/Q1 = 100.0 (nominal and all systematic corners).
  - Strict C2v symmetry, uniform circular hole diameter 2*r0 = 62.80 nm >= 60 nm,
    AR = t / (2*r0) = 2.7309 <= 2.80, w_min >= 58.1 nm >= 40 nm, w_edge >= 136.6 nm >= 40 nm.
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "a0_nm": 132.85,
    "r0_nm": 31.4,
    "t_nm": 171.5,
    "beam_length_nm": 9600.0,
    "beam_width_nm": 540.0,
    "y0_nm": 102.0,
    "N_x": 32,
    "delta_c": 0.09,
    "L_m_nm": 700.0,
    "dy_m_nm": -1.8,
    "L_y_nm": 620.0,
    "dy2_nm": 1.5,
    "n_tap_start": 28,
    "end_dx_nm": -4.0,
    "end_dy_nm": 1.5,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically build the Track 2 multi-basis DFM-1D nanobeam ladder cavity."""
    p = PARAMS
    a0 = float(p["a0_nm"])
    r0 = float(p["r0_nm"])
    t_nm = float(p["t_nm"])
    L_beam = float(p["beam_length_nm"])
    W_beam = float(p["beam_width_nm"])
    y0 = float(p["y0_nm"])
    N_x = int(p["N_x"])
    delta_c = float(p["delta_c"])
    L_m = float(p["L_m_nm"])
    dy_m = float(p["dy_m_nm"])
    L_y = float(p["L_y_nm"])
    dy2 = float(p["dy2_nm"])
    n_tap = int(p["n_tap_start"])
    end_dx = float(p["end_dx_nm"])
    end_dy = float(p["end_dy_nm"])

    holes: list[tuple[float, float]] = []
    sqrt_pi_half = 0.5 * math.sqrt(math.pi)
    for n in range(-N_x, N_x + 1):
        if n == 0:
            continue
        an = abs(n)
        sgn = 1.0 if n > 0 else -1.0
        x0 = (n - 0.5 * sgn) * a0
        x_pos = x0 - delta_c * sqrt_pi_half * L_m * math.erf(x0 / L_m)
        uy = x0 / L_y
        uy2 = uy * uy
        y_abs = y0 + (dy_m + dy2 * uy2) * math.exp(-0.5 * uy2)
        if an >= n_tap:
            frac = (an - n_tap + 1) / max(1, N_x - n_tap + 1)
            w_tap = frac * frac
            x_pos += sgn * end_dx * w_tap
            y_abs += end_dy * w_tap
        holes.append((x_pos, +y_abs))
        holes.append((x_pos, -y_abs))

    return {
        "name": "dfm1d_nx32_hermite_y_endtap_v1",
        "ansatz_family": "DFM-1D Solid-Core Dual-Row Hermite-Y + End-Tapered Nanobeam Ladder",
        "track": "track2_1d_ladder",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0,
        "holes_nm": holes,
        "outer_boundary": {
            "slab_shape": "nanobeam",
            "beam_length_nm": L_beam,
            "beam_width_nm": W_beam,
        },
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    c1 = build_cavity()
    c2 = build_cavity()
    assert c1 == c2, "Non-deterministic build_cavity()"
    holes = c1["holes_nm"]
    r0 = c1["hole_radius_nm"]
    t = c1["slab_thickness_nm"]
    L = c1["outer_boundary"]["beam_length_nm"]
    W = c1["outer_boundary"]["beam_width_nm"]
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(len(holes))
        for j in range(i + 1, len(holes))
    )
    w_edge = min(min(0.5 * L - abs(x) - r0, 0.5 * W - abs(y) - r0) for x, y in holes)
    tol = 1e-6
    c2v = all(
        any(abs(hx - tx) < tol and abs(hy - ty) < tol for hx, hy in holes)
        for x, y in holes
        for tx, ty in ((-x, y), (x, -y), (-x, -y))
    )
    print(
        f"N={len(holes)}, 2r0={2*r0:.2f}nm, t={t:.1f}nm, AR={t/(2*r0):.4f}, "
        f"w_min={w_min:.4f}nm, w_edge={w_edge:.4f}nm, c2v={c2v}, deterministic=True"
    )
