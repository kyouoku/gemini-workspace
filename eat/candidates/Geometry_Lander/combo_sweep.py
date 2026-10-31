#!/usr/bin/env python3
"""Combo fine-tuning sweep for Geometry Lander Iteration 4."""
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
        # 1. Champion from sweep 1: sx534, sy500, a=195.20, r0=39.00, A=168.50, p=2.20
        {
            "name": "champ_sx534_sy500_a195.20_r39.00_A168.50_p2.20",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 534.0, "sigmay_nm": 500.0, "p_power": 2.20,
        },
        # 2. Combo A: sx534, sy500 + a=195.30
        {
            "name": "combo_sx534_sy500_a195.30_r39.00_A168.50_p2.20",
            "a_nm": 195.30, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 534.0, "sigmay_nm": 500.0, "p_power": 2.20,
        },
        # 3. Combo B: sx534, sy500 + p=2.21
        {
            "name": "combo_sx534_sy500_a195.20_r39.00_A168.50_p2.21",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 534.0, "sigmay_nm": 500.0, "p_power": 2.21,
        },
        # 4. Combo C: sx534, sy500 + A=168.25
        {
            "name": "combo_sx534_sy500_a195.20_r39.00_A168.25_p2.20",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.25, "sigmax_nm": 534.0, "sigmay_nm": 500.0, "p_power": 2.20,
        },
        # 5. Combo D: sx534, sy500 + a=195.30 + p=2.21
        {
            "name": "combo_sx534_sy500_a195.30_r39.00_A168.50_p2.21",
            "a_nm": 195.30, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 534.0, "sigmay_nm": 500.0, "p_power": 2.21,
        },
        # 6. Combo E: sx535, sy499, a=195.20, r0=39.00, A=168.50, p=2.20
        {
            "name": "combo_sx535_sy499_a195.20_r39.00_A168.50_p2.20",
            "a_nm": 195.20, "r0_nm": 39.00, "t_nm": 150.0,
            "A_nm": 168.50, "sigmax_nm": 535.0, "sigmay_nm": 499.0, "p_power": 2.20,
        },
    ]

    print(f"Launching combo evaluation of {len(configs)} candidates across 6 workers...", flush=True)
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
                f"{res['name']:48s} | SCORE: {res['score']:.6f} | Vm: {m['Vm_lambda_n3']:.3f} | "
                f"Q_id: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm | "
                f"rej: {rej_str:10s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_end = time.time()
    print(f"\nAll evaluations complete in {t_end - t_start:.1f}s.\n", flush=True)
    print("=== TOP COMBO RESULTS SORTED BY SCORE ===")
    results.sort(key=lambda x: x["score"], reverse=True)
    for r in results:
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']:48s} | Vm: {m['Vm_lambda_n3']:.4f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm"
        )
