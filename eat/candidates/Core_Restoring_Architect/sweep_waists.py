#!/usr/bin/env python3
import math
import sys
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval
from sweep_core import make_candidate, eval_cand

if __name__ == "__main__":
    print("=== Sweep Core Waists Scale Factor rho ===")
    # Baseline: sigmax=538.20, sigmay=493.40 (geometric mean ~ 515.3 nm, ratio = 1.0908)
    base_sx = 538.20
    base_sy = 493.40
    
    rho_list = [0.94, 0.96, 0.98, 1.00, 1.02]
    results_rho = []
    for rho in rho_list:
        sx = base_sx * rho
        sy = base_sy * rho
        cand = make_candidate(sigmax=sx, sigmay=sy)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results_rho.append((rho, sx, sy, sc, m))
        print(f"rho={rho:.3f} (sx={sx:.1f}, sy={sy:.1f}) -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} | drift: {m['cm_drift_over_a']:.4f} ({dt:.1f}s)")
        print(f"   Raw Vm: off={m['raw_predictions']['eat_eval_official']['Vm']:.3f}, E3={m['raw_predictions']['evaluator_e3_perturbation']['Vm']:.3f}, E4={m['raw_predictions']['evaluator_e4_gauss_bragg']['Vm']:.3f}, E1={m['raw_predictions']['evaluator_e1_fdfd']['Vm']:.3f}, E2={m['raw_predictions']['evaluator_e2_coupled_mode']['Vm']:.3f}")
        print(f"   Outliers: {m['outliers_rejected']}")

    with open("results_rho.json", "w") as f:
        json.dump([{"rho": r, "sx": sx, "sy": sy, "score": sc, "metrics": m} for r, sx, sy, sc, m in results_rho], f, indent=2)
