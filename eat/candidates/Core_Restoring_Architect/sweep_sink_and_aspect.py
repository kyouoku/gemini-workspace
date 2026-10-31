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
    print("=== Sweep Core Aspect Ratio (sigmax / sigmay in [1.085, 1.095]) with A_core=165.0 ===", flush=True)
    # Baseline geom mean = sqrt(538.20 * 493.40) = 515.302 nm
    gm = 515.30206
    ratios = [1.080, 1.085, 1.088, 1.0908, 1.093, 1.095, 1.100]
    results_aspect = []
    for r in ratios:
        sy = gm / math.sqrt(r)
        sx = gm * math.sqrt(r)
        cand = make_candidate(A_core=165.0, sigmax=sx, sigmay=sy)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results_aspect.append((r, sx, sy, sc, m))
        print(f"R={r:.4f} (sx={sx:.1f}, sy={sy:.1f}) -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)", flush=True)

    with open("results_aspect_165.json", "w") as f:
        json.dump([{"ratio": r, "sx": sx, "sy": sy, "score": sc, "metrics": m} for r, sx, sy, sc, m in results_aspect], f, indent=2)

    print("\n=== Sweep Intermediate Sink alpha_in with A_core=165.0 ===", flush=True)
    alphas = [-0.15, -0.18, -0.21, -0.235, -0.26, -0.29]
    results_alpha = []
    for a_in in alphas:
        cand = make_candidate(A_core=165.0, alpha_in=a_in)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results_alpha.append((a_in, sc, m))
        print(f"alpha_in={a_in:6.3f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} ({dt:.1f}s)", flush=True)

    with open("results_alpha_165.json", "w") as f:
        json.dump([{"alpha_in": a, "score": sc, "metrics": m} for a, sc, m in results_alpha], f, indent=2)
