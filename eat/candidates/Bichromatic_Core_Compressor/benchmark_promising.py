#!/usr/bin/env python3
"""Benchmark the top promising bichromatic core candidates under the full ensemble backend."""
import json
import time
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

from bichromatic_eval_helper import make_bichromatic_cavity, evaluate_candidate

R_ASPECT = 538.20 / 493.40  # 1.09080

candidates = [
    # Baseline
    {"name": "baseline_iter10", "Ain": 0.0, "sx": 300.0, "Aout": 168.50, "pin": 2.0},
    # Candidates in the stable balanced manifold
    {"name": "Ain3_sx280_Aout167.0", "Ain": 3.0, "sx": 280.0, "Aout": 167.00, "pin": 2.0},
    {"name": "Ain5_sx260_Aout166.5", "Ain": 5.0, "sx": 260.0, "Aout": 166.50, "pin": 2.0},
    {"name": "Ain7_sx260_Aout165.5", "Ain": 7.0, "sx": 260.0, "Aout": 165.50, "pin": 2.0},
    {"name": "Ain5_sx280_Aout165.5", "Ain": 5.0, "sx": 280.0, "Aout": 165.50, "pin": 2.0},
    {"name": "Ain7_sx280_Aout164.0", "Ain": 7.0, "sx": 280.0, "Aout": 164.00, "pin": 2.0},
]

results = []
output_file = Path(__file__).parent / "promising_results.json"

print(f"Benchmarking {len(candidates)} candidates under full ensemble...")
for idx, item in enumerate(candidates):
    t0 = time.time()
    sy = item["sx"] / R_ASPECT
    cand = make_bichromatic_cavity(
        A_in=item["Ain"],
        sigmax_in=item["sx"],
        sigmay_in=sy,
        p_in=item["pin"],
        A_out_core=item["Aout"],
        sigmax_out=538.20,
        sigmay_out=493.40,
        p_out_core=2.20,
        name=item["name"],
    )
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    record = {
        "candidate": item,
        "score": score,
        "Vm": metrics.get("Vm_lambda_n3"),
        "Q_ideal": metrics.get("Q_ideal"),
        "Q_robust": metrics.get("Q_robust_sigma3nm"),
        "Q_retention": metrics.get("Q_retention"),
        "Q0_over_Q1": metrics.get("Q0_over_Q1"),
        "w_min": metrics.get("w_min_nm"),
        "cm_drift_over_a": metrics.get("cm_drift_over_a"),
        "dVm_rel": metrics.get("dVm_rel_sigma3nm"),
        "outliers_rejected": metrics.get("outliers_rejected"),
        "raw_predictions": metrics.get("raw_predictions"),
        "time_s": dt,
    }
    results.append(record)
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")
    
    print(f"[{idx+1}/{len(candidates)}] {item['name']}: SCORE={score:.6f}, Vm={metrics.get('Vm_lambda_n3')}, Q_ideal={metrics.get('Q_ideal')}, Q0/Q1={metrics.get('Q0_over_Q1')}, w_min={metrics.get('w_min_nm'):.2f}, r_cm/a={metrics.get('cm_drift_over_a')}, time={dt:.1f}s")

print("Benchmark complete!")
