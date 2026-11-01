#!/usr/bin/env python3
"""Phase 1 Scout: Benchmark bichromatic core parameters under full ensemble."""
import json
import time
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

from bichromatic_eval_helper import make_bichromatic_cavity, evaluate_candidate

scout_configs = [
    # 0. Baseline
    {"name": "baseline_iter10", "A_in": 0.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 168.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    
    # 1. Additive inner core
    {"name": "add_Ain15_sx300_sy275", "A_in": 15.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 168.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    {"name": "add_Ain30_sx300_sy275", "A_in": 30.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 168.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},

    # 2. Partitioned: A_in + A_out = 168.50
    {"name": "part_Ain15_Aout153.5", "A_in": 15.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 153.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    {"name": "part_Ain25_Aout143.5", "A_in": 25.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 143.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    {"name": "part_Ain35_Aout133.5", "A_in": 35.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 133.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    {"name": "part_Ain45_Aout123.5", "A_in": 45.0, "sigmax_in": 300.0, "sigmay_in": 275.0, "p_in": 2.0, "A_out_core": 123.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},

    # 3. Inner core scale variations (at promising partitioned A_in=25)
    {"name": "part_Ain25_tight_sx270_sy245", "A_in": 25.0, "sigmax_in": 270.0, "sigmay_in": 245.0, "p_in": 2.0, "A_out_core": 143.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
    {"name": "part_Ain25_broad_sx340_sy310", "A_in": 25.0, "sigmax_in": 340.0, "sigmay_in": 310.0, "p_in": 2.0, "A_out_core": 143.50, "sigmax_out": 538.20, "sigmay_out": 493.40, "p_out_core": 2.20},
]

results = []
output_file = Path(__file__).parent / "scout_phase1_results.json"

print(f"Starting Phase 1 Scout across {len(scout_configs)} configurations...")
for idx, cfg in enumerate(scout_configs):
    t0 = time.time()
    cand = make_bichromatic_cavity(
        A_in=cfg["A_in"],
        sigmax_in=cfg["sigmax_in"],
        sigmay_in=cfg["sigmay_in"],
        p_in=cfg["p_in"],
        A_out_core=cfg["A_out_core"],
        sigmax_out=cfg["sigmax_out"],
        sigmay_out=cfg["sigmay_out"],
        p_out_core=cfg["p_out_core"],
        name=cfg["name"],
    )
    ok, msg, score, metrics = evaluate_candidate(cand)
    dt = time.time() - t0
    
    raw_vms = {}
    raw_q0q1 = {}
    if "raw_predictions" in metrics:
        for ev, p in metrics["raw_predictions"].items():
            if "Vm" in p:
                raw_vms[ev] = p["Vm"]
            if "Q0_over_Q1" in p:
                raw_q0q1[ev] = p["Q0_over_Q1"]

    record = {
        "config": cfg,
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
        "raw_vms": raw_vms,
        "raw_q0q1": raw_q0q1,
        "time_s": dt,
    }
    results.append(record)
    
    print(f"[{idx+1}/{len(scout_configs)}] {cfg['name']}: score={score:.6f}, Vm={metrics.get('Vm_lambda_n3')}, Q_ideal={metrics.get('Q_ideal')}, Q0/Q1={metrics.get('Q0_over_Q1')}, w_min={metrics.get('w_min_nm'):.2f}, r_cm/a={metrics.get('cm_drift_over_a')}, time={dt:.1f}s")
    
    # Save incremental results
    output_file.write_text(json.dumps(results, indent=2), encoding="utf-8")

print(f"Phase 1 Scout completed. Results written to {output_file}")
