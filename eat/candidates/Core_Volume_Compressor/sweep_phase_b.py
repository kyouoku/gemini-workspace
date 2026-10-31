#!/usr/bin/env python3
"""Phase B: Intermediate Sink Relocation (rs_in in [685.0, 715.0] nm, alpha_in in [-0.240, -0.210]).
Baseline: rs_in = 725.0 nm, alpha_in = -0.220.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_b.json"

grid = [
    # Baseline reference
    {"rs_in": 725.0, "alpha_in": -0.220},
    # Moving rs_in inward with alpha_in = -0.220
    {"rs_in": 715.0, "alpha_in": -0.220},
    {"rs_in": 705.0, "alpha_in": -0.220},
    {"rs_in": 695.0, "alpha_in": -0.220},
    {"rs_in": 685.0, "alpha_in": -0.220},
    # Testing alpha_in variation at rs_in = 705.0 nm
    {"rs_in": 705.0, "alpha_in": -0.230},
]

results = []
print(f"--- Starting Phase B: rs_in and alpha_in sweep ({len(grid)} points) ---")

for pt in grid:
    rs = pt["rs_in"]
    alpha = pt["alpha_in"]
    t0 = time.time()
    name = f"rs_{rs:.1f}_alpha_{alpha:.3f}"
    cand = make_cavity(rs_in=rs, alpha_in=alpha, sigmay=493.40, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "rs_in": rs,
        "alpha_in": alpha,
        "ok": ok,
        "msg": msg,
        "score": score,
        "dt_sec": round(dt, 2),
        "Vm": metrics.get("Vm_lambda_n3"),
        "Q_ideal": metrics.get("Q_ideal"),
        "Q_robust": metrics.get("Q_robust_sigma3nm"),
        "Q0_over_Q1": metrics.get("Q0_over_Q1"),
        "w_min_nm": metrics.get("w_min_nm"),
        "r_cm_over_a": metrics.get("cm_drift_over_a"),
        "dVm_rel": metrics.get("dVm_rel_sigma3nm"),
        "raw_Vm": {k: v.get("Vm") for k, v in metrics.get("raw_predictions", {}).items()},
        "raw_Q": {k: v.get("Q_ideal") for k, v in metrics.get("raw_predictions", {}).items()},
        "raw_Q0_Q1": {k: v.get("Q0_over_Q1") for k, v in metrics.get("raw_predictions", {}).items()},
        "outliers_rejected": metrics.get("outliers_rejected", {}),
    }
    results.append(res)
    print(f"rs={rs:.1f}, alpha={alpha:.3f} -> Score={score:.6f}, Vm={res['Vm']}, Q_ideal={res['Q_ideal']}, Q0/Q1={res['Q0_over_Q1']}, w_min={res['w_min_nm']:.2f}, r_cm/a={res['r_cm_over_a']:.4f} ({dt:.1f}s)")
    
    # Save incrementally
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"--- Finished Phase B! Results written to {output_file} ---")
