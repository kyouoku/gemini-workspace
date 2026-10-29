#!/usr/bin/env python3
"""Comprehensive fast sweep of Families A, B, and C for GaN Uniform-Hole Micro-Oscillator.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def eval_fast(design: dict[str, Any], full_mc: bool = False) -> tuple[float, dict[str, Any]]:
    """Fast two-tier evaluation."""
    ok, msg, geom_meta = official_eval.check_fabrication_gates(design)
    if not ok:
        return 0.0, {"error": msg}

    holes = [(float(h[0]), float(h[1])) for h in design["holes_nm"]]
    r0 = geom_meta["r0_nm"]
    t_nm = geom_meta["t_nm"]
    a_eff = geom_meta["a_eff_nm"]

    ideal = official_eval.solve_envelope_and_physics(holes, [r0] * len(holes), t_nm, a_eff)
    q_ideal = ideal["q_ideal"]
    vm = ideal["vm_norm"]

    if not full_mc and (q_ideal < 400.0 or vm < 1.2 or vm > 6.0):
        # Quick proxy score without 8 MC trials
        f_q = math.log10(max(120.0, q_ideal) / 100.0)
        f_vm = 1.0 if 1.5 <= vm <= 5.0 else (vm / 1.5 if vm < 1.5 else 5.0 / vm)
        proxy_score = 0.55 * f_q * f_vm * (ideal["gamma_gan"] / 0.80)
        return proxy_score, {**geom_meta, **ideal, "full_mc": False}

    # Run full official surrogate
    score, metrics = official_eval.evaluate_surrogate(design, geom_meta)
    metrics["full_mc"] = True
    return score, metrics


# ==============================================================================
# FAMILY A: Adiabatic Shifting / Defect Modulation
# ==============================================================================
def build_family_a_defect_shift(
    a_nm: float = 175.0,
    r0_nm: float = 46.0,
    t_nm: float = 150.0,
    n_missing: int = 1,          # Missing holes along y=0 (1=L1, 3=L3, 0=none)
    shift_x_nm: float = 20.0,    # Outward shift of border holes along x
    shift_y_nm: float = 15.0,    # Outward shift of adjacent rows along y
    sigma_x_nm: float = 400.0,   # Gaussian decay length of shifts
    max_radius_nm: float = 2000.0,
) -> dict[str, Any]:
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            # Check missing holes along central row
            if n == 0 and abs(m) < (n_missing + 1) // 2:
                continue

            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            # Modulate positions
            dx = 0.0
            dy = 0.0

            # If along central row (n == 0): shift outward along x
            if n == 0 and abs(x0) > 1e-4:
                sign_x = 1.0 if x0 > 0 else -1.0
                dx = sign_x * shift_x_nm * math.exp(-((abs(x0) / sigma_x_nm) ** 2))

            # If adjacent rows (n == 1 or n == -1): shift outward in y
            if abs(n) == 1:
                sign_y = 1.0 if y0 > 0 else -1.0
                dy = sign_y * shift_y_nm * math.exp(-((abs(x0) / sigma_x_nm) ** 2))

            x = round(x0 + dx, 4)
            y = round(y0 + dy, 4)
            holes.append((x, y))

    return {
        "name": f"FamilyA_L{n_missing}_sx{shift_x_nm}_sy{shift_y_nm}_sig{sigma_x_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


# ==============================================================================
# FAMILY B: Bichromatic / Moiré Modulation
# ==============================================================================
def build_family_b_moire(
    a_nm: float = 175.0,
    r0_nm: float = 46.0,
    t_nm: float = 150.0,
    moire_mismatch: float = 0.05,  # Ratio delta_a / a
    moire_depth_nm: float = 25.0,  # Peak shift amplitude
    sigma_r_nm: float = 600.0,     # Spatial extent of Moiré envelope
    max_radius_nm: float = 2000.0,
) -> dict[str, Any]:
    holes = []
    n_rings = 12
    # Wavevector mismatch creates beat wavelength Lambda = a / mismatch
    lambda_moire = a_nm / max(1e-4, moire_mismatch)
    k_moire = 2.0 * math.pi / lambda_moire

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            # Moiré displacement field: smooth periodic displacement enveloped by Gaussian
            env = math.exp(-((r0 / sigma_r_nm) ** 2))
            # Displace outward/inward based on Moiré beat phase
            phase = k_moire * r0
            dr = moire_depth_nm * math.sin(phase) * env
            if r0 > 1e-4:
                x = x0 + dr * (x0 / r0)
                y = y0 + dr * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"FamilyB_Moire_mis{moire_mismatch}_depth{moire_depth_nm}_sig{sigma_r_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


# ==============================================================================
# FAMILY C: Heterostructure / Graded Lattice Modulation
# ==============================================================================
def build_family_c_heterostructure(
    a_mirror_nm: float = 175.0,
    a_core_nm: float = 188.0,      # Expanded pitch at core
    r0_nm: float = 48.0,
    t_nm: float = 150.0,
    sigma_trans_nm: float = 500.0, # Transition radius
    max_radius_nm: float = 2000.0,
) -> dict[str, Any]:
    holes = []
    n_rings = 12
    # Graded radial coordinate: r_new = r0 * (1 + delta * exp(-r^2 / 2*sig^2))
    delta_a = (a_core_nm - a_mirror_nm) / a_mirror_nm

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_mirror_nm * (m + 0.5 * n)
            y0 = a_mirror_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            scale = 1.0 + delta_a * math.exp(-((r0 / sigma_trans_nm) ** 2))
            x = x0 * scale
            y = y0 * scale

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"FamilyC_Hetero_core{a_core_nm}_sig{sigma_trans_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def run_sweeps():
    print("=== Starting Fast Parameter Sweeps ===")
    start_time = time.time()
    best_overall_score = -1.0
    best_overall_metrics: dict[str, Any] = {}
    best_overall_design: dict[str, Any] = {}

    tested_count = 0
    passed_gate_count = 0

    # Sweep Family A
    print("\n--- Sweeping Family A: Defect + Adiabatic Shifts ---")
    for n_miss in [0, 1, 3]:
        for a in [170.0, 175.0, 180.0, 190.0]:
            for r0 in [42.0, 46.0, 49.0, 52.0]:
                for sx in [0.0, 15.0, 30.0]:
                    for sy in [0.0, 10.0, 20.0]:
                        for sig in [300.0, 500.0]:
                            tested_count += 1
                            d = build_family_a_defect_shift(
                                a_nm=a, r0_nm=r0, n_missing=n_miss,
                                shift_x_nm=sx, shift_y_nm=sy, sigma_x_nm=sig
                            )
                            score, m = eval_fast(d, full_mc=False)
                            if score > 0.0:
                                passed_gate_count += 1
                                if score > best_overall_score:
                                    # Run full surrogate
                                    full_score, full_m = eval_fast(d, full_mc=True)
                                    if full_score > best_overall_score:
                                        best_overall_score = full_score
                                        best_overall_metrics = full_m
                                        best_overall_design = d
                                        print(f"  [NEW BEST FamA] SCORE={full_score:.6f} | Q_ideal={full_m['Q_ideal']:.1f} | Q_rob={full_m['Q_robust_sigma3nm']:.1f} | Vm={full_m['Vm_lambda_n3']:.3f} | {d['name']}")

    # Sweep Family B
    print("\n--- Sweeping Family B: Bichromatic / Moiré Modulation ---")
    for a in [175.0, 185.0, 195.0]:
        for r0 in [44.0, 48.0, 50.0]:
            for mis in [0.03, 0.06, 0.10]:
                for depth in [10.0, 25.0, 40.0]:
                    for sig in [400.0, 700.0]:
                        tested_count += 1
                        d = build_family_b_moire(
                            a_nm=a, r0_nm=r0, moire_mismatch=mis,
                            moire_depth_nm=depth, sigma_r_nm=sig
                        )
                        score, m = eval_fast(d, full_mc=False)
                        if score > 0.0:
                            passed_gate_count += 1
                            if score > best_overall_score:
                                full_score, full_m = eval_fast(d, full_mc=True)
                                if full_score > best_overall_score:
                                    best_overall_score = full_score
                                    best_overall_metrics = full_m
                                    best_overall_design = d
                                    print(f"  [NEW BEST FamB] SCORE={full_score:.6f} | Q_ideal={full_m['Q_ideal']:.1f} | Q_rob={full_m['Q_robust_sigma3nm']:.1f} | Vm={full_m['Vm_lambda_n3']:.3f} | {d['name']}")

    # Sweep Family C
    print("\n--- Sweeping Family C: Graded Heterostructure Modulation ---")
    for a_m in [175.0, 185.0, 195.0]:
        for delta in [0.03, 0.06, 0.10, 0.15]:
            a_c = round(a_m * (1.0 + delta), 2)
            for r0 in [44.0, 48.0, 50.0]:
                for sig in [350.0, 550.0, 750.0]:
                    tested_count += 1
                    d = build_family_c_heterostructure(
                        a_mirror_nm=a_m, a_core_nm=a_c, r0_nm=r0,
                        sigma_trans_nm=sig
                    )
                    score, m = eval_fast(d, full_mc=False)
                    if score > 0.0:
                        passed_gate_count += 1
                        if score > best_overall_score:
                            full_score, full_m = eval_fast(d, full_mc=True)
                            if full_score > best_overall_score:
                                best_overall_score = full_score
                                best_overall_metrics = full_m
                                best_overall_design = d
                                print(f"  [NEW BEST FamC] SCORE={full_score:.6f} | Q_ideal={full_m['Q_ideal']:.1f} | Q_rob={full_m['Q_robust_sigma3nm']:.1f} | Vm={full_m['Vm_lambda_n3']:.3f} | {d['name']}")

    elapsed = time.time() - start_time
    print(f"\n=== Sweep Finished in {elapsed:.1f}s ===")
    print(f"Total tested: {tested_count}, Passed gates: {passed_gate_count}")
    print(f"BEST OVERALL SCORE: {best_overall_score:.6f}")
    print("BEST METRICS:")
    for k, v in best_overall_metrics.items():
        print(f"  {k}: {v}")
    print(f"BEST DESIGN NAME: {best_overall_design.get('name')}")


if __name__ == "__main__":
    run_sweeps()
