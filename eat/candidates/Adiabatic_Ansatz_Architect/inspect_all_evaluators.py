#!/usr/bin/env python3
import sys
import json
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import candidate.cavity_design as current_best

cand = current_best.build_cavity()

for ev_name in ["evaluator_e1_fdfd", "evaluator_e2_coupled_mode", "evaluator_e3_perturbation", "evaluator_e4_gauss_bragg", "evaluator_e5_multiscattering", "evaluator_e6_regression"]:
    mod = __import__(f"evaluators.{ev_name}", fromlist=["predict"])
    res = mod.predict(cand)
    print(f"=== {ev_name} ===")
    print(json.dumps(res, indent=2))
