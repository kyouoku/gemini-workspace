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
    print("=== Fine-Tuning Around Champion Sink (rs_in~690, ss_in~130, alpha~-0.26, A=165) ===", flush=True)

    candidates = [
        # Grid around rs_in=690, ss_in=130, alpha=-0.26
        {"name": "c1_rs685_ss130_a260", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=685.0, ss_in=130.0, alpha_in=-0.260)},
        {"name": "c2_rs690_ss130_a260", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=690.0, ss_in=130.0, alpha_in=-0.260)},
        {"name": "c3_rs695_ss130_a260", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=695.0, ss_in=130.0, alpha_in=-0.260)},
        {"name": "c4_rs690_ss125_a260", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=690.0, ss_in=125.0, alpha_in=-0.260)},
        {"name": "c5_rs690_ss135_a260", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=690.0, ss_in=135.0, alpha_in=-0.260)},
        {"name": "c6_rs690_ss130_a250", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=690.0, ss_in=130.0, alpha_in=-0.250)},
        {"name": "c7_rs690_ss130_a270", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=690.0, ss_in=130.0, alpha_in=-0.270)},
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

    with open("results_optimal_sink.json", "w") as f:
        json.dump([{"name": name, "params": p, "score": sc, "metrics": m} for name, p, sc, m in results], f, indent=2)
