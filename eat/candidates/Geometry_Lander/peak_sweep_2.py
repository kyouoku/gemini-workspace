#!/usr/bin/env python3
"""Peak fine-tuning sweep 2 for Geometry Lander Iteration 4."""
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
from fine_tune_sweep import build_candidate, eval_worker

if __name__ == "__main__":
    configs: list[dict[str, Any]] = [
        # Reference champion from combo sweep
        {
            "name": "peak_sx535_sy499_a195.20_r39.00_p2.20",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20,
        },
        # Candidate 1: a=195.25 with sx535, sy499
        {
            "name": "peak_sx535_sy499_a195.25_r39.00_p2.20",
            "a_nm": 195.25, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20,
        },
        # Candidate 2: a=195.30 with sx535, sy499
        {
            "name": "peak_sx535_sy499_a195.30_r39.00_p2.20",
            "a_nm": 195.30, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20,
        },
        # Candidate 3: slightly more elliptic sx536, sy498
        {
            "name": "peak_sx536_sy498_a195.20_r39.00_p2.20",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 536.0, "sigmay_nm": 498.0, "p_power": 2.20,
        },
        # Candidate 4: p=2.205
        {
            "name": "peak_sx535_sy499_a195.20_r39.00_p2.205",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.205,
        },
        # Candidate 5: r0=39.05
        {
            "name": "peak_sx535_sy499_a195.20_r39.05_p2.20",
            "a_nm": 195.20, "r0_nm": 39.05, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20,
        },
    ]

    print(f"Launching peak evaluation 2 of {len(configs)} candidates across 6 workers...", flush=True)
    t_start = time.time()
    results = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            res = fut.result()
            if not res["ok"]:
                print(f"FAILED: {res['name']} - {res['msg']}", flush=True)
                continue
            m = res["metrics"]
            g = res["geom"]
            rej = m.get("outliers_rejected", {}).get("Vm", [])
            rej_str = ",".join(s.replace("evaluator_", "") for s in rej) if rej else "none"
            print(
                f"{res['name']:44s} | SCORE: {res['score']:.6f} | Vm: {m['Vm_lambda_n3']:.3f} | "
                f"Q_id: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm | "
                f"rej: {rej_str:10s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_end = time.time()
    print(f"\nAll evaluations complete in {t_end - t_start:.1f}s.\n", flush=True)
    print("=== TOP PEAK 2 RESULTS SORTED BY SCORE ===")
    results.sort(key=lambda x: x["score"], reverse=True)
    for r in results:
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']:44s} | Vm: {m['Vm_lambda_n3']:.4f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm"
        )
