#!/usr/bin/env python3
"""Orthogonal Conduit Parameter Sweep & Diagnostic Benchmark.

Sweeps A_out_y in [-10.0, -50.0] nm at locked A_out_x = -96.00 nm.
Monitors:
- Official Ensemble SCORE
- Ensemble Q0/Q1
- Per-evaluator Q0/Q1 (especially E2, E1, E4, E6, official surrogate, E3, E5)
- Q_ideal and Q_robust (retention >= 0.30)
- Vm (in [1.5, 5.0])
- Lithographic gates: w_min (>= 40.0 nm, charter >= 50.0 nm)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

# Setup paths
repo_eat = Path(__file__).resolve().parent.parent.parent
repo_root = repo_eat.parent
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_root))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_orthogonal_cavity(
    A_out_y: float = 0.0,
    A_out_x: float = -96.00,
    p_theta_y: float = 4.0,
    s_out_y: float = 230.0,
    r_out_y: float = 1450.0,
    p_out_y: float = 1.92,
) -> dict:
    # Baseline Iteration 10 landed geometry parameters
    a_nm = 195.340
    r0_nm = 39.28
    t_nm = 150.5
    max_radius_nm = 2000.0

    # Tier 1: Core anisotropic super-Gaussian envelope parameters
    A_core = 168.50
    sigmax = 538.20
    sigmay = 493.40
    p_core = 2.20

    # Tier 2: Intermediate directional mode sink (cos^2 theta)
    rs_in = 705.0
    ss_in = 130.0
    alpha_in = -0.228

    # Tier 3: Fourth-order angular selective outer conduit
    r_out = 1450.0
    s_out = 230.0
    p_out = 1.92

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

                # 2. Intermediate dipole mode sink (cos^2 theta)
                cos2_theta = (x0 * x0) / (r0 * r0)
                sin2_theta = (y0 * y0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Dual-axis outer directional conduit (cos^4 theta along x, sin^4 theta along y)
                cos4_theta = cos2_theta ** (4.0 / 2.0)
                sin4_theta = sin2_theta ** (p_theta_y / 2.0)
                
                s_o_x = (r0 - r_out) / s_out
                w_out_x = math.exp(-(abs(s_o_x) ** p_out))
                
                s_o_y = (r0 - r_out_y) / s_out_y
                w_out_y = math.exp(-(abs(s_o_y) ** p_out_y))

                u_out = A_out_x * cos4_theta * w_out_x + A_out_y * sin4_theta * w_out_y

                # Total radial displacement (pure radial, zero azimuthal shear)
                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"orthogonal_conduit_Ax{A_out_x:.1f}_Ay{A_out_y:.1f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
        "params": {
            "a_nm": a_nm,
            "r0_nm": r0_nm,
            "t_nm": t_nm,
            "A_core": A_core,
            "sigmax": sigmax,
            "sigmay": sigmay,
            "p_core": p_core,
            "rs_in": rs_in,
            "ss_in": ss_in,
            "alpha_in": alpha_in,
            "A_out_x": A_out_x,
            "A_out_y": A_out_y,
            "r_out": r_out,
            "s_out": s_out,
            "p_out": p_out,
        },
    }


def main():
    sweep_vals = [0.0, -10.0, -20.0, -30.0, -40.0, -50.0]
    results = []

    print(f"{'A_out_y (nm)':>12} | {'SCORE':>9} | {'Q0/Q1':>7} | {'Q_ideal':>8} | {'Vm':>6} | {'w_min':>7} | {'E2 Q0/Q1':>9} | {'E4 Q0/Q1':>9} | {'Surr Q0/Q1':>10}")
    print("-" * 95)

    for a_y in sweep_vals:
        cand = build_orthogonal_cavity(A_out_y=a_y)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            print(f"{a_y:12.1f} | GATES FAILED: {msg}")
            continue

        score, metrics = ensemble_eval.evaluate_ensemble(
            cand, geom, repo=repo_root, official_eval_fn=official_eval.evaluate_surrogate
        )

        raw = metrics.get("raw_predictions", {})
        e2_q01 = raw.get("evaluator_e2_coupled_mode", {}).get("Q0_over_Q1", 0.0)
        e4_q01 = raw.get("evaluator_e4_gauss_bragg", {}).get("Q0_over_Q1", 0.0)
        surr_q01 = raw.get("eat_eval_official", {}).get("Q0_over_Q1", 0.0)

        res = {
            "A_out_y": a_y,
            "score": score,
            "Q0_over_Q1": metrics.get("Q0_over_Q1"),
            "Q_ideal": metrics.get("Q_ideal"),
            "Q_robust": metrics.get("Q_robust_sigma3nm"),
            "Vm": metrics.get("Vm_lambda_n3"),
            "w_min": geom["w_min_nm"],
            "e2_q01": e2_q01,
            "e4_q01": e4_q01,
            "surr_q01": surr_q01,
            "metrics": metrics,
        }
        results.append(res)

        print(
            f"{a_y:12.1f} | {score:9.6f} | {metrics.get('Q0_over_Q1'):7.3f} | "
            f"{metrics.get('Q_ideal'):8.1f} | {metrics.get('Vm_lambda_n3'):6.4f} | "
            f"{geom['w_min_nm']:7.2f} | {e2_q01:9.4f} | {e4_q01:9.4f} | {surr_q01:10.3f}"
        )

    # Save results to json
    out_file = Path(__file__).parent / "sweep_a_out_y_results.json"
    with open(out_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nDetailed sweep results written to {out_file}")


if __name__ == "__main__":
    main()
