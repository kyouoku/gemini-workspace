#!/usr/bin/env python3
"""Track 2 Iteration 25 Phase 2 Cross-Synthesized Champion: Decoupled Hermite-Y + Two-Stage Erf + End-Tapered Nx=34 DFM-1D Nanobeam Ladder.

Cross-synthesized and 14-point stress-audited by Final_Synthesis_And_Verification_Lander
(EAT Iteration 25 Phase 2, Evaluator v4.2, Epoch 8) from:
  - Track2_HighQworst_Nx34_Synthesis_Explorer (`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1`):
    N_x=34 (N=136 holes), L_beam=9624.0 nm, widened low-S_wall solid-core ridge (W_beam=543.6 nm, y0=101.85 nm),
    and softened two-stage `erf` compression.
  - Track2_SmoothBasis_Deep_Optimizer (`dfm1d_nx32_smoothbasis_v1`):
    Decoupled transverse Gaussian-Hermite decay lengths (`L_y1 = 547.41 nm < L_y2 = 587.11 nm`),
    end-taper power shaping (`n_tap_start = 29, end_dx = -4.4778 nm, end_dy = +1.6 nm, end_p = 1.6481`),
    and tight-simplex Nelder-Mead co-optimization along the constant-lambda0 minimax ridge.
  - Iter25_Gradient_And_Ceiling_Challenger Rank 1 prescription:
    Downward co-scaled `(r0, t) = (31.20, 170.20) nm` (`AR = 2.7276 <= 2.80`), stronger asymmetric
    `Hermite-Y` (`dy_m = -3.05 nm, dy2 = +3.18 nm`), and rebalanced two-stage `erf`
    (`delta_c = 0.0743 / L_m = 710.0 nm` + `delta_c2 = 0.01187 / L_m2 = 1206.67 nm`).

Design: dfm1d_nx34_cross_synth_decoupled_v1
"""
from __future__ import annotations

import math
from typing import Any

PARAMS: dict[str, Any] = {
    "name": "dfm1d_nx34_cross_synth_decoupled_v1",
    "N_x": 34,
    "beam_length_nm": 9624.0,
    "beam_width_nm": 543.6,
    "y0_nm": 101.85,
    "a0_nm": 132.10,
    "r0_nm": 31.20,
    "t_nm": 170.20,
    "delta_c": 0.0743,
    "L_m_nm": 710.0,
    "delta_c2": 0.01187,
    "L_m2_nm": 1206.67,
    "dy_m_nm": -3.05,
    "L_y_nm": 547.41,
    "dy2_nm": 3.18,
    "L_y2_nm": 587.11,
    "n_tap_start": 29,
    "end_dx_nm": -4.4778,
    "end_dy_nm": 1.60,
    "end_p": 1.6481,
}


def build_cavity() -> dict[str, Any]:
    """Deterministically build the Iteration 25 cross-synthesized Track 2 DFM-1D nanobeam cavity."""
    p = PARAMS
    a0 = float(p["a0_nm"])
    r0 = float(p["r0_nm"])
    t_nm = float(p["t_nm"])
    L_beam = float(p["beam_length_nm"])
    W_beam = float(p["beam_width_nm"])
    y0 = float(p["y0_nm"])
    N_x = int(p["N_x"])

    dc1 = float(p["delta_c"])
    L_m1 = float(p["L_m_nm"])
    dc2 = float(p["delta_c2"])
    L_m2 = float(p["L_m2_nm"])

    dy_m = float(p["dy_m_nm"])
    L_y1 = float(p["L_y_nm"])
    dy2 = float(p["dy2_nm"])
    L_y2 = float(p["L_y2_nm"])

    n_tap = int(p["n_tap_start"])
    end_dx = float(p["end_dx_nm"])
    end_dy = float(p["end_dy_nm"])
    end_p = float(p["end_p"])

    holes: list[tuple[float, float]] = []
    sqrt_pi_half = 0.5 * math.sqrt(math.pi)
    for n in range(-N_x, N_x + 1):
        if n == 0:
            continue
        an = abs(n)
        sgn = 1.0 if n > 0 else -1.0
        x0 = (n - 0.5 * sgn) * a0

        x_pos = (
            x0
            - dc1 * sqrt_pi_half * L_m1 * math.erf(x0 / L_m1)
            - dc2 * sqrt_pi_half * L_m2 * math.erf(x0 / L_m2)
        )
        u1 = x0 / L_y1
        u2 = x0 / L_y2
        y_abs = (
            y0
            + dy_m * math.exp(-0.5 * u1 * u1)
            + dy2 * (u2 * u2) * math.exp(-0.5 * u2 * u2)
        )

        if an >= n_tap:
            frac = (an - n_tap + 1) / max(1, N_x - n_tap + 1)
            w_tap = frac ** end_p
            x_pos += sgn * end_dx * w_tap
            y_abs += end_dy * w_tap

        holes.append((x_pos, +y_abs))
        holes.append((x_pos, -y_abs))

    return {
        "name": str(p["name"]),
        "ansatz_family": "DFM-1D Nx=34 Cross-Synthesized Two-Stage Erf + Decoupled Hermite-Y + End-Tapered Nanobeam Ladder",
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
    ar = t / (2.0 * r0)
    tol = 1e-6
    c2v = all(
        any(abs(hx - tx) < tol and abs(hy - ty) < tol for hx, hy in holes)
        for x, y in holes
        for tx, ty in ((-x, y), (x, -y), (-x, -y))
    )
    assert 20 <= len(holes) <= 300
    assert 2.0 * r0 >= 60.0
    assert w_min >= 40.0 and w_edge >= 40.0
    assert ar <= 2.80
    assert 140.0 <= t <= 180.0
    assert L <= 10000.0 and W <= 1200.0
    assert c2v
    print(
        f"VERIFIED {c1['name']}: N={len(holes)}, 2r0={2*r0:.2f}nm, t={t:.2f}nm, AR={ar:.4f}, "
        f"w_min={w_min:.3f}nm, w_edge={w_edge:.3f}nm, c2v={c2v}, deterministic=True"
    )
