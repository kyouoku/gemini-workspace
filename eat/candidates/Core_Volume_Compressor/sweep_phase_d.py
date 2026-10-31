#!/usr/bin/env python3
"""Phase D: Synergistic Co-Optimization of Inward Sink + Elevated r0.
Exploring:
- rs_in in [695.0, 715.0] nm
- alpha_in in [-0.235, -0.215]
- r0 in [39.20, 39.26] nm
- ss_in in [120.0, 130.0] nm
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from eval_helper import evaluate_candidate, make_cavity

output_file = Path(__file__).resolve().parent / "results_phase_d.json"

grid = [
    # 1. Baseline
    {"rs_in": 725.0, "alpha_in": -0.220, "ss_in": 130.0, "r0": 39.20, "label": "baseline_ref"},
    # 2. Inward sink 705 nm + elevated r0
    {"rs_in": 705.0, "alpha_in": -0.230, "ss_in": 130.0, "r0": 39.20, "label": "rs705_a230_r3920"},
    {"rs_in": 705.0, "alpha_in": -0.230, "ss_in": 130.0, "r0": 39.22, "label": "rs705_a230_r3922"},
    {"rs_in": 705.0, "alpha_in": -0.230, "ss_in": 130.0, "r0": 39.24, "label": "rs705_a230_r3924"},
    # 3. Intermediate position 710-715 nm + elevated r0
    {"rs_in": 715.0, "alpha_in": -0.220, "ss_in": 130.0, "r0": 39.22, "label": "rs715_a220_r3922"},
    {"rs_in": 710.0, "alpha_in": -0.225, "ss_in": 130.0, "r0": 39.22, "label": "rs710_a225_r3922"},
    {"rs_in": 700.0, "alpha_in": -0.225, "ss_in": 130.0, "r0": 39.22, "label": "rs700_a225_r3922"},
    # 4. Inward sink width variation (ss_in = 120 nm)
    {"rs_in": 705.0, "alpha_in": -0.230, "ss_in": 120.0, "r0": 39.22, "label": "rs705_ss120_r3922"},
]

results = []
print(f"--- Starting Phase D: Synergistic sweep ({len(grid)} points) ---")

for pt in grid:
    rs = pt["rs_in"]
    alpha = pt["alpha_in"]
    ss = pt["ss_in"]
    r0 = pt["r0"]
    label = pt["label"]
    t0 = time.time()
    name = f"{label}_rs{rs:.0f}_r{r0:.2f}"
    cand = make_cavity(r0_nm=r0, rs_in=rs, alpha_in=alpha, ss_in=ss, sigmay=493.40, name=name)
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    res = {
        "label": label,
        "rs_in": rs,
        "alpha_in": alpha,
        "ss_in": ss,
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

print(f"--- Finished Phase D! Results written to {output_file} ---")
