import sys
from pathlib import Path
import math

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidate.cavity_design import build_cavity

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Fabrication Gates: ok={ok}, msg={msg}")
if ok:
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    print(f"SCORE: {score:.6f}")
    print(f"Vm: {metrics['Vm_lambda_n3']}, Q_ideal: {metrics['Q_ideal']}, Q0/Q1: {metrics['Q0_over_Q1']}, w_min: {metrics['w_min_nm']}")
