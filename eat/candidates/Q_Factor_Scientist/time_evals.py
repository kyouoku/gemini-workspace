import time
import sys
import inspect
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import eval as official_eval
from candidate.cavity_design import build_cavity
import evaluators.ensemble as ensemble_eval

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Gates: {ok}, {msg}", flush=True)

# Measure individual sub-evaluators
evaluators_dir = repo_eat / "evaluators"
for py_path in sorted(evaluators_dir.glob("evaluator_*.py")):
    ev_name = py_path.stem
    mod = ensemble_eval.load_python_module(f"sub_{ev_name}", py_path)
    if mod is None:
        continue
    t0 = time.time()
    kwargs = {}
    try:
        if hasattr(mod, "predict"):
            sig = inspect.signature(mod.predict)
            for param_name in ("num_mc_seeds", "n_mc_seeds", "n_mc", "mc_seeds", "n_runs"):
                if param_name in sig.parameters:
                    kwargs[param_name] = 1
            res = mod.predict(cand, **kwargs)
        elif hasattr(mod, "evaluate"):
            res = mod.evaluate(cand)
    except Exception as exc:
        print(f"{ev_name} failed: {exc}", flush=True)
        continue
    t_ev = time.time() - t0
    norm_res = ensemble_eval.normalize_prediction_dict(res)
    print(f"{ev_name}: {t_ev:.3f}s | Q_ideal={norm_res.get('Q_ideal')}, Vm={norm_res.get('Vm')}, Q0/Q1={norm_res.get('Q0_over_Q1')}", flush=True)
