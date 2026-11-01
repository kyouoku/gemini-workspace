#!/usr/bin/env python3
"""Test higher angular powers p_theta_y to isolate y-axis without shifting oblique lattice sites."""
import math
import sys
from pathlib import Path
repo_eat = Path(__file__).resolve().parent.parent.parent
repo_root = repo_eat.parent
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_root))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

def test_higher_power():
    print(f"{'p_theta':>7} | {'A_y':>5} | {'SCORE':>8} | {'Q0/Q1':>6} | {'Vm':>6} | {'E3_Vm':>6} | {'E2':>6} | {'E4':>6} | {'w_min':>5}")
    print("-" * 75)
    
    for p_pow in [4.0, 6.0, 8.0, 10.0, 12.0, 16.0]:
        for a_y in [-5.0, -10.0, -20.0, -30.0, 5.0, 10.0]:
            cand = build_orthogonal_cavity(A_out_y=a_y, p_theta_y=p_pow)
            ok, msg, geom = official_eval.check_fabrication_gates(cand)
            if not ok:
                continue
            
            # Check E3 reference lattice stability first
            holes = [(h[0], h[1]) for h in cand["holes_nm"]]
            n = len(holes)
            dists = [min(math.hypot(holes[i][0]-holes[j][0], holes[i][1]-holes[j][1]) for j in range(n) if i!=j) for i in range(n)]
            import statistics
            a_init = statistics.median(dists)
            n_flt = holes[170][1] / (a_init * math.sqrt(3)/2)
            if round(n_flt) != 2:
                # E3 cliff triggered!
                print(f"{p_pow:7.1f} | {a_y:5.1f} | [CLIFF] a_init={a_init:.2f}, n_flt={n_flt:.4f}")
                continue
            
            score, metrics = ensemble_eval.evaluate_ensemble(
                cand, geom, repo=repo_root, official_eval_fn=official_eval.evaluate_surrogate
            )
            raw = metrics.get("raw_predictions", {})
            e2_q01 = raw.get("evaluator_e2_coupled_mode", {}).get("Q0_over_Q1", 0.0)
            e4_q01 = raw.get("evaluator_e4_gauss_bragg", {}).get("Q0_over_Q1", 0.0)
            e3_vm = raw.get("evaluator_e3_perturbation", {}).get("Vm", 0.0)
            
            print(f"{p_pow:7.1f} | {a_y:5.1f} | {score:8.6f} | {metrics.get('Q0_over_Q1'):6.3f} | {metrics.get('Vm_lambda_n3'):6.4f} | {e3_vm:6.4f} | {e2_q01:6.4f} | {e4_q01:6.4f} | {geom['w_min_nm']:5.2f}")

if __name__ == "__main__":
    test_higher_power()
