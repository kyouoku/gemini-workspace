import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

from sweep_a import build_a_sweep

print("=== Fine sweep a around 197.0 nm ===")
for da in [-0.5, -0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4, 0.5]:
    a = 197.0 + da
    cand = build_a_sweep(a_nm=a)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        continue
    score, met = official_eval.evaluate_surrogate(cand, geom)
    print(f"a={a:6.2f} | SCORE={score:.6f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | Vm={met['Vm_lambda_n3']:.4f}")
