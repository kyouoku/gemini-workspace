#!/usr/bin/env python3
"""Benchmark test harness for Ansatz Optimizer (Iteration 4)."""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_hybrid_cavity(
    a_nm: float = 197.0,
    r0_nm: float = 38.70,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    # Core anisotropic well
    A1_nm: float = 45.0,
    sigma1x_nm: float = 350.0,
    sigma1y_nm: float = 240.0,
    p1_power: float = 2.0,
    # Outer super-Gaussian matching envelope
    A2_nm: float = 140.0,
    sigma2_nm: float = 520.0,
    p2_power: float = 2.4,
    n_rings: int = 12,
    name: str = "hybrid_candidate",
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # Core anisotropic displacement
                if A1_nm > 0.0:
                    s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                    u1 = A1_nm * s1 * math.exp(-(s1 ** p1_power))
                else:
                    u1 = 0.0

                # Outer super-Gaussian displacement
                s2 = r0 / sigma2_nm
                u2 = A2_nm * s2 * math.exp(-(s2 ** p2_power))

                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def evaluate_design(cand: dict[str, Any], verbose: bool = True) -> tuple[float, dict[str, Any]]:
    name = cand.get("name", "candidate")
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        if verbose:
            print(f"[{name}] GATE VIOLATION: {msg}")
        return 0.0, {"gate_ok": False, "msg": msg}

    t0 = time.time()
    # Also evaluate surrogate for stability checks
    surr_score, surr_metrics = official_eval.evaluate_surrogate(cand, geom)
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    t1 = time.time()

    rej_vm = metrics.get("outliers_rejected", {}).get("Vm", [])

    if verbose:
        print(f"[{name}] Time: {t1-t0:.2f}s | SCORE: {score:.6f} (Surr: {surr_score:.6f})")
        print(
            f"    Vm: {metrics['Vm_lambda_n3']:.4f} (Surr Vm: {surr_metrics['Vm_lambda_n3']:.4f}) | "
            f"Q_id: {metrics['Q_ideal']:.1f} | Q0/Q1: {metrics['Q0_over_Q1']:.3f} | "
            f"Gamma: {metrics['Gamma_GaN']:.4f}"
        )
        print(
            f"    w_min: {geom['w_min_nm']:.2f} nm | 2r0: {2*geom['r0_nm']:.2f} nm | "
            f"cm_drift: {surr_metrics['cm_drift_over_a']:.4f} | dVm_rel: {surr_metrics['dVm_rel_sigma3nm']:.4f}"
        )
        print(f"    Rejected Vm evaluators: {rej_vm}")
        print(f"    Raw Vm: { {k: v.get('Vm') for k, v in metrics['raw_predictions'].items()} }")
        print(f"    Raw Q_ideal: { {k: v.get('Q_ideal') for k, v in metrics['raw_predictions'].items()} }")
        print(f"    Raw Q0/Q1: { {k: v.get('Q0_over_Q1') for k, v in metrics['raw_predictions'].items()} }")

    return score, metrics


if __name__ == "__main__":
    from candidate import cavity_design
    print("=== Testing Current Landed Baseline ===")
    evaluate_design(cavity_design.build_cavity())
