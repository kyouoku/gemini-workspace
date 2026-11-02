import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_aniso_pinning import make_cavity_gen

print("=== Profiling the Sub-5.0 Vm Regime (a < 194.0, max_ur < 66.0) ===")
# In this regime, Vm in [1.5, 5.0], so f_vm reaches ~1.12!
# Let's see what the score and metrics are!

results = []
for a in [192.0, 193.0, 193.5, 193.8]:
    for p in [1.5, 1.8, 2.0, 2.2]:
        s_max = (1.0 / p) ** (1.0 / p)
        ratio = s_max * math.exp(-(s_max ** p))
        for target_max_ur in [55.0, 60.0, 64.0, 65.5]:
            A = target_max_ur / ratio
            for sd in [450.0, 500.0, 550.0]:
                for max_r in [1650.0, 1800.0]:
                    d = make_cavity_gen(a, 39.0, 150.0, A, sd, sd, p, max_r=max_r)
                    gate_ok, viol, meta = surrogate_v3.check_gates(d)
                    if not gate_ok:
                        continue
                    res = surrogate_v3.predict(d, n_mc=4)
                    score = res["SCORE"]
                    q = res["Q_ideal"]
                    q_rob = res["Q_robust_sigma3"]
                    ret = res["Q_retention"]
                    vm = res["Vm_over_lambda_n_cubed"]
                    drift = res["cm_drift_over_a"]
                    w_min = meta["w_min_nm"]
                    max_ur = res["diagnostics"]["max_ur_nm"]
                    results.append((score, a, p, sd, target_max_ur, q, q_rob, ret, vm, drift, w_min))

results.sort(key=lambda x: x[0], reverse=True)
print("\n--- TOP 10 CANDIDATES IN SUB-5.0 Vm REGIME ---")
for r in results[:10]:
    print(f"SCORE={r[0]:.6f} | a={r[1]:.1f}, p={r[2]:.1f}, sd={r[3]:.0f}, ur={r[4]:.1f} | Q={r[5]:.1f}, rob={r[6]:.1f}, ret={r[7]:.3f} | Vm={r[8]:.4f}, drift={r[9]:.4f}, w_min={r[10]:.1f}")
