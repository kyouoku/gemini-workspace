import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_aniso_pinning import make_cavity_gen

print("=== Sweeping max_r in [1500.0, 1850.0] nm ===")
for max_r in [1500.0, 1600.0, 1650.0, 1700.0, 1750.0, 1780.0, 1800.0, 1820.0, 1850.0]:
    d = make_cavity_gen(197.0, 39.0, 150.0, 165.0, 550.0, 550.0, 2.2, max_r=max_r)
    gate_ok, viol, meta = surrogate_v3.check_gates(d)
    if not gate_ok:
        print(f"max_r={max_r} failed gates: {viol}")
        continue
    res = surrogate_v3.predict(d, n_mc=8)
    q = res["Q_ideal"]
    q_rob = res["Q_robust_sigma3"]
    ret = res["Q_retention"]
    vm = res["Vm_over_lambda_n_cubed"]
    dvm = res["dVm_rel_sigma3nm"]
    drift = res["cm_drift_over_a"]
    score = res["SCORE"]
    n_holes = meta["n_holes"]
    print(f"max_r={max_r:.0f} (N={n_holes}) | Q={q:.1f}, Q_rob={q_rob:.1f}, ret={ret:.3f} | drift={drift:.4f}, Vm={vm:.4f}, dVm={dvm:.3f} | SCORE={score:.6f}")
