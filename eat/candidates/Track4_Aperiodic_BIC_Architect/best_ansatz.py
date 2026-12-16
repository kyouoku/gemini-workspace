#!/usr/bin/env python3
"""GaN Short-Wavelength (440 nm) Track 4 Aperiodic Concentric Golden-Twist PBG Cavity (`track4_cpc_shu_n8_opt5_23`).

EAT Iteration 23 — Track4_Aperiodic_BIC_Architect (Evaluator v4.2, Regime A).
Architecture: Concentric Aperiodic Golden-Angle-Twisted Radial Photonic Bandgap Resonator
(`CPC-SHU`, `track4_aperiodic_sub`, `outer_boundary={"slab_shape": "infinite_slab"}`).
- Uniform circular holes: 2*r0 = 70.90 nm >= 60.0 nm, t = 174.5 nm, AR = 2.4612 <= 2.80.
- 16 concentric rings (N0 = 8 inner core, outer rings N_m = round(2*pi*r_m / a_t))
  with irrational golden-angle ring-to-ring twist phi_off = m * pi * (3 - sqrt(5))
  and multi-ring radial apodization (dr_0=-3.0, dr_1=-5.0, dr_3=+2.0, dr_4=+2.5, dr_8=+1.5 nm).
- Strictly non-L3, zero translational periodicity, 360-degree isotropic radial Bragg confinement.
"""
from __future__ import annotations

import math
from typing import Any

PHI_G: float = math.pi * (3.0 - math.sqrt(5.0))

PARAMS: dict[str, Any] = {
    "r_core": 180.0,
    "a_r": 126.0,
    "a_t": 136.0,
    "r0": 35.45,
    "t": 174.5,
    "n0": 8,
    "dr_0": -3.0,
    "dr_1": -5.0,
    "dr_2": 0.0,
    "dr_3": 2.0,
    "dr_4": 2.5,
    "dr_5": 0.0,
    "dr_6": 0.0,
    "dr_7": 0.0,
    "dr_8": 1.5,
    "tw_phase": PHI_G,
    "r_max": 2130.0,
}


def build_cavity() -> dict[str, Any]:
    """Construct the deterministic Track 4 concentric golden-twist aperiodic cavity."""
    p = PARAMS
    r_core = float(p["r_core"])
    a_r = float(p["a_r"])
    a_t = float(p["a_t"])
    r0 = float(p["r0"])
    t = float(p["t"])
    n0 = int(p["n0"])
    r_max = float(p["r_max"])
    tw_phase = float(p["tw_phase"])
    dr_list = [float(p.get(f"dr_{i}", 0.0)) for i in range(9)]

    holes: list[tuple[float, float]] = []
    m = 0
    while True:
        r_m0 = r_core + m * a_r
        dr_ex = dr_list[m] if m < len(dr_list) else 0.0
        r_base = r_m0 + dr_ex
        if r_base + r0 > r_max:
            break
        n_m = n0 if m == 0 else max(6, int(round(2.0 * math.pi * r_base / a_t)))
        phi_off = m * tw_phase
        for k in range(n_m):
            phi = 2.0 * math.pi * k / n_m + phi_off
            holes.append((round(r_base * math.cos(phi), 6), round(r_base * math.sin(phi), 6)))
        m += 1

    return {
        "name": "track4_cpc_shu_n8_opt5_23",
        "ansatz_family": "Track4 CPC-SHU Concentric Golden-Twist Aperiodic PBG",
        "track": "track4_aperiodic_sub",
        "outer_boundary": {"slab_shape": "infinite_slab"},
        "slab_thickness_nm": t,
        "hole_radius_nm": r0,
        "holes_nm": holes,
        "params": dict(p, n_holes=len(holes)),
    }


if __name__ == "__main__":
    c1 = build_cavity()
    c2 = build_cavity()
    assert c1 == c2, "Non-deterministic build_cavity()"
    holes = c1["holes_nm"]
    r0 = c1["hole_radius_nm"]
    t = c1["slab_thickness_nm"]
    w_min = min(
        math.hypot(holes[i][0] - holes[j][0], holes[i][1] - holes[j][1]) - 2.0 * r0
        for i in range(len(holes))
        for j in range(i + 1, len(holes))
    )
    max_r = max(math.hypot(x, y) + r0 for x, y in holes)
    print(
        f"N={len(holes)}, 2r0={2*r0:.2f}nm, t={t:.1f}nm, AR={t/(2*r0):.4f}, "
        f"w_min={w_min:.3f}nm, max_r={max_r:.2f}nm, track={c1['track']}, "
        f"slab_shape={c1['outer_boundary']['slab_shape']}, deterministic=True"
    )
