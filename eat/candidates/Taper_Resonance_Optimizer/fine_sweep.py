#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import predict

def fine_sweep():
    print(f"{'A':>6} {'p':>6} {'max_ur':>7} {'Q_ideal':>8} {'Q_rob':>8} {'Q_ret':>7} {'drift':>7} {'SCORE':>9}")
    # Fix p = 1.519 (or 1.51, 1.52, 1.53, etc.) and sweep A
    for p in [1.510, 1.519, 1.525, 1.530, 1.535, 1.540]:
        print(f"\n--- Testing p = {p:.3f} ---")
        for A in np.linspace(182.0, 189.0, 15):
            cand = make_cavity(A=A, p=p)
            res = predict(cand, n_mc=8)
            ur = res["diagnostics"]["max_ur_nm"]
            qi = res["Q_ideal"]
            qr = res["Q_robust_sigma3"]
            qret = res["Q_retention"]
            drift = res["cm_drift_over_a"]
            sc = res["SCORE"]
            print(f"{A:6.2f} {p:6.3f} {ur:7.2f} {qi:8.1f} {qr:8.1f} {qret:7.4f} {drift:7.4f} {sc:9.6f}")

if __name__ == "__main__":
    fine_sweep()
