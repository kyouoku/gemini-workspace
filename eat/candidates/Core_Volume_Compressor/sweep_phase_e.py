#!/usr/bin/env python3
"""Phase E: Fine micro-grid around the winning inward sink (rs_in ~ 705 nm)
and exploring r0 in [39.24, 39.28] nm and alpha_in in [-0.235, -0.225].
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_e.json"

grid = [
    # rs_in = 705 nm with r0 = 39.25, 39.26, 39.28
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.25, "A_core": 168.50, "label": "rs705_a230_r3925"},
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.26, "A_core": 168.50, "label": "rs705_a230_r3926"},
    {"rs_in": 705.0, "alpha_in": -0.230, "r0": 39.28, "A_core": 168.50, "label": "rs705_a230_r3928"},
    # Fine alpha variation at rs_in = 705 nm, r0 = 39.25
    {"rs_in": 705.0, "alpha_in": -0.228, "r0": 39.25, "A_core": 168.50, "label": "rs705_a228_r3925"},
    {"rs_in": 705.0, "alpha_in": -0.232, "r0": 39.25, "A_core": 168.50, "label": "rs705_a232_r3925"},
    # rs_in = 702 nm (in between 700 and 705)
    {"rs_in": 702.0, "alpha_in": -0.230, "r0": 39.25, "A_core": 168.50, "label": "rs702_a230_r3925"},
    # rs_in = 698 nm
    {"rs_in": 698.0, "alpha_in": -0.225, "r0": 39.25, "A_core": 168.50, "label": "rs698_a225_r3925"},
]

results = []
print(f"--- Starting Phase E: Fine micro-grid ({len(grid)} points) ---")

for pt in grid:
    rs = pt["rs_in"]
    alpha = pt["alpha_in"]
    r0 = pt["r0"]
    ac = pt["A_core"]
    label = pt["label"]
    t0 = time.time()
    name = f"{label}"
    cand = make_cavity(r0_nm=r0, rs_in=rs, alpha_in=alpha, A_core=ac, sigmay=493.40, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "label": label,
        "rs_in": rs,
        "alpha_in": alpha,
        "r0": r0,
        "A_core": ac,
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

print(f"--- Finished Phase E! Results written to {output_file} ---")
