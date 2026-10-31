#!/usr/bin/env python3
"""Phase F: Pushing the score boundary via fine-tuned r0 elevation in [39.28, 39.32] nm
and gentle intermediate sink attenuation alpha_in in [-0.230, -0.226] at rs_in = 705 nm.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_f.json"

grid = [
    # Baseline champion from Phase E
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.28, "label": "rs705_a230_r3928"},
    # Alpha = -0.228
    {"rs_in": 705.0, "alpha_in": -0.228, "r0": 39.28, "label": "rs705_a228_r3928"},
    {"rs_in": 705.0, "alpha_in": -0.228, "r0": 39.30, "label": "rs705_a228_r3930"},
    # Alpha = -0.230 with r0 = 39.30, 39.32
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.30, "label": "rs705_a230_r3930"},
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.32, "label": "rs705_a230_r3932"},
    # Alpha = -0.226 with r0 = 39.28, 39.30
    {"rs_in": 705.0, "alpha_in": -0.226, "r0": 39.28, "label": "rs705_a226_r3928"},
    {"rs_in": 705.0, "alpha_in": -0.226, "r0": 39.30, "label": "rs705_a226_r3930"},
]

results = []
print(f"--- Starting Phase F: Fine boundary push ({len(grid)} points) ---")

for pt in grid:
    rs = pt["rs_in"]
    alpha = pt["alpha_in"]
    r0 = pt["r0"]
    label = pt["label"]
    t0 = time.time()
    name = f"{label}"
    cand = make_cavity(r0_nm=r0, rs_in=rs, alpha_in=alpha, sigmay=493.40, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "label": label,
        "rs_in": rs,
        "alpha_in": alpha,
        "r0": r0,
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
    print(f"[{label}] -> Score={score:.6f}, Vm={res['Vm']}, Q_ideal={res['Q_ideal']}, Q0/Q1={res['Q0_over_Q1']}, w_min={res['w_min_nm']:.2f}, r_cm/a={res['r_cm_over_a']:.4f} ({dt:.1f}s)")
    
    # Save incrementally
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"--- Finished Phase F! Results written to {output_file} ---")
