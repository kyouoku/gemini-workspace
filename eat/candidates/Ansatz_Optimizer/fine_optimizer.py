#!/usr/bin/env python3
"""Fine-tuning optimizer around the 0.306+ champion sweet spot."""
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
        # Current top champion
        {"name": "champ_a195.0_r39.0_A170_sx530_sy505_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 1: a=195.5 with champion elliptic envelope sx530, sy505
        {"name": "fine_a195.5_r39.0_A170_sx530_sy505_p2.20", "a_nm": 195.5, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 2: a=195.3 with champion elliptic envelope sx530, sy505
        {"name": "fine_a195.3_r39.0_A170_sx530_sy505_p2.20", "a_nm": 195.3, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 3: slightly more elliptical sx532, sy502 at a=195.0
        {"name": "fine_a195.0_r39.0_A170_sx532_sy502_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 532.0, "sigmay_nm": 502.0, "p_power": 2.20},
        # Candidate 4: a=195.5 with sx528, sy505, p=2.21
        {"name": "fine_a195.5_r39.0_A170_sx528_sy505_p2.21", "a_nm": 195.5, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 528.0, "sigmay_nm": 505.0, "p_power": 2.21},
        # Candidate 5: a=195.5 with sx530, sy505, p=2.22
        {"name": "fine_a195.5_r39.0_A170_sx530_sy505_p2.22", "a_nm": 195.5, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.22},
        # Candidate 6: a=195.0, r0=38.9 with sx530, sy505, p=2.20
        {"name": "fine_a195.0_r38.9_A170_sx530_sy505_p2.20", "a_nm": 195.0, "r0_nm": 38.9, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 7: a=195.5, r0=38.9 with sx530, sy505, p=2.20
        {"name": "fine_a195.5_r38.9_A170_sx530_sy505_p2.20", "a_nm": 195.5, "r0_nm": 38.9, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 8: a=195.2, A=169, sx530, sy505, p=2.20
        {"name": "fine_a195.2_r39.0_A169_sx530_sy505_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 169.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 9: a=195.2, A=171, sx530, sy505, p=2.20
        {"name": "fine_a195.2_r39.0_A171_sx530_sy505_p2.20", "a_nm": 195.2, "r0_nm": 39.0, "A_nm": 171.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        # Candidate 10: a=195.0 with sx528, sy508, p=2.21
        {"name": "fine_a195.0_r39.0_A170_sx528_sy508_p2.21", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 528.0, "sigmay_nm": 508.0, "p_power": 2.21},
        # Candidate 11: a=195.5 with sx525, sy510, p=2.20
        {"name": "fine_a195.5_r39.0_A170_sx525_sy510_p2.20", "a_nm": 195.5, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 525.0, "sigmay_nm": 510.0, "p_power": 2.20},
    ]

    print(f"Launching fine-tuning parallel evaluation of {len(configs)} candidates across 6 workers...", flush=True)
    print(f"{'Candidate Name':44s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s}", flush=True)
    print("-" * 135, flush=True)

    results = []
    t_all_start = time.time()

    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            res = fut.result()
            if not res["ok"]:
                print(f"{res['name']:44s} | GATE FAIL: {res['msg']}", flush=True)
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
                f"{res['name']:44s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | "
                f"{gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_all_end = time.time()
    print(f"\nCompleted in {t_all_end - t_all_start:.1f}s. Total candidates evaluated: {len(results)}", flush=True)
    print("\n--- Top Candidates Sorted by OFFICIAL SCORE ---", flush=True)
    for r in sorted(results, key=lambda x: x["score"], reverse=True):
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']} | Vm: {m['Vm_lambda_n3']:.3f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm",
            flush=True
        )
