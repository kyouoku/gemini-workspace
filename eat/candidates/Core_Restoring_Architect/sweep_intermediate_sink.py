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
    print("=== Sweep Intermediate Sink Parameters ===")
    
    # 1. Sweep alpha_in around -0.235
    print("\n--- 1. Sweep alpha_in ---")
    alpha_list = [-0.18, -0.20, -0.22, -0.235, -0.25, -0.27]
    for a_in in alpha_list:
        cand = make_candidate(alpha_in=a_in)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        print(f"alpha_in={a_in:6.3f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)")

    # 2. Sweep rs_in around 725 nm
    print("\n--- 2. Sweep rs_in ---")
    rs_list = [680.0, 700.0, 725.0, 745.0, 770.0]
    for rs in rs_list:
        cand = make_candidate(rs_in=rs)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        print(f"rs_in={rs:6.1f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)")
