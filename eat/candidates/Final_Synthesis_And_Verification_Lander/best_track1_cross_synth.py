#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Track 1 Cross-Synthesized Smooth Hermite + Pinning W1 Cavity.

Combines Track1_Smooth_W1_InDomain_Optimizer's C^inf Gaussian-Hermite transverse barrier shaping
with Track1_Track3_Speciation_Architect's inner |n|=1 longitudinal pinning (`pin_dx1_nm = -0.4`),
strictly non-L3 and `in_domain` (`ood_distance = 0.0`) under Evaluator v4.2.
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "a_nm": 143.45,
    "r0_nm": 34.25,
    "t_nm": 172.0,
    "R_max_nm": 2111.9028,
    "w1_dy0_nm": 0.65,
    "mg_dy_nm": 12.4,
    "mg_lx_nm": 430.0,
    "mg_ny_decay": 1.85,
    "hy_n2": -0.02,
    "dy_bar_nm": -2.2,
    "ny_bar": 1.36,
    "L_bar_nm": 380.0,
    "pin_dx1_nm": -0.4,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically build the cross-synthesized Track 1 smooth Gaussian-Hermite + pinned W1 cavity."""
    p = PARAMS
    a = float(p["a_nm"])
    r0 = float(p["r0_nm"])
    t_nm = float(p["t_nm"])
    R_max = float(p["R_max_nm"])
    w1_dy0 = float(p["w1_dy0_nm"])
    mg_dy = float(p["mg_dy_nm"])
    mg_lx = float(p["mg_lx_nm"])
    mg_ny = float(p["mg_ny_decay"])
    hy_n2 = float(p["hy_n2"])
    dy_bar = float(p["dy_bar_nm"])
    ny_bar = float(p["ny_bar"])
    L_bar = float(p["L_bar_nm"])
    pin_dx1 = float(p["pin_dx1_nm"])

    sqrt3_2 = math.sqrt(3.0) / 2.0
    n_rings = int(R_max / (sqrt3_2 * a)) + 5
    holes: list[tuple[float, float]] = []

    for n in range(-n_rings, n_rings + 1):
        if n == 0:
            continue
        y0 = a * sqrt3_2 * n
        sy = 1.0 if n > 0 else -1.0
        an = abs(n)

        v = (an - 1) / mg_ny
        row_env = (1.0 + hy_n2 * v * v) * math.exp(-v * v)
        vb = (an - 1) / ny_bar
        row_bar = (vb * vb) * math.exp(1.0 - vb * vb)

        for m in range(-n_rings, n_rings + 1):
            x0 = a * (m + 0.5 * n)
            ax_oa = abs(x0) / a
            sx = 0.0 if abs(x0) < 1e-9 else (1.0 if x0 > 0 else -1.0)
            ax_env = math.exp(-0.5 * (x0 / mg_lx) ** 2)
            bar_env = math.exp(-0.5 * (x0 / L_bar) ** 2)
            dy_val = w1_dy0 + mg_dy * ax_env * row_env + dy_bar * row_bar * bar_env
            dx = sx * pin_dx1 if (an == 1 and pin_dx1 != 0.0 and 0.2 < ax_oa < 1.2) else 0.0
            x = x0 + dx
            y = y0 + sy * dy_val
            if math.hypot(x, y) + r0 > R_max:
                continue
            holes.append((x, y))

    return {
        "name": "smooth_hermite_pinned_w1_c2v_t1_v1",
        "ansatz_family": "Track 1 Smooth Gaussian-Hermite + Pinned W1 Mode-Gap Cavity",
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
    assert 40 <= len(holes) <= 900
    assert 2.0 * r0 >= 60.0
    assert w_min >= 40.0
    assert ar <= 2.80
    assert 140.0 <= t_nm <= 180.0
    assert max_r <= 2500.0
    print(
        f"VERIFIED {c1['name']}: N={len(holes)}, 2r0={2*r0:.2f}nm, t={t_nm:.1f}nm, "
        f"AR={ar:.4f}, w_min={w_min:.3f}nm, max_r={max_r:.3f}nm, deterministic=True"
    )
