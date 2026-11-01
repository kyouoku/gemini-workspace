#!/usr/bin/env python3
"""Sweep r_out_y and A_out_y to find the optimal orthogonal conduit placement."""
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
repo_root = repo_eat.parent
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_root))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

def main():
    print(f"{'ry':>5} | {'ay':>5} | {'SCORE':>8} | {'Q0/Q1':>6} | {'Vm':>6} | {'E3_Vm':>6} | {'E2':>6} | {'E4':>6} | {'w_min':>5}")
    print("-" * 70)
    for ry in [950, 1000, 1050, 1100]:
        for ay in [-10.0, -20.0, -30.0, -40.0]:
            cand = build_orthogonal_cavity(A_out_y=ay, r_out_y=ry, p_theta_y=4.0)
            ok, msg, geom = official_eval.check_fabrication_gates(cand)
            if not ok:
                continue
            score, metrics = ensemble_eval.evaluate_ensemble(
                cand, geom, repo=repo_root, official_eval_fn=official_eval.evaluate_surrogate
            )
            raw = metrics.get("raw_predictions", {})
            e2 = raw.get("evaluator_e2_coupled_mode", {}).get("Q0_over_Q1", 0.0)
            e4 = raw.get("evaluator_e4_gauss_bragg", {}).get("Q0_over_Q1", 0.0)
            e3_vm = raw.get("evaluator_e3_perturbation", {}).get("Vm", 0.0)
            print(f"{ry:5d} | {ay:5.1f} | {score:8.6f} | {metrics.get('Q0_over_Q1'):6.3f} | {metrics.get('Vm_lambda_n3'):6.4f} | {e3_vm:6.4f} | {e2:6.4f} | {e4:6.4f} | {geom['w_min_nm']:5.2f}")

if __name__ == "__main__":
    main()
