#!/usr/bin/env python3
"""Profile each evaluator individually on best_ansatz."""
import sys
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
from evaluators.ensemble import load_python_module, normalize_prediction_dict
from candidates.Ansatz_Architect.best_ansatz import build_cavity

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)

evaluators_dir = repo_eat / "evaluators"
print("Checking evaluator times:")
for py_path in sorted(evaluators_dir.glob("evaluator_*.py")):
    ev_name = py_path.stem
    mod = load_python_module(f"sub_{ev_name}", py_path)
    if mod is None:
        continue
    t0 = time.time()
    if hasattr(mod, "predict"):
        res = mod.predict(cand, num_mc_seeds=1)
    elif hasattr(mod, "evaluate"):
        res = mod.evaluate(cand)
    t1 = time.time()
    print(f"  {ev_name}: {t1-t0:.2f}s -> {normalize_prediction_dict(res)}")

t0 = time.time()
score, off_m = official_eval.evaluate_surrogate(cand, geom)
t1 = time.time()
print(f"  official_eval.evaluate_surrogate: {t1-t0:.2f}s -> SCORE={score:.6f}")
