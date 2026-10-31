#!/usr/bin/env python3
"""Phase C: Uniform Hole Radius Elevation (r0 in [39.20, 39.35] nm).
Deepen in-plane Bragg bandgap reflection, elevate Q_ideal > 2180 ~ 2250,
while checking w_min >= 52.0 nm.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_c.json"

# First sweep r0 on baseline core
r0_candidates = [39.20, 39.24, 39.28, 39.30, 39.32, 39.35]

grid = []
for r0 in r0_candidates:
    grid.append({"r0": r0, "rs_in": 725.0, "alpha_in": -0.220, "label": "baseline_core"})

results = []
print(f"--- Starting Phase C: r0 sweep ({len(grid)} points) ---")

for pt in grid:
    r0 = pt["r0"]
    rs = pt["rs_in"]
    alpha = pt["alpha_in"]
    label = pt["label"]
    t0 = time.time()
    name = f"r0_{r0:.2f}_{label}"
    cand = make_cavity(r0_nm=r0, rs_in=rs, alpha_in=alpha, sigmay=493.40, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "r0": r0,
        "rs_in": rs,
        "alpha_in": alpha,
        "label": label,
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
    print(f"r0={r0:.2f} ({label}) -> Score={score:.6f}, Vm={res['Vm']}, Q_ideal={res['Q_ideal']}, Q0/Q1={res['Q0_over_Q1']}, w_min={res['w_min_nm']:.2f}, r_cm/a={res['r_cm_over_a']:.4f} ({dt:.1f}s)")
    
    # Save incrementally
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"--- Finished Phase C! Results written to {output_file} ---")
