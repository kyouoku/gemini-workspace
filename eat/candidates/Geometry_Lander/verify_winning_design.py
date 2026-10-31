#!/usr/bin/env python3
"""Detailed verification of the winning geometry for Geometry Lander (Iteration 5)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_cavity():
    a_nm = 195.340
    r0_nm = 39.00
    t_nm = 150.0
    max_radius_nm = 2000.0

    # Winning higher-order curvature-tuned anisotropic parameters
    A_nm = 168.50
    sigmax_nm = 538.20
    sigmay_nm = 493.40
    p_power = 2.20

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
                # Elliptic coordinate for compact anisotropic envelope
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u = A_nm * s * math.exp(-(s ** p_power))

                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "higher_order_curvature_tuned_aniso_v2_landed",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


if __name__ == "__main__":
    cand = build_cavity()
    print("--- 1. FABRICATION GATE CHECK ---")
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Passed: {ok}, Message: {msg}")
    print(f"w_min_nm: {geom.get('w_min_nm')} nm (Gate: >= 40.0 nm)")
    print(f"2*r0_nm: {2 * cand['hole_radius_nm']} nm (Gate: >= 60.0 nm)")
    print(f"max_outer_r_nm: {geom.get('max_outer_r_nm')} nm (Gate: <= 2500.0 nm)")
    print(f"hole_count: {len(cand['holes_nm'])} (Gate: [40, 900])")
    print(f"slab_thickness_nm: {cand['slab_thickness_nm']} nm (Gate: [140, 160] nm)")

    print("\n--- 2. SURROGATE EVALUATION ---")
    surr_score, surr_metrics = official_eval.evaluate_surrogate(cand, geom)
    print(f"Surrogate Score: {surr_score:.6f}")
    print(f"cm_drift_over_a: {surr_metrics.get('cm_drift_over_a')} (Gate: <= 0.50)")
    print(f"dVm_rel_sigma3nm: {surr_metrics.get('dVm_rel_sigma3nm')} (Gate: <= 0.20)")
    print(f"Q_retention: {surr_metrics.get('Q_retention')} (Gate: >= 0.30)")

    print("\n--- 3. OFFICIAL ENSEMBLE EVALUATION ---")
    ens_score, ens_metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    print(f"OFFICIAL SCORE: {ens_score:.6f}")
    print(f"Vm_lambda_n3: {ens_metrics.get('Vm_lambda_n3')}")
    print(f"Q_ideal: {ens_metrics.get('Q_ideal')}")
    print(f"Q_robust_sigma3nm: {ens_metrics.get('Q_robust_sigma3nm')}")
    print(f"Q0_over_Q1: {ens_metrics.get('Q0_over_Q1')}")
    print(f"Gamma_GaN: {ens_metrics.get('Gamma_GaN')}")
    print(f"delta_lambda_nm: {ens_metrics.get('delta_lambda_nm')}")
    print(f"outliers_rejected: {json.dumps(ens_metrics.get('outliers_rejected'))}")
    print(f"\nRaw Predictions:\n{json.dumps(ens_metrics.get('raw_predictions'), indent=2)}")
