#!/usr/bin/env python3
import time
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import eval as official_eval
from eval_helper import make_cavity

cand = make_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)

t0 = time.time()
sc, m = official_eval.evaluate_surrogate(cand, geom)
print(f"evaluate_surrogate (ideal + 8 MC trials): {time.time() - t0:.2f} s")

for ev_path in sorted((eat_dir / "evaluators").glob("evaluator_*.py")):
    ev_name = ev_path.stem
    if ev_name == "evaluator_e1_fdfd":
        continue
    import importlib.util
    spec = importlib.util.spec_from_file_location(ev_name, str(ev_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    t0 = time.time()
    if hasattr(mod, "predict"):
        try:
            res = mod.predict(cand)
        except Exception as e:
            res = str(e)
    elif hasattr(mod, "evaluate"):
        res = mod.evaluate(cand)
    print(f"{ev_name}: {time.time() - t0:.2f} s")
