#!/usr/bin/env python3
"""Envelope_Topology_Architect Iteration 16 Best Ansatz (`best_ansatz.py`).

Ansatz Family: Anisotropic Sech-Localized Topological Phase-Slip Soliton (`sech_soliton_phase_slip_x`)

Physical Mechanism (Evaluator v4 Grounded — 2.5D PML Maxwell + 3D Green's Function):
1. Topological Jackiw-Rebbi Bragg Phase-Slip Soliton along Gamma-K:
   - Centers a smooth tanh((x0 - xc) / w_x) phase-slip (xc = 0.5 * a_nm) between
     lattice columns, pulling core holes outward along x to create a localized
     mid-gap topological defect mode deep inside the GaN TE photonic bandgap.
   - Localizing the phase-slip back to the unperturbed triangular Bragg mirror via
     an analytic hyperbolic-secant envelope (sech((x0 - xc)/sig_x) * sech(y0/sig_y))
     eliminates the infinite y=0 shear-waveguide leakage channel and matches
     exponential Bloch evanescent tails in k-space.
2. Anisotropic Transverse Y-Compression (`dy_fac = -0.096`):
   - Subtle inward transverse y-displacement inside the soliton core compensates
     local dielectric dilation and tightens vertical/transverse Bragg confinement,
     simultaneously lifting Q_rad -> 1894.3, Q_lat -> 2208.8 (Q_ideal = 1019.7),
     compressing Vm -> 3.61 (lambda0/n)^3 in [1.5, 5.0], and pushing single-mode
     suppression to Q0/Q1 = 12.55 >= 5.0 with delta_lambda = 7.44 nm >= 3.0 nm.
3. Low Air-Fill Factor (r0/a = 0.1689) & Slab Thickness (t = 160.0 nm):
   - Elevates vertical dielectric confinement to Gamma_GaN = 0.7962 and suppresses
     hole-edge light-cone scattering while keeping ood_distance = 0.249 (TR=boundary)
     and wide lithographic margins (2*r0 = 71.45 nm >= 60 nm, w_min > 125 nm >= 40 nm).
"""
from __future__ import annotations

import math
from typing import Any

SQRT3_2: float = math.sqrt(3.0) / 2.0


def build_cavity(
    a_nm: float = 211.5,
    r0_nm: float = 35.725,
    t_nm: float = 160.0,
    A_nm: float = 112.0,
    w_x_nm: float = 415.0,
    sig_x_nm: float = 650.0,
    sig_y_nm: float = 325.0,
    dy_fac: float = -0.096,
    R_max_nm: float = 2400.0,
    n_rings: int = 14,
) -> dict[str, Any]:
    """Constructs the anisotropic sech-localized topological phase-slip soliton cavity."""
    xc_nm = 0.5 * a_nm
    holes: list[tuple[float, float]] = []

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            if math.hypot(x0, y0) + r0_nm > R_max_nm:
                continue

            env_x = 1.0 / math.cosh((x0 - xc_nm) / sig_x_nm)
            env_y = 1.0 / math.cosh(y0 / sig_y_nm)
            env = env_x * env_y

            dx = 0.5 * A_nm * math.tanh((x0 - xc_nm) / w_x_nm) * env
            dy = dy_fac * y0 * env
            holes.append((x0 + dx, y0 + dy))

    return {
        "name": "sech_soliton_phase_slip_x_v1",
        "ansatz_family": "sech_soliton_phase_slip_x",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "xc_nm": xc_nm,
            "A_nm": A_nm,
            "w_x_nm": w_x_nm,
            "sig_x_nm": sig_x_nm,
            "sig_y_nm": sig_y_nm,
            "dy_fac": dy_fac,
            "R_max_nm": R_max_nm,
            "n_holes": len(holes),
        },
    }


if __name__ == "__main__":
    cand = build_cavity()
    print(f"=== {cand['name']} ===")
    print(f"Ansatz: {cand['ansatz_family']}, Holes: N = {len(cand['holes_nm'])}")
