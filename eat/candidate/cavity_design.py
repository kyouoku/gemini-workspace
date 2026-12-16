#!/usr/bin/env python3
"""Track 2 Champion: DFM-1D Wide Solid-Core Dual-Row Erf-Chirped GaN Nanobeam Ladder.

Promoted by Cross_Track_Auditor_Lander (EAT Iteration 23 Phase 2, Evaluator v4.2, Epoch 8)
from Track2_1D_Ladder_Architect/best_ansatz.py after independent 4-track rev4 gate audit.

Design: dfm1d_nx32_solid_core_w540_t1715_v1
Key features:
  - Flat, corrugation-free GaN nanobeam ridge (L_x = 9600.0 nm, W_y = 540.0 nm, t = 171.5 nm).
  - Two flanking uniform-hole rows (r0 = 31.4 nm, 2*r0 = 62.8 nm >= 60 nm, AR = 2.7309 <= 2.80,
    N_holes = 128) surrounding an unetched central dielectric solid core (~141.2 nm at mirror,
    ~138.8 nm at cavity center via gentle dy_m = -1.2 nm y-taper).
  - Pure erf-integrated Gaussian lattice compression (delta_c = 0.09, L_m = 700.0 nm, a0 = 132.85 nm)
    eliminating side-wells and locking the fundamental TE-like dielectric mode deep inside the
    solid core (S_wall = 1.5332 vs L3 baseline 2.1177, Gamma_GaN = 0.8361).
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
    "dy_m_nm": -1.2,
    "L_y_nm": 700.0,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically build the Track 2 DFM-1D solid-core nanobeam ladder cavity."""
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

    holes: list[tuple[float, float]] = []
    sqrt_pi_half = 0.5 * math.sqrt(math.pi)
    for n in range(-N_x, N_x + 1):
        if n == 0:
            continue
        sgn = 1.0 if n > 0 else -1.0
        x0 = (n - 0.5 * sgn) * a0
        x_pos = x0 - delta_c * sqrt_pi_half * L_m * math.erf(x0 / L_m)
        y_abs = y0 + dy_m * math.exp(-0.5 * (x0 / L_y) ** 2)
        holes.append((x_pos, +y_abs))
        holes.append((x_pos, -y_abs))

    return {
        "name": "dfm1d_nx32_solid_core_w540_t1715_v1",
        "ansatz_family": "DFM-1D Solid-Core Dual-Row Erf-Chirped Nanobeam Ladder",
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
