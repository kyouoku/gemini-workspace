#!/usr/bin/env python3
"""Track 2 Orthogonal Topology Explorer Best Ansatz: Dual-Zone Two-Stage Adiabatic + End-Flared Nanobeam Ladder.

Explored by Track2_Topology_And_Shielding_Explorer (EAT Iteration 24, Evaluator v4.2, Epoch 8).
Qualitatively distinct from the single-scale inward-tapered DFM-1D baseline via:
  1. Outward-flared central dielectric shielding pocket (+2.5 nm over L_core = 350 nm) to pull peak
     |E|^2 away from the central hole sidewalls while keeping the mirror tight (y_mir = 100.5 nm).
  2. Two-stage multi-scale adiabatic lattice compression (delta_c1 = 0.070 over L_m1 = 500 nm +
     delta_c2 = 0.025 over L_m2 = 950 nm).
  3. Linear outer-mirror end-flare apodization (dy_end = +6.0 nm over |n| = 27..32) to soften
     mirror-end impedance mismatch.
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "a0_nm": 132.2,
    "r0_nm": 31.6,
    "t_nm": 169.5,
    "beam_length_nm": 9600.0,
    "beam_width_nm": 544.0,
    "y_mir_nm": 100.5,
    "N_x": 32,
    "delta_c1": 0.070,
    "L_m1_nm": 500.0,
    "delta_c2": 0.025,
    "L_m2_nm": 950.0,
    "dy_core_nm": 2.5,
    "L_core_nm": 350.0,
    "dy_end_nm": 6.0,
    "n_end_start": 27,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically build the dual-zone two-stage adiabatic + end-flared nanobeam ladder."""
    p = PARAMS
    a0 = float(p["a0_nm"])
    r0 = float(p["r0_nm"])
    t_nm = float(p["t_nm"])
    L_beam = float(p["beam_length_nm"])
    W_beam = float(p["beam_width_nm"])
    y_mir = float(p["y_mir_nm"])
    N_x = int(p["N_x"])
    dc1 = float(p["delta_c1"])
    L_m1 = float(p["L_m1_nm"])
    dc2 = float(p["delta_c2"])
    L_m2 = float(p["L_m2_nm"])
    dy_core = float(p["dy_core_nm"])
    L_core = float(p["L_core_nm"])
    dy_end = float(p["dy_end_nm"])
    n_end_start = int(p["n_end_start"])

    holes: list[tuple[float, float]] = []
    sqrt_pi_half = 0.5 * math.sqrt(math.pi)
    for n in range(-N_x, N_x + 1):
        if n == 0:
            continue
        sgn = 1.0 if n > 0 else -1.0
        x0 = (n - 0.5 * sgn) * a0
        x_pos = (
            x0
            - dc1 * sqrt_pi_half * L_m1 * math.erf(x0 / L_m1)
            - dc2 * sqrt_pi_half * L_m2 * math.erf(x0 / L_m2)
        )
        y_abs = y_mir + dy_core * math.exp(-0.5 * (abs(x0) / L_core) ** 2)
        if abs(n) >= n_end_start:
            frac = (abs(n) - n_end_start + 1) / max(1, (N_x - n_end_start + 1))
            y_abs += dy_end * frac
        holes.append((x_pos, +y_abs))
        holes.append((x_pos, -y_abs))

    return {
        "name": "t2_dualzone_2stage_endflare_w544_t1695_v1",
        "ansatz_family": "Dual-Zone Core-Flared Two-Stage Adiabatic End-Apodized Nanobeam Ladder",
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
