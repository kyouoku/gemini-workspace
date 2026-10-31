#!/usr/bin/env python3
"""Targeted parameter sweep for Geometry Lander Iteration 3."""
import sys
import math
import time
import json
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_candidate(
    a_nm=197.0,
    r0_nm=38.70,
    t_nm=150.0,
    max_radius_nm=2000.0,
    A1_nm=45.0,
    sigma1x_nm=360.0,
    sigma1y_nm=260.0,
    p1_power=2.0,
    A2_nm=140.0,
    sigma2_nm=650.0,
    p2_power=3.5,
    name="cand",
):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                u1 = A1_nm * s1 * math.exp(-(s1 ** p1_power))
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

def eval_cand(cand_dict):
    name = cand_dict["name"]
    ok, msg, geom = official_eval.check_fabrication_gates(cand_dict)
    if not ok:
        print(f"[{name}] GATE VIOLATION: {msg}")
        return 0.0, {"gate_ok": False, "msg": msg}
    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(cand_dict, geom, repo=repo_eat.parent)
    dt = time.time() - t0
    print(f"[{name}] Time: {dt:.1f}s | SCORE: {score:.6f}")
    print(f"    Vm: {metrics['Vm_lambda_n3']:.4f} | Q_ideal: {metrics['Q_ideal']:.1f} | Q0/Q1: {metrics['Q0_over_Q1']:.3f} | Gamma: {metrics['Gamma_GaN']:.4f}")
    print(f"    w_min: {metrics['w_min_nm']:.2f} nm | 2r0: {2*geom['r0_nm']:.2f} nm | dVm_rel: {metrics['dVm_rel_sigma3nm']:.4f} | cm_drift: {metrics['cm_drift_over_a']:.4f}")
    print(f"    Outliers rejected: {metrics.get('outliers_rejected', {})}")
    return score, metrics

if __name__ == "__main__":
    configs = [
        # Cand 1: Tighter core confinement
        dict(
            name="cand1_tighter_core",
            A1_nm=48.0,
            sigma1x_nm=350.0,
            sigma1y_nm=240.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
        # Cand 2: Increased Bragg radius r0 = 41.5 nm
        dict(
            name="cand2_bragg_r41_5",
            A1_nm=45.0,
            sigma1x_nm=360.0,
            sigma1y_nm=260.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=41.50,
        ),
        # Cand 3: Sharper barrier p2 = 3.8, A2 = 145 nm
        dict(
            name="cand3_sharp_barrier",
            A1_nm=45.0,
            sigma1x_nm=360.0,
            sigma1y_nm=260.0,
            p1_power=2.0,
            A2_nm=145.0,
            sigma2_nm=650.0,
            p2_power=3.8,
            r0_nm=38.70,
        ),
        # Cand 4: Combined synergistic tuning
        dict(
            name="cand4_synergistic",
            A1_nm=46.0,
            sigma1x_nm=350.0,
            sigma1y_nm=250.0,
            p1_power=2.0,
            A2_nm=142.0,
            sigma2_nm=650.0,
            p2_power=3.6,
            r0_nm=40.00,
        ),
        # Cand 5: Looser core check
        dict(
            name="cand5_looser_core",
            A1_nm=42.0,
            sigma1x_nm=370.0,
            sigma1y_nm=270.0,
            p1_power=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2_power=3.5,
            r0_nm=38.70,
        ),
    ]

    results = []
    for cfg in configs:
        c = build_candidate(**cfg)
        sc, m = eval_cand(c)
        results.append((cfg["name"], sc, m))

    print("\n=== SUMMARY OF SWEEP ===")
    for name, sc, m in sorted(results, key=lambda x: x[1], reverse=True):
        print(f"SCORE: {sc:.6f} | {name} | Vm={m.get('Vm_lambda_n3')} | Q={m.get('Q_ideal')} | Q0/Q1={m.get('Q0_over_Q1')} | w_min={m.get('w_min_nm')}")
