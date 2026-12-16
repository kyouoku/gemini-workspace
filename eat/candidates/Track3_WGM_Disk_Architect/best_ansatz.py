#!/usr/bin/env python3
"""Track 3 MPL-WGM Microdisk Champion (`mpl_wgm_m17_n6_17_17_v1`, EAT Iter 23, Evaluator v4.2).

Architecture:
  - Compact GaN microdisk (`outer_radius_nm = 696.0 nm`, `slab_thickness_nm = 179.5 nm`)
    with a 177.0 nm (hole-edge) / 212.0 nm (center-to-rim) unetched outer dielectric buffer.
  - Azimuthal-order-matched (`M0 = 17`) staggered double uniform-hole ring pair
    (`R2 = 388.0 nm`, `R3 = 484.0 nm`, `N2 = N3 = 17`, half-pitch stagger `pi/17`)
    plus a minimal 6-hole inner shielding ring (`R1 = 215.0 nm`, `N1 = 6`) to satisfy
    `N_holes = 40 >= 40` while keeping the inner core clean.
  - Uniform hole radius `r0 = 35.0 nm` (`2*r0 = 70.0 nm >= 60.0 nm`), aspect ratio
    `AR = 2.5643 <= 2.80`, minimum inter-hole wall `w_min = 54.944 nm >= 40.0 nm`,
    minimum edge wall `w_edge = 177.0 nm >= 40.0 nm`.
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "outer_radius_nm": 696.0,
    "slab_thickness_nm": 179.5,
    "hole_radius_nm": 35.0,
    "radii_nm": [215.0, 388.0, 484.0],
    "N_list": [6, 17, 17],
    "stag_offsets": [0.0, 0.0, 1.0],
}


def build_cavity() -> dict[str, Any]:
    """Construct the deterministic Track 3 M0=17 staggered double-ring MPL-WGM microdisk."""
    p = PARAMS
    R_disk = float(p["outer_radius_nm"])
    t_nm = float(p["slab_thickness_nm"])
    r0_nm = float(p["hole_radius_nm"])
    radii = [float(r) for r in p["radii_nm"]]
    counts = [int(n) for n in p["N_list"]]
    stags = [float(s) for s in p["stag_offsets"]]

    holes: list[tuple[float, float]] = []
    for R_j, N_j, off in zip(radii, counts, stags):
        stag_angle = off * (math.pi / N_j)
        for k in range(N_j):
            phi = (2.0 * math.pi * k / N_j) + stag_angle
            holes.append((R_j * math.cos(phi), R_j * math.sin(phi)))

    return {
        "name": "mpl_wgm_m17_n6_17_17_v1",
        "ansatz_family": "Track3 M0=17 Staggered Double-Ring MPL-WGM Microdisk",
        "track": "track3_wgm_disk",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "outer_boundary": {
            "slab_shape": "disk",
            "outer_radius_nm": R_disk,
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
    R_disk = c1["outer_boundary"]["outer_radius_nm"]
    n = len(holes)
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(n)
        for j in range(i + 1, n)
    )
    w_edge = min(R_disk - (math.hypot(x, y) + r0) for x, y in holes)
    ar = t / (2.0 * r0)
    assert 40 <= n <= 900
    assert 2.0 * r0 >= 60.0
    assert w_min >= 40.0
    assert w_edge >= 40.0
    assert ar <= 2.80
    assert 140.0 <= t <= 180.0
    assert R_disk <= 2500.0
    print(
        f"=== {c1['name']} ===\n"
        f"N={n}, 2r0={2*r0:.2f}nm, t={t:.2f}nm, AR={ar:.4f}, "
        f"R_disk={R_disk:.1f}nm, w_min={w_min:.3f}nm, w_edge={w_edge:.3f}nm, deterministic=True"
    )
