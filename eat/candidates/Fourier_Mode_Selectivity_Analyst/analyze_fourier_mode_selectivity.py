#!/usr/bin/env python3
"""Comprehensive Fourier-space mode selectivity analysis script.
Tests reciprocal-space radiation spectrum, mode spatial profiles,
and evaluates Official surrogate, E1, E3, E4, E6 on candidate geometry variations.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

# Add gemini-workspace to sys.path
repo_root = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_root))

from eat.eval import check_fabrication_gates, solve_envelope_and_physics
from eat.evaluators import (
    evaluator_e1_fdfd,
    evaluator_e2_coupled_mode,
    evaluator_e3_perturbation,
    evaluator_e4_gauss_bragg,
    evaluator_e6_regression,
    ensemble,
)

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_cavity(
    a_nm: float = 195.340,
    r0_nm: float = 39.00,
    t_nm: float = 150.0,
    A_nm: float = 168.50,
    sigmax_nm: float = 538.20,
    sigmay_nm: float = 493.40,
    p_power: float = 2.20,
    rs_nm: float = 725.0,
    ss_nm: float = 130.0,
    alpha: float = -0.235,
    # Secondary peripheral chirp parameters
    r_outer_leak_nm: float = 0.0,
    s_outer_leak_nm: float = 150.0,
    alpha_outer: float = 0.0,
    max_radius_nm: float = 2000.0,
) -> dict:
    holes: list[tuple[float, float]] = []
    n_rings = 12

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u_core = A_nm * s * math.exp(-(s ** p_power))

                # Directional leak channel 1 (dipole mode sink at rs)
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak = math.exp(-(((r0 - rs_nm) / ss_nm) ** 2))
                mod = 1.0 + alpha * cos2_theta * w_leak

                # Optional secondary directional leak channel at r_outer_leak
                if r_outer_leak_nm > 0 and abs(alpha_outer) > 1e-5:
                    w_leak2 = math.exp(-(((r0 - r_outer_leak_nm) / s_outer_leak_nm) ** 2))
                    mod += alpha_outer * cos2_theta * w_leak2

                u = u_core * mod
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def analyze_geometry(design: dict, label: str = "") -> dict:
    ok, msg, geom = check_fabrication_gates(design)
    if not ok:
        print(f"[{label}] GATE VIOLATION: {msg}", flush=True)
        return {"gate_ok": False, "msg": msg}

    holes = [(float(h[0]), float(h[1])) for h in design["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)

    # 1. Official surrogate (instant: ~0.05s)
    t0 = time.perf_counter()
    res_off = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
    t_off = time.perf_counter() - t0

    # 2. E4 Gauss-Bragg (instant: ~0.05s)
    t0 = time.perf_counter()
    res_e4 = evaluator_e4_gauss_bragg.predict(design, mc_seeds=1)
    t_e4 = time.perf_counter() - t0

    # 3. E6 Regression (instant: ~0.05s)
    t0 = time.perf_counter()
    res_e6 = evaluator_e6_regression.predict(design)
    t_e6 = time.perf_counter() - t0

    # 4. E3 Perturbation (~0.4s)
    t0 = time.perf_counter()
    res_e3 = evaluator_e3_perturbation.predict(design, n_mc=1)
    t_e3 = time.perf_counter() - t0

    # 5. E1 2D FDFD (~6s)
    t0 = time.perf_counter()
    res_e1 = evaluator_e1_fdfd.predict(design, num_mc_seeds=1)
    t_e1 = time.perf_counter() - t0

    # 6. E2 Coupled Mode (~2s)
    t0 = time.perf_counter()
    res_e2 = evaluator_e2_coupled_mode.predict(design, n_mc_seeds=1)
    t_e2 = time.perf_counter() - t0

    # Compile raw predictions
    preds = {
        "eat_eval_official": {
            "Q_ideal": res_off["q_ideal"],
            "Vm": res_off["vm_norm"],
            "Q0_over_Q1": res_off["q0_over_q1"],
            "Gamma": res_off["gamma_gan"],
            "delta_lambda": res_off["delta_lambda_nm"],
        },
        "evaluator_e1_fdfd": {
            "Q_ideal": res_e1.get("Q_ideal"),
            "Vm": res_e1.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e1.get("Q0_over_Q1"),
            "Gamma": res_e1.get("Gamma_GaN"),
            "delta_lambda": res_e1.get("delta_lambda_nm"),
        },
        "evaluator_e2_coupled_mode": {
            "Q_ideal": res_e2.get("Q_ideal"),
            "Vm": res_e2.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e2.get("Q0_over_Q1"),
            "Gamma": res_e2.get("Gamma_GaN"),
            "delta_lambda": res_e2.get("delta_lambda_nm"),
        },
        "evaluator_e3_perturbation": {
            "Q_ideal": res_e3.get("Q_ideal"),
            "Vm": res_e3.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e3.get("Q0_over_Q1"),
            "Gamma": res_e3.get("Gamma_GaN"),
            "delta_lambda": res_e3.get("delta_lambda_nm"),
        },
        "evaluator_e4_gauss_bragg": {
            "Q_ideal": res_e4.get("Q_ideal"),
            "Vm": res_e4.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e4.get("Q0_over_Q1"),
            "Gamma": res_e4.get("Gamma_GaN"),
            "delta_lambda": res_e4.get("delta_lambda_nm"),
        },
        "evaluator_e6_regression": {
            "Q_ideal": res_e6.get("Q_ideal"),
            "Vm": res_e6.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e6.get("Q0_over_Q1"),
            "Gamma": res_e6.get("Gamma_GaN"),
            "delta_lambda": res_e6.get("delta_lambda_nm"),
        },
    }

    # Ensemble aggregation
    weights_map = ensemble.load_weights(repo_root)
    ensemble_values = {}
    for m in ("Q_ideal", "Vm", "Q0_over_Q1", "Gamma", "delta_lambda"):
        w_map = weights_map.get(m, {})
        pred_val, _ = ensemble.compute_ensemble_prediction(m, w_map, preds)
        ensemble_values[m] = pred_val

    # Score calculation (nominal with retention=0.85, vm_shift=0.12, cm_drift=0.20)
    q_ideal = ensemble_values["Q_ideal"]
    vm = ensemble_values["Vm"]
    q_ratio = ensemble_values["Q0_over_Q1"]
    gamma = ensemble_values["Gamma"]
    dlam = ensemble_values["delta_lambda"]
    q_retention = 0.85
    max_vm_shift = 0.12
    max_cm_drift = 0.20
    q_robust = q_ideal * q_retention

    f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_ideal) / 100.0)))
    f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_robust) / 100.0))) * min(1.15, q_retention / 0.30)
    if 1.5 <= vm <= 5.0:
        f_vm = 1.0 + 0.12 * math.exp(-((vm - 2.6) / 1.1) ** 2)
    elif vm < 1.5:
        f_vm = max(0.25, vm / 1.5)
    else:
        f_vm = max(0.20, 5.0 / vm)
    f_stability = 1.0
    f_single_mode = min(1.20, q_ratio / 5.0) * min(1.10, dlam / 3.0)
    f_gamma = min(1.10, gamma / 0.80) if gamma >= 0.80 else max(0.25, (gamma / 0.80) ** 2)
    nominal_score = 0.55 * (0.45 * f_q_ideal + 0.55 * f_q_robust) * f_vm * f_stability * f_single_mode * f_gamma

    summary = {
        "label": label,
        "gate_ok": True,
        "w_min_nm": geom["w_min_nm"],
        "nominal_score": nominal_score,
        "Vm_ens": vm,
        "Q0_over_Q1_ens": q_ratio,
        "Q_ideal_ens": q_ideal,
        "f_vm": f_vm,
        "f_single_mode": f_single_mode,
        "raw_q0q1": {
            "off": res_off["q0_over_q1"],
            "e1": res_e1.get("Q0_over_Q1"),
            "e2": res_e2.get("Q0_over_Q1"),
            "e4": res_e4.get("Q0_over_Q1"),
            "e6": res_e6.get("Q0_over_Q1"),
        },
        "raw_vm": {
            "off": res_off["vm_norm"],
            "e1": res_e1.get("Vm_over_lambda_n_cubed"),
            "e2": res_e2.get("Vm_over_lambda_n_cubed"),
            "e3": res_e3.get("Vm_over_lambda_n_cubed"),
            "e4": res_e4.get("Vm_over_lambda_n_cubed"),
        },
        "off_detail": {
            "q_rad": res_off["q_rad"],
            "q_lat": res_off["q_lat"],
        },
    }

    print(f"[{label}] SCORE={nominal_score:.6f} | Vm={vm:.3f} (off={res_off['vm_norm']:.2f}, e3={res_e3.get('Vm_over_lambda_n_cubed'):.2f}, e4={res_e4.get('Vm_over_lambda_n_cubed'):.2f}) | Q0/Q1={q_ratio:.3f} (off={res_off['q0_over_q1']:.2f}, e1={res_e1.get('Q0_over_Q1'):.2f}, e4={res_e4.get('Q0_over_Q1'):.2f}, e6={res_e6.get('Q0_over_Q1'):.2f}) | Q_ideal={q_ideal:.1f}", flush=True)
    return summary


if __name__ == "__main__":
    print("=== Step 1: Baseline Iteration 6 Candidate Re-Check ===", flush=True)
    baseline = make_cavity()
    analyze_geometry(baseline, "Baseline Iter 6")
