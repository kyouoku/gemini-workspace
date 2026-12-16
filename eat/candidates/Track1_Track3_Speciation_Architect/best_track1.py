#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Uniform-Hole Track 1 Mode-Gap Resonator (`pinned_w1_modegap_hetero_c2v_t1_v1`).

Track 1 (2D single-lattice mode-gap heterostructure, non-L3) Champion for EAT Iteration 23
under Research Policy rev4 & Evaluator v4.2 (`regime=A_airbridge`).

Architecture:
  - Triangular-lattice single-row W1 photonic-crystal waveguide (entire n=0 row omitted; strictly non-L3).
  - Smooth Gaussian transverse mode-gap heterostructure (`mg_dy_nm=12.4`, `mg_lx_nm=430.0`,
    `mg_ny_decay=1.85`) over a slightly widened baseline W1 channel (`w1_dy0_nm=0.65`) paired
    with localized 2nd-row barrier shaping (`dy2_loc_nm=-1.7`, `dy2_sx=2.5`) inside a shell-invariant
    N=728 C2v footprint (`a_nm=143.6`, `r0_nm=34.25`, `t_nm=166.8`, `R_max_nm=2114.1111`).
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "R_max_nm": 2114.1111,
    "a_nm": 143.6,
    "dy2_loc_nm": -1.7,
    "dy2_sx": 2.5,
    "mg_dy_nm": 12.4,
    "mg_lx_nm": 430.0,
    "mg_ny_decay": 1.85,
    "r0_nm": 34.25,
    "t_nm": 166.8,
    "w1_dy0_nm": 0.65,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically construct the Track 1 Pinned W1 Mode-Gap Heterostructure cavity."""
    p = PARAMS
    a = float(p["a_nm"])
    r0 = float(p["r0_nm"])
    t_nm = float(p["t_nm"])
    R_max = float(p["R_max_nm"])
    w1_dy0 = float(p["w1_dy0_nm"])
    mg_dy = float(p["mg_dy_nm"])
    mg_lx = float(p["mg_lx_nm"])
    mg_ny = float(p["mg_ny_decay"])
    dy2_loc = float(p["dy2_loc_nm"])
    dy2_sx = float(p["dy2_sx"])

    sqrt3_2 = math.sqrt(3.0) / 2.0
    n_rings = int(R_max / (sqrt3_2 * a)) + 4
    holes: list[tuple[float, float]] = []

    for n in range(-n_rings, n_rings + 1):
        if n == 0:
            # W1 single-row waveguide core (strictly non-L3)
            continue
        y0 = a * sqrt3_2 * n
        sy = 1.0 if n > 0 else -1.0
        an = abs(n)
        row_decay_y = math.exp(-((an - 1) / mg_ny) ** 2)
        for m in range(-n_rings, n_rings + 1):
            x0 = a * (m + 0.5 * n)
            ax_oa = abs(x0) / a
            env_y = math.exp(-0.5 * (x0 / mg_lx) ** 2)
            dy = sy * (w1_dy0 + mg_dy * env_y * row_decay_y)
            if an == 2 and dy2_loc != 0.0:
                dy += sy * dy2_loc * math.exp(-0.5 * (ax_oa / dy2_sx) ** 2)
            y = y0 + dy
            if math.hypot(x0, y) + r0 > R_max:
                continue
            holes.append((x0, y))

    return {
        "name": "pinned_w1_modegap_hetero_c2v_t1_v1",
        "ansatz_family": "Track 1 Pinned W1 Mode-Gap Heterostructure",
        "track": "track1_2d_topo",
        "outer_boundary": {"slab_shape": "infinite_slab"},
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    c1 = build_cavity()
    c2 = build_cavity()
    assert c1 == c2, "Non-deterministic build_cavity()"
    holes = c1["holes_nm"]
    r0 = float(c1["hole_radius_nm"])
    t_nm = float(c1["slab_thickness_nm"])
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(len(holes))
        for j in range(i + 1, len(holes))
    )
    max_r = max(math.hypot(x, y) + r0 for x, y in holes)
    ar = t_nm / (2.0 * r0)
    tol = 1e-6
    c2v = all(
        any(abs(hx - tx) < tol and abs(hy - ty) < tol for hx, hy in holes)
        for x, y in holes
        for tx, ty in ((-x, y), (x, -y), (-x, -y))
    )
    assert 40 <= len(holes) <= 900
    assert 2.0 * r0 >= 60.0
    assert w_min >= 40.0
    assert ar <= 2.80
    assert max_r <= 2500.0
    assert c2v
    print(
        f"VERIFIED {c1['name']}: N={len(holes)}, 2r0={2*r0:.2f}nm, t={t_nm:.1f}nm, "
        f"AR={ar:.4f}, w_min={w_min:.3f}nm, max_r={max_r:.3f}nm, c2v={c2v}"
    )
