import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict, compute_composite_score
from sweep import make_cavity

def compare_candidates(cases):
    print("=== Detailed Component Comparison ===")
    for name, params in cases.items():
        cand = make_cavity(**params)
        res = predict(cand, n_mc=8, seed=20261102)
        q_id = res["Q_ideal"]
        q_rob = res["Q_robust_sigma3"]
        q_ret = res["Q_retention"]
        vm = res["Vm_over_lambda_n_cubed"]
        drift = res["cm_drift_over_a"]
        dvm = res["dVm_rel_sigma3nm"]
        q0_q1 = res["Q0_over_Q1"]
        dlam = res["delta_lambda_nm"]
        gamma = res["Gamma_GaN"]
        score = res["SCORE"]
        
        # Breakdown of score factors
        f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_id) / 100.0)))
        f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_rob) / 100.0))) * min(1.15, q_ret / 0.30)
        f_q = 0.45 * f_q_ideal + 0.55 * f_q_robust
        f_vm = 5.0 / vm
        f_single = min(1.20, q0_q1 / 5.0) * min(1.10, dlam / 3.0)
        f_gamma = (gamma / 0.80) ** 2
        
        print(f"\n--- {name} ---")
        print(f"Params: A={params['A']}, p={params['p']}, sd={params['sigma_d']}")
        print(f"SCORE: {score:.6f}")
        print(f"Q_ideal: {q_id:.2f}, Q_robust: {q_rob:.2f}, Q_ret: {q_ret:.4f}")
        print(f"Vm: {vm:.4f}, drift: {drift:.4f}, dVm: {dvm:.4f}")
        print(f"Q0/Q1: {q0_q1:.2f}, dlam: {dlam:.2f}, Gamma: {gamma:.4f}")
        print(f"Factors: f_q={f_q:.4f} (f_qid={f_q_ideal:.4f}, f_qrob={f_q_robust:.4f}), f_vm={f_vm:.4f}, f_single={f_single:.4f}, f_gamma={f_gamma:.4f}")

cases = {
    "Baseline (Iteration 13 Champion)": {"A": 182.00, "p": 1.521, "sigma_d": 502.00},
    "Tuned Candidate 1 (p=1.524, sd=502.50)": {"A": 182.00, "p": 1.524, "sigma_d": 502.50},
    "Tuned Candidate 2 (p=1.524, sd=502.55)": {"A": 182.00, "p": 1.524, "sigma_d": 502.55},
    "Tuned Candidate 3 (p=1.524, sd=502.60)": {"A": 182.00, "p": 1.524, "sigma_d": 502.60},
    "Tuned Candidate 4 (p=1.525, sd=502.60)": {"A": 182.00, "p": 1.525, "sigma_d": 502.60},
    "Tuned Candidate 5 (p=1.523, sd=502.50)": {"A": 182.00, "p": 1.523, "sigma_d": 502.50},
    "Tuned Candidate 6 (A=182.02, p=1.524, sd=502.50)": {"A": 182.02, "p": 1.524, "sigma_d": 502.50},
}

compare_candidates(cases)
