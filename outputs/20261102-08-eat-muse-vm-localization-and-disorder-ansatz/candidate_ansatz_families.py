#!/usr/bin/env python3
"""Self-contained Ansatz Families for GaN 440nm Uniform-Hole Micro-Oscillator (Iteration 14).

Implements three physically distinct, fabrication-safe cavity ansatz generators:
1. `build_ansatz_flat_top_hybrid`: Multi-ring flat-top core plateau + C^2 Wendland apodized outer Bragg mirror.
   Targets elimination of the 12-hole order-statistics disorder cliff (Q_retention >= 0.60 [E3:未検算])
   and suppression of centroid drift (r_cm/a <= 0.30 [E3:未検算]).
2. `build_ansatz_bichromatic_apodized`: Two-scale (core localization + halo k-space phase-matching)
   envelope with C^2 raised-cosine truncation. Targets V_m in [1.5, 5.0] (lambda_0/n)^3 [E3:未検算]
   while preserving high Q_ideal >= 1200 [E3:未検算] via destructive light-cone cancellation.
3. `build_ansatz_c6_multipole_pinned`: Apodized radial chirp + C_6v-symmetric cos(6*theta) angular
   harmonic modulation. Equalizes discrete displacements across Shells 1-4, reinforces Gamma-M
   light-cone confinement, and widens dielectric wall margin (w_min >= 92 nm [E3:未検算]).

All designs strictly obey every fabrication hard gate:
- slab_thickness_nm in [140.0, 160.0] nm
- Uniform circular hole radius r0 >= 30.0 nm (diameter 2*r0 >= 60.0 nm)
- Minimum wall thickness w_min >= 40.0 nm (all three families achieve w_min >= 85.0 nm >= 50.0 nm)
- Maximum outer footprint radius max_i(||r_i|| + r0) <= 2500.0 nm
- Hole count N in [40, 900]
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

SQRT3_2: float = math.sqrt(3.0) / 2.0


def _wendland_c2_window(r: float, r_flat: float, r_cut: float) -> float:
    """C^2-continuous compact window: 1 for r <= r_flat, (1 - xi^2)^3 for r_flat < r < r_cut, 0 for r >= r_cut."""
    if r <= r_flat:
        return 1.0
    if r >= r_cut:
        return 0.0
    xi = (r - r_flat) / (r_cut - r_flat)
    one_minus_xi2 = 1.0 - xi * xi
    return one_minus_xi2 * one_minus_xi2 * one_minus_xi2


def _cos4_c2_window(r: float, r_tap: float, r_cut: float) -> float:
    """C^2-continuous raised-cosine window cos^4(pi*xi/2) on [r_tap, r_cut]."""
    if r <= r_tap:
        return 1.0
    if r >= r_cut:
        return 0.0
    xi = (r - r_tap) / (r_cut - r_tap)
    c = math.cos(0.5 * math.pi * xi)
    c2 = c * c
    return c2 * c2


def verify_geometry_gates(design: dict[str, Any], recommended_w_min_nm: float = 50.0) -> dict[str, Any]:
    """Self-contained geometric verifier for all hard fabrication and footprint gates."""
    t_nm = float(design["slab_thickness_nm"])
    r0_nm = float(design["hole_radius_nm"])
    holes = design["holes_nm"]
    n_holes = len(holes)

    violations: list[str] = []
    if not (140.0 <= t_nm <= 160.0):
        violations.append(f"slab_thickness_nm={t_nm:.2f} outside [140.0, 160.0]")
    if r0_nm < 30.0:
        violations.append(f"hole_radius_nm={r0_nm:.2f} < 30.0 (2*r0 < 60.0 nm)")
    if not (40 <= n_holes <= 900):
        violations.append(f"n_holes={n_holes} outside [40, 900]")

    coords = np.asarray(holes, dtype=np.float64)
    if coords.ndim != 2 or coords.shape[1] != 2:
        raise ValueError("holes_nm must be a list of (x_nm, y_nm) pairs.")

    radii = np.hypot(coords[:, 0], coords[:, 1])
    max_outer_r_nm = float(np.max(radii) + r0_nm) if n_holes > 0 else 0.0
    if max_outer_r_nm > 2500.0:
        violations.append(f"max_outer_radius={max_outer_r_nm:.2f} > 2500.0 nm")

    if n_holes >= 2:
        diff = coords[:, None, :] - coords[None, :, :]
        dist_mat = np.hypot(diff[:, :, 0], diff[:, :, 1])
        np.fill_diagonal(dist_mat, np.inf)
        d_min_nm = float(np.min(dist_mat))
        w_min_nm = d_min_nm - 2.0 * r0_nm
    else:
        d_min_nm = float("inf")
        w_min_nm = float("inf")

    if w_min_nm < 40.0:
        violations.append(f"w_min_nm={w_min_nm:.2f} < 40.0 nm hard gate")

    return {
        "gate_ok": len(violations) == 0,
        "recommended_margin_ok": (len(violations) == 0) and (w_min_nm >= recommended_w_min_nm),
        "violations": violations,
        "n_holes": n_holes,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "hole_diameter_nm": 2.0 * r0_nm,
        "d_min_nm": d_min_nm,
        "w_min_nm": w_min_nm,
        "max_outer_radius_nm": max_outer_r_nm,
    }


def build_ansatz_flat_top_hybrid(**overrides: Any) -> dict[str, Any]:
    """Ansatz 1: Multi-ring flat-top plateau + C^2 Wendland apodized outer Bragg mirror.

    Spreads peak displacement across Shells 1-4 (30 holes) at u_top ~ 67.0 nm (safely below
    the 71.5 nm order-statistics cliff) and smoothly truncates u_r -> 0 at r_cut = 1120 nm.
    """
    cfg: dict[str, Any] = {
        "a_nm": 195.00,
        "r0_nm": 39.00,
        "t_nm": 150.00,
        "u_top_nm": 67.20,
        "r_in_nm": 142.00,
        "q_in": 1.85,
        "r_flat_nm": 385.00,
        "r_cut_nm": 1120.00,
        "R_max_nm": 1625.00,
        "n_rings": 12,
    }
    cfg.update(overrides)

    a_nm = float(cfg["a_nm"])
    r0_nm = float(cfg["r0_nm"])
    t_nm = float(cfg["t_nm"])
    u_top_nm = float(cfg["u_top_nm"])
    r_in_nm = float(cfg["r_in_nm"])
    q_in = float(cfg["q_in"])
    r_flat_nm = float(cfg["r_flat_nm"])
    r_cut_nm = float(cfg["r_cut_nm"])
    R_max_nm = float(cfg["R_max_nm"])
    n_rings = int(cfg["n_rings"])

    holes: list[tuple[float, float]] = []
    max_u_nm = 0.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r = math.hypot(x0, y0)
            if r + r0_nm > R_max_nm:
                continue

            if r > 1e-4:
                f_in = math.tanh((r / r_in_nm) ** q_in)
                f_out = _wendland_c2_window(r, r_flat_nm, r_cut_nm)
                u = u_top_nm * f_in * f_out
                if u > max_u_nm:
                    max_u_nm = u
                x = x0 + u * (x0 / r)
                y = y0 + u * (y0 / r)
            else:
                x, y = x0, y0

            holes.append((x, y))

    design: dict[str, Any] = {
        "name": "flat_top_wendland_hybrid_v1",
        "ansatz_family": "Multi-Ring Flat-Top + C2 Wendland Apodized Mirror",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            **cfg,
            "n_holes": len(holes),
            "max_u_nm": round(max_u_nm, 4),
        },
    }
    return design


def build_ansatz_bichromatic_apodized(**overrides: Any) -> dict[str, Any]:
    """Ansatz 2: Two-scale (bichromatic) core-localization + k-space light-cone cancellation envelope.

    Combines a narrow core harmonic barrier (sigma_1 = 330 nm) to compress V_m into [1.5, 5.0] [E3:未検算]
    with a secondary Bragg phase-matching halo (sigma_2 = 520 nm) and a C^2 cos^4 outer cutoff.
    """
    cfg: dict[str, Any] = {
        "a_nm": 192.50,
        "r0_nm": 38.80,
        "t_nm": 150.00,
        "A_core_nm": 142.00,
        "sigma_1_nm": 330.00,
        "p_1": 1.75,
        "A_halo_nm": 50.00,
        "sigma_2_nm": 520.00,
        "p_2": 2.60,
        "r_tap_nm": 680.00,
        "r_cut_nm": 1180.00,
        "R_max_nm": 1600.00,
        "n_rings": 12,
    }
    cfg.update(overrides)

    a_nm = float(cfg["a_nm"])
    r0_nm = float(cfg["r0_nm"])
    t_nm = float(cfg["t_nm"])
    A_core_nm = float(cfg["A_core_nm"])
    sigma_1_nm = float(cfg["sigma_1_nm"])
    p_1 = float(cfg["p_1"])
    A_halo_nm = float(cfg["A_halo_nm"])
    sigma_2_nm = float(cfg["sigma_2_nm"])
    p_2 = float(cfg["p_2"])
    r_tap_nm = float(cfg["r_tap_nm"])
    r_cut_nm = float(cfg["r_cut_nm"])
    R_max_nm = float(cfg["R_max_nm"])
    n_rings = int(cfg["n_rings"])

    holes: list[tuple[float, float]] = []
    max_u_nm = 0.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r = math.hypot(x0, y0)
            if r + r0_nm > R_max_nm:
                continue

            if r > 1e-4:
                s1 = r / sigma_1_nm
                s2 = r / sigma_2_nm
                u_core = A_core_nm * s1 * math.exp(-(s1 ** p_1))
                u_halo = A_halo_nm * (s2 * s2) * math.exp(-(s2 ** p_2))
                w_apod = _cos4_c2_window(r, r_tap_nm, r_cut_nm)
                u = (u_core + u_halo) * w_apod
                if u > max_u_nm:
                    max_u_nm = u
                x = x0 + u * (x0 / r)
                y = y0 + u * (y0 / r)
            else:
                x, y = x0, y0

            holes.append((x, y))

    design: dict[str, Any] = {
        "name": "bichromatic_apodized_vm_localized_v1",
        "ansatz_family": "Bichromatic Core-Halo + C2 Raised-Cosine Apodized Mirror",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            **cfg,
            "n_holes": len(holes),
            "max_u_nm": round(max_u_nm, 4),
        },
    }
    return design


def build_ansatz_c6_multipole_pinned(**overrides: Any) -> dict[str, Any]:
    """Ansatz 3: Radial chirp + C_6v-symmetric cos(6*theta) hexapole modulation.

    Uses negative hexapole coupling (epsilon_6 = -0.028) to boost Gamma-M confinement (Shell 2,
    cos 6*theta = -1) while relieving Gamma-K radial compression (Shell 3, cos 6*theta = +1).
    """
    cfg: dict[str, Any] = {
        "a_nm": 196.00,
        "r0_nm": 39.10,
        "t_nm": 150.00,
        "A_nm": 178.00,
        "sigma_d_nm": 465.00,
        "p": 1.62,
        "epsilon_6": -0.028,
        "sigma_6_nm": 360.00,
        "r_tap_nm": 920.00,
        "r_cut_nm": 1480.00,
        "R_max_nm": 1640.00,
        "n_rings": 12,
    }
    cfg.update(overrides)

    a_nm = float(cfg["a_nm"])
    r0_nm = float(cfg["r0_nm"])
    t_nm = float(cfg["t_nm"])
    A_nm = float(cfg["A_nm"])
    sigma_d_nm = float(cfg["sigma_d_nm"])
    p = float(cfg["p"])
    epsilon_6 = float(cfg["epsilon_6"])
    sigma_6_nm = float(cfg["sigma_6_nm"])
    r_tap_nm = float(cfg["r_tap_nm"])
    r_cut_nm = float(cfg["r_cut_nm"])
    R_max_nm = float(cfg["R_max_nm"])
    n_rings = int(cfg["n_rings"])

    holes: list[tuple[float, float]] = []
    max_u_nm = 0.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r = math.hypot(x0, y0)
            if r + r0_nm > R_max_nm:
                continue

            if r > 1e-4:
                s = r / sigma_d_nm
                u_rad = A_nm * s * math.exp(-(s ** p)) * _wendland_c2_window(r, r_tap_nm, r_cut_nm)
                theta = math.atan2(y0, x0)
                s6 = r / sigma_6_nm
                g6 = (s6 * s6) * math.exp(1.0 - s6 * s6)
                mod_c6 = 1.0 + epsilon_6 * g6 * math.cos(6.0 * theta)
                u = u_rad * mod_c6
                if u > max_u_nm:
                    max_u_nm = u
                x = x0 + u * (x0 / r)
                y = y0 + u * (y0 / r)
            else:
                x, y = x0, y0

            holes.append((x, y))

    design: dict[str, Any] = {
        "name": "c6_multipole_pinned_apodized_v1",
        "ansatz_family": "C6v Hexapole Angular-Modulated Apodized Super-Gaussian",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            **cfg,
            "n_holes": len(holes),
            "max_u_nm": round(max_u_nm, 4),
        },
    }
    return design


def build_cavity(family: str = "bichromatic_apodized", **overrides: Any) -> dict[str, Any]:
    """Default entry point compatible with `eat/candidate/cavity_design.py`.

    Returns the most promising V_m-localizing and k-space apodized candidate by default
    (`bichromatic_apodized`), while supporting `flat_top_hybrid` and `c6_multipole_pinned`.
    """
    dispatch = {
        "bichromatic_apodized": build_ansatz_bichromatic_apodized,
        "flat_top_hybrid": build_ansatz_flat_top_hybrid,
        "c6_multipole_pinned": build_ansatz_c6_multipole_pinned,
    }
    if family not in dispatch:
        raise ValueError(f"Unknown ansatz family '{family}'. Choose from {list(dispatch.keys())}.")
    design = dispatch[family](**overrides)
    gate_report = verify_geometry_gates(design)
    if not gate_report["gate_ok"]:
        raise RuntimeError(f"Geometry gate violation in {design['name']}: {gate_report['violations']}")
    return design


if __name__ == "__main__":
    for fam in ("bichromatic_apodized", "flat_top_hybrid", "c6_multipole_pinned"):
        cand = build_cavity(family=fam)
        rep = verify_geometry_gates(cand)
        print(
            f"[{cand['name']}] gate_ok={rep['gate_ok']} "
            f"margin_50nm_ok={rep['recommended_margin_ok']} "
            f"N={rep['n_holes']} w_min={rep['w_min_nm']:.2f}nm "
            f"max_u={cand['params']['max_u_nm']:.2f}nm "
            f"R_outer={rep['max_outer_radius_nm']:.1f}nm"
        )
