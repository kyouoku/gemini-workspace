#!/usr/bin/env python3
"""Batch 2: Deeper Single-Stage and Dual-Stage Outer Conduit Exploration.

Tests:
1. Pushing single-stage cos^4(theta) deeper: A_out1 in [-80, -85, -90, -95] nm.
2. Introducing Stage 2 conduit (r_out2 ~ 1580-1650 nm) with cos^4(theta).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_candidate_cavity(
    *,
    a_nm: float = 195.340,
    r0_nm: float = 39.00,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    A_core: float = 168.50,
    sigmax: float = 538.20,
    sigmay: float = 493.40,
    p_core: float = 2.20,
    # Intermediate sink
    rs_in: float = 725.0,
    ss_in: float = 130.0,
    alpha_in: float = -0.235,
    cos_power_in: int = 2,
    # Outer conduit stage 1
    A_out1: float = -75.0,
    r_out1: float = 1420.0,
    s_out1: float = 210.0,
    p_out1: float = 2.0,
    cos_power_out1: int = 4,
    # Outer conduit stage 2 (optional)
    A_out2: float = 0.0,
    r_out2: float = 1580.0,
    s_out2: float = 180.0,
    p_out2: float = 2.0,
    cos_power_out2: int = 4,
    name: str = "conduit_candidate",
) -> dict[str, Any]:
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
                # 1. Core anisotropic envelope
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))

                # 2. Intermediate dipole mode sink
                cos_theta_sq = (x0 * x0) / (r0 * r0)
                if cos_power_in == 2:
                    ang_in = cos_theta_sq
                elif cos_power_in == 4:
                    ang_in = cos_theta_sq * cos_theta_sq
                else:
                    ang_in = cos_theta_sq ** (cos_power_in / 2.0)

                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * ang_in * w_leak_in)

                # 3. Decoupled outer directional conduit stage 1
                if cos_power_out1 == 2:
                    ang_out1 = cos_theta_sq
                elif cos_power_out1 == 4:
                    ang_out1 = cos_theta_sq * cos_theta_sq
                else:
                    ang_out1 = cos_theta_sq ** (cos_power_out1 / 2.0)

                s_o1 = (r0 - r_out1) / s_out1
                u_out1 = A_out1 * ang_out1 * math.exp(-(abs(s_o1) ** p_out1))

                # 4. Decoupled outer directional conduit stage 2
                u_out2 = 0.0
                if abs(A_out2) > 1e-6:
                    if cos_power_out2 == 2:
                        ang_out2 = cos_theta_sq
                    elif cos_power_out2 == 4:
                        ang_out2 = cos_theta_sq * cos_theta_sq
                    else:
                        ang_out2 = cos_theta_sq ** (cos_power_out2 / 2.0)
                    s_o2 = (r0 - r_out2) / s_out2
                    u_out2 = A_out2 * ang_out2 * math.exp(-(abs(s_o2) ** p_out2))

                # Total radial displacement (zero azimuthal shear)
                u_total = u1 + u_out1 + u_out2
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def evaluate_cand(cand: dict[str, Any]) -> tuple[float, dict[str, Any], bool, str]:
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return 0.0, {}, False, msg

    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    return score, metrics, True, "OK"


def run_batch_2():
    configs = [
        # Deepening single stage cos4
        {"name": "cos4_A-80", "A_out1": -80.0, "r_out1": 1420.0, "s_out1": 210.0, "A_out2": 0.0},
        {"name": "cos4_A-85", "A_out1": -85.0, "r_out1": 1420.0, "s_out1": 210.0, "A_out2": 0.0},
        {"name": "cos4_A-90", "A_out1": -90.0, "r_out1": 1420.0, "s_out1": 210.0, "A_out2": 0.0},
        # Dual-stage: stage 1 at 1380-1420, stage 2 at 1580-1650
        {"name": "dual_cos4_A60_A30_r1420_1580", "A_out1": -60.0, "r_out1": 1420.0, "s_out1": 200.0, "A_out2": -30.0, "r_out2": 1580.0, "s_out2": 180.0},
        {"name": "dual_cos4_A70_A30_r1420_1580", "A_out1": -70.0, "r_out1": 1420.0, "s_out1": 200.0, "A_out2": -30.0, "r_out2": 1580.0, "s_out2": 180.0},
        {"name": "dual_cos4_A70_A40_r1420_1600", "A_out1": -70.0, "r_out1": 1420.0, "s_out1": 200.0, "A_out2": -40.0, "r_out2": 1600.0, "s_out2": 180.0},
        {"name": "dual_cos4_A60_A40_r1380_1580", "A_out1": -60.0, "r_out1": 1380.0, "s_out1": 200.0, "A_out2": -40.0, "r_out2": 1580.0, "s_out2": 180.0},
        {"name": "dual_cos4_A70_A50_r1380_1600", "A_out1": -70.0, "r_out1": 1380.0, "s_out1": 200.0, "A_out2": -50.0, "r_out2": 1600.0, "s_out2": 180.0},
    ]

    print(f"=== Starting Batch 2 ({len(configs)} configs) ===")
    results = []

    for cfg in configs:
        t0 = time.time()
        cand = build_candidate_cavity(**cfg)
        score, metrics, ok, msg = evaluate_cand(cand)
        dt = time.time() - t0
        
        q0_q1 = metrics.get("Q0_over_Q1", 0.0)
        vm = metrics.get("Vm_lambda_n3", 0.0)
        q_id = metrics.get("Q_ideal", 0.0)
        q_rob = metrics.get("Q_robust_sigma3nm", 0.0)
        w_min = metrics.get("w_min_nm", 0.0)
        raw_q0q1 = {k: v.get("Q0_over_Q1") for k, v in metrics.get("raw_predictions", {}).items() if "Q0_over_Q1" in v}
        
        res = {
            "name": cfg["name"],
            "score": score,
            "Q0_over_Q1": q0_q1,
            "Vm": vm,
            "Q_ideal": q_id,
            "Q_robust": q_rob,
            "w_min": w_min,
            "ok": ok,
            "msg": msg,
            "raw_q0q1": raw_q0q1,
            "dt": dt,
        }
        results.append(res)
        print(
            f"[{cfg['name']}] SCORE: {score:.6f} | Q0/Q1: {q0_q1:.3f} | Vm: {vm:.4f} | "
            f"w_min: {w_min:.2f}nm | Q_id: {q_id:.1f} | E_off: {raw_q0q1.get('eat_eval_official', 0):.2f} | "
            f"E6: {raw_q0q1.get('evaluator_e6_regression', 0):.2f} | ({dt:.1f}s)"
        )

    print("\n=== Summary Batch 2 ===")
    results.sort(key=lambda r: r["score"], reverse=True)
    for r in results:
        print(f"{r['name']}: SCORE={r['score']:.6f}, Q0/Q1={r['Q0_over_Q1']:.3f}, Vm={r['Vm']:.4f}, w_min={r['w_min']:.2f}")


if __name__ == "__main__":
    run_batch_2()
