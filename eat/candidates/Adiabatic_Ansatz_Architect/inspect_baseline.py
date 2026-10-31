import sys
import json
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval
import candidate.cavity_design as cavity_design

cand = cavity_design.build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
score, met = ensemble_eval.evaluate_ensemble(
    cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
)
print("SCORE:", score)
print("Metrics summary:")
for k in [
    "Q_ideal",
    "Q_robust_sigma3nm",
    "Q_retention",
    "Vm_lambda_n3",
    "Q0_over_Q1",
    "Gamma_GaN",
    "delta_lambda_nm",
    "w_min_nm",
]:
    print(f"  {k}: {met[k]}")
print("Outliers rejected:", met["outliers_rejected"])
print("Q0_over_Q1 raw predictions:")
for ev, p in met["raw_predictions"].items():
    if "Q0_over_Q1" in p:
        print(f"  {ev:30s}: {p['Q0_over_Q1']}")
print("Vm raw predictions:")
for ev, p in met["raw_predictions"].items():
    if "Vm" in p:
        print(f"  {ev:30s}: {p['Vm']}")
