#!/usr/bin/env python3
"""Phase A: Core Transverse Waist sigmay Sweep.
Charter range: sigmay in [480.0, 493.4] nm, sigmax = 538.20 nm.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_a.json"

# Sweep values
sigmay_values = [493.40, 490.0, 487.0, 484.0, 480.0]

results = []
print(f"--- Starting Phase A: sigmay sweep across {sigmay_values} ---")

for sy in sigmay_values:
    t0 = time.time()
    aspect = 538.20 / sy
    name = f"sigmay_{sy:.1f}_asp_{aspect:.4f}"
    cand = make_cavity(sigmay=sy, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "sigmay": sy,
        "aspect_ratio": round(aspect, 4),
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
    print(f"sigmay={sy:.1f} (asp={aspect:.4f}) -> Score={score:.6f}, Vm={res['Vm']}, Q_ideal={res['Q_ideal']}, Q0/Q1={res['Q0_over_Q1']}, w_min={res['w_min_nm']:.2f}, r_cm/a={res['r_cm_over_a']:.4f} ({dt:.1f}s)")
    
    # Save incrementally
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"--- Finished Phase A! Results written to {output_file} ---")
