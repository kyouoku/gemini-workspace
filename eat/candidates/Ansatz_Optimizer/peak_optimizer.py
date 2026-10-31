#!/usr/bin/env python3
"""Peak optimizer to break 0.3100+."""
from __future__ import annotations

import concurrent.futures
import math
import sys
import time
from pathlib import Path
from typing import Any

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from parallel_optimizer import build_candidate, eval_worker

if __name__ == "__main__":
    configs = [
        # Current record holder
        {"name": "rec_a195.2_r39.0_A169.0_sx530_sy505_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 169.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Variant 1: A=168.0, sx530, sy505, a=195.2
        {"name": "peak_a195.2_r39.0_A168.0_sx530_sy505_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 168.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Variant 2: A=168.5, sx530, sy505, a=195.2
        {"name": "peak_a195.2_r39.0_A168.5_sx530_sy505_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 168.5, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Variant 3: A=169.0, sx532, sy502, a=195.2
        {"name": "peak_a195.2_r39.0_A169.0_sx532_sy502_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 169.0, "sigmax_nm": 532.0, "sigmay_nm": 502.0, "p_power": 2.20},
        # Variant 4: A=168.5, sx532, sy502, a=195.2
        {"name": "peak_a195.2_r39.0_A168.5_sx532_sy502_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 168.5, "sigmax_nm": 532.0, "sigmay_nm": 502.0, "p_power": 2.20},
        # Variant 5: A=169.0, sx530, sy505, p=2.21, a=195.2
        {"name": "peak_a195.2_r39.0_A169.0_sx530_sy505_p2.21", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 169.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.21},
    ]

    print(f"Launching peak evaluation of {len(configs)} candidates across 6 workers...", flush=True)
    print(f"{'Candidate Name':46s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s}", flush=True)
    print("-" * 135, flush=True)

    results = []
    t_all_start = time.time()

    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            res = fut.result()
            if not res["ok"]:
                print(f"{res['name']:46s} | GATE FAIL: {res['msg']}", flush=True)
                continue

            ens_score = res["score"]
            ens_m = res["metrics"]
            surr_m = res["surr_metrics"]
            geom = res["geom"]

            rej_vm = ens_m.get("outliers_rejected", {}).get("Vm", [])
            rej_str = ",".join(s.replace("evaluator_", "") for s in rej_vm) if rej_vm else "none"

            vm = ens_m.get("Vm_lambda_n3", 0.0)
            qid = ens_m.get("Q_ideal", 0.0)
            q01 = ens_m.get("Q0_over_Q1", 0.0)
            gam = ens_m.get("Gamma_GaN", 0.0)
            wmin = geom.get("w_min_nm", 0.0)
            cm_dr = surr_m.get("cm_drift_over_a", 0.0)
            dvm = surr_m.get("dVm_rel_sigma3nm", 0.0)

            print(
                f"{res['name']:46s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | "
                f"{gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_all_end = time.time()
    print(f"\nCompleted in {t_all_end - t_all_start:.1f}s. Total candidates evaluated: {len(results)}", flush=True)
    print("\n--- Peak Candidates Sorted by OFFICIAL SCORE ---", flush=True)
    for r in sorted(results, key=lambda x: x["score"], reverse=True):
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']} | Vm: {m['Vm_lambda_n3']:.3f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm",
            flush=True
        )
