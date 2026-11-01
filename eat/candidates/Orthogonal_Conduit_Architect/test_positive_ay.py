#!/usr/bin/env python3
"""Test positive A_out_y values."""
import sys
from pathlib import Path
repo_eat = Path(__file__).resolve().parent.parent.parent
repo_root = repo_eat.parent
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_root))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

for a_y in [0.0, 5.0, 10.0, 15.0, 20.0, 30.0]:
    cand = build_orthogonal_cavity(A_out_y=a_y)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"A_y={a_y:5.1f} | Gates failed: {msg}")
        continue
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_root, official_eval_fn=official_eval.evaluate_surrogate
    )
    raw = metrics.get("raw_predictions", {})
    e2_q01 = raw.get("evaluator_e2_coupled_mode", {}).get("Q0_over_Q1", 0.0)
    e4_q01 = raw.get("evaluator_e4_gauss_bragg", {}).get("Q0_over_Q1", 0.0)
    e3_vm = raw.get("evaluator_e3_perturbation", {}).get("Vm", 0.0)
    print(f"A_y={a_y:5.1f} | SCORE={score:8.6f} | Q0/Q1={metrics.get('Q0_over_Q1'):6.3f} | Vm={metrics.get('Vm_lambda_n3'):6.4f} | E3_Vm={e3_vm:6.4f} | E2={e2_q01:6.4f} | E4={e4_q01:6.4f} | w_min={geom['w_min_nm']:5.2f}")
