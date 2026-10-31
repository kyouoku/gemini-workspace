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
    print("=== Testing Synergistic Combinations ===", flush=True)

    candidates = [
        # 0. Baseline reference
        {"name": "0_baseline", "params": {}},
        
        # 1. Synergy 1: A=165, R=1.085, alpha=-0.26, rs=690, ss=120
        {
            "name": "syn1_rs690_ss120_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=690.0, ss_in=120.0),
        },
        # 2. Synergy 2: A=165, R=1.085, alpha=-0.26, rs=680, ss=120
        {
            "name": "syn2_rs680_ss120_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=680.0, ss_in=120.0),
        },
        # 3. Synergy 3: A=165, R=1.085, alpha=-0.26, rs=700, ss=120
        {
            "name": "syn3_rs700_ss120_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=700.0, ss_in=120.0),
        },
        # 4. Synergy 4: A=165, R=1.085, alpha=-0.28, rs=690, ss=120
        {
            "name": "syn4_rs690_ss120_a280",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.280, rs_in=690.0, ss_in=120.0),
        },
        # 5. Synergy 5: A=166, R=1.085, alpha=-0.26, rs=690, ss=120
        {
            "name": "syn5_A166_rs690_ss120_a260",
            "params": dict(A_core=166.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=690.0, ss_in=120.0),
        },
        # 6. Synergy 6: A=165, R=1.085, alpha=-0.26, rs=690, ss=120, p_core=2.19
        {
            "name": "syn6_p219_rs690_ss120_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=690.0, ss_in=120.0, p_core=2.19),
        },
        # 7. Synergy 7: A=165, R=1.085, alpha=-0.26, rs=690, ss=120, p_core=2.21
        {
            "name": "syn7_p221_rs690_ss120_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=690.0, ss_in=120.0, p_core=2.21),
        },
        # 8. Synergy 8: A=165, R=1.085, alpha=-0.26, rs=690, ss=110
        {
            "name": "syn8_rs690_ss110_a260",
            "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, alpha_in=-0.260, rs_in=690.0, ss_in=110.0),
        },
    ]

    results = []
    for c in candidates:
        cand = make_candidate(**c["params"])
        cand["name"] = c["name"]
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results.append((c["name"], c["params"], sc, m))
        print(f"[{c['name']}] -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} | drift: {m['cm_drift_over_a']:.4f} ({dt:.1f}s)", flush=True)

    with open("results_synergy.json", "w") as f:
        json.dump([{"name": name, "params": p, "score": sc, "metrics": m} for name, p, sc, m in results], f, indent=2)
