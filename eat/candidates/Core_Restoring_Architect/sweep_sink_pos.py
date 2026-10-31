#!/usr/bin/env python3
import math
import sys
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
from sweep_core import make_candidate, eval_cand

if __name__ == "__main__":
    print("=== Sweep Intermediate Sink rs_in and ss_in with A_core=165.0, sx=536.8, sy=494.7, alpha_in=-0.260 ===", flush=True)
    
    # Baseline for this test
    base_params = dict(
        A_core=165.0,
        sigmax=536.8,
        sigmay=494.7,
        alpha_in=-0.260,
    )
    
    rs_list = [690.0, 710.0, 725.0, 740.0, 760.0]
    results_rs = []
    print("\n--- Sweep rs_in ---", flush=True)
    for rs in rs_list:
        cand = make_candidate(**base_params, rs_in=rs)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results_rs.append((rs, sc, m))
        print(f"rs_in={rs:5.1f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)", flush=True)

    with open("results_rs_165.json", "w") as f:
        json.dump([{"rs_in": rs, "score": sc, "metrics": m} for rs, sc, m in results_rs], f, indent=2)

    ss_list = [110.0, 120.0, 130.0, 140.0, 150.0]
    results_ss = []
    print("\n--- Sweep ss_in ---", flush=True)
    for ss in ss_list:
        cand = make_candidate(**base_params, ss_in=ss)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results_ss.append((ss, sc, m))
        print(f"ss_in={ss:5.1f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)", flush=True)

    with open("results_ss_165.json", "w") as f:
        json.dump([{"ss_in": ss, "score": sc, "metrics": m} for ss, sc, m in results_ss], f, indent=2)
