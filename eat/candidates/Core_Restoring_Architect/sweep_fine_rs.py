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
    print("=== Fine-Tuning rs_in in [675, 685] with ss_in in [130, 135] ===", flush=True)

    candidates = [
        {"name": "f1_rs680_ss130", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=680.0, ss_in=130.0, alpha_in=-0.260)},
        {"name": "f2_rs675_ss130", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=675.0, ss_in=130.0, alpha_in=-0.260)},
        {"name": "f3_rs680_ss135", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=680.0, ss_in=135.0, alpha_in=-0.260)},
        {"name": "f4_rs685_ss132", "params": dict(A_core=165.0, sigmax=536.8, sigmay=494.7, rs_in=685.0, ss_in=132.0, alpha_in=-0.260)},
    ]

    for c in candidates:
        cand = make_candidate(**c["params"])
        cand["name"] = c["name"]
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        print(f"[{c['name']}] -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} | drift: {m['cm_drift_over_a']:.4f} ({dt:.1f}s)", flush=True)
