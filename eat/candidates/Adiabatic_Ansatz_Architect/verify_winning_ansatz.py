#!/usr/bin/env python3
"""Verification of the Winning Adiabatic Peripheral Mode Sink Candidate
on the FULL Grounded Ensemble Evaluator with all 8 Monte Carlo seeds.
"""
import sys
import math
import json
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_candidate(
    a_nm=195.340,
    r0_nm=39.00,
    t_nm=150.0,
    sx=538.20,
    sy=493.40,
    A=168.50,
    p=2.20,
    rs=720.0,
    ss=120.0,
    al=-0.24,
    max_r=2000.0,
    n_rings=12
):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r:
                continue

            if r0 > 1e-4:
                s = math.hypot(x0 / sx, y0 / sy)
                u_core = A * s * math.exp(-(s ** p))
                w_leak = math.exp(-(((r0 - rs) / ss) ** 2))
                cos2_theta = (x0 * x0) / (r0 * r0)
                u = u_core * (1.0 + al * cos2_theta * w_leak)
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "peripheral_mode_sink_adiabatic_ansatz_v1",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

cand = build_candidate()
print(f"Candidate: {cand['name']}")
print(f"Total holes: {len(cand['holes_nm'])}")

# Check fabrication gates
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Fabrication gates check: ok={ok}, msg='{msg}'")
if not ok:
    sys.exit(1)

for k, v in geom.items():
    print(f"  {k}: {v}")

print("\nRunning FULL Ensemble Evaluation (with all 8 Monte Carlo seeds)...", flush=True)
score, metrics = ensemble_eval.evaluate_ensemble(
    cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
)

print("\n" + "="*50)
print(f"OFFICIAL ENSEMBLE SCORE: {score:.6f}")
print("="*50)

print("\nSummary Metrics:")
for k in [
    "Q_ideal",
    "Q_robust_sigma3nm",
    "Q_retention",
    "Vm_lambda_n3",
    "dVm_rel_sigma3nm",
    "cm_drift_over_a",
    "Q0_over_Q1",
    "delta_lambda_nm",
    "Gamma_GaN",
    "w_min_nm",
    "all_6_targets_met",
]:
    if k in metrics:
        print(f"  {k:20s}: {metrics[k]}")

print("\nOutliers Rejected:")
print(f"  {metrics.get('outliers_rejected', {})}")

print("\nRaw Predictions across Evaluators:")
raw = metrics.get("raw_predictions", {})
for ev, p in raw.items():
    print(f"  {ev:30s} | Q={p.get('Q_ideal', 0.0):7.1f} | Vm={p.get('Vm', 0.0):6.3f} | Q01={p.get('Q0_over_Q1', 0.0):6.3f}")
