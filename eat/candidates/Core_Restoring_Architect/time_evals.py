import time
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
from candidate.cavity_design import build_cavity

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)

t0 = time.time()
surr_score, surr_m = official_eval.evaluate_surrogate(cand, geom)
t_surr = time.time() - t0
print(f"Official surrogate time: {t_surr:.3f} s")

evaluators_dir = repo_eat / "evaluators"
for py_path in sorted(evaluators_dir.glob("evaluator_*.py")):
    ev_name = py_path.stem
    import importlib.util
    spec = importlib.util.spec_from_file_location(ev_name, str(py_path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    t0 = time.time()
    if hasattr(mod, "predict"):
        res = mod.predict(cand)
    elif hasattr(mod, "evaluate"):
        res = mod.evaluate(cand)
    dt = time.time() - t0
    print(f"{ev_name}: {dt:.3f} s")
