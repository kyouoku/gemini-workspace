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
    print("=== Fine Sweep A_core in [164.0, 169.0] ===")
    a_core_list = [164.0, 165.0, 166.0, 167.0, 168.0, 168.5, 169.0]
    results = []
    for a_c in a_core_list:
        cand = make_candidate(A_core=a_c)
        t0 = time.time()
        sc, m = eval_cand(cand)
        dt = time.time() - t0
        results.append((a_c, sc, m))
        print(f"A_core={a_c:5.1f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} | drift: {m['cm_drift_over_a']:.4f} ({dt:.1f}s)", flush=True)
        print(f"   Raw Vm: off={m['raw_predictions']['eat_eval_official']['Vm']:.3f}, E3={m['raw_predictions']['evaluator_e3_perturbation']['Vm']:.3f}, E4={m['raw_predictions']['evaluator_e4_gauss_bragg']['Vm']:.3f}, E1={m['raw_predictions']['evaluator_e1_fdfd']['Vm']:.3f}, E2={m['raw_predictions']['evaluator_e2_coupled_mode']['Vm']:.3f}", flush=True)

    with open("results_A_fine.json", "w") as f:
        json.dump([{"A_core": a, "score": sc, "metrics": m} for a, sc, m in results], f, indent=2)
