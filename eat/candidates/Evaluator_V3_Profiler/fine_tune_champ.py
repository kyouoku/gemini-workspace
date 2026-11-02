import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_aniso_pinning import make_cavity_gen

print("=== Fine-tuning around p=1.5, sd=500, R=1650 ===")
candidates = []
for p in [1.48, 1.50, 1.52, 1.55]:
    s_max = (1.0 / p) ** (1.0 / p)
    ratio = s_max * math.exp(-(s_max ** p))
    for target_max_ur in [71.5, 72.0, 72.5, 73.0, 73.2]:
        A = target_max_ur / ratio
        for sd in [480.0, 500.0, 520.0]:
            for max_r in [1620.0, 1650.0, 1680.0]:
                d = make_cavity_gen(197.0, 39.0, 150.0, A, sd, sd, p, max_r=max_r)
                gate_ok, viol, meta = surrogate_v3.check_gates(d)
                if not gate_ok:
                    continue
                res = surrogate_v3.predict(d, n_mc=8)
                score = res["SCORE"]
                q = res["Q_ideal"]
                q_rob = res["Q_robust_sigma3"]
                ret = res["Q_retention"]
                drift = res["cm_drift_over_a"]
                dvm = res["dVm_rel_sigma3nm"]
                vm = res["Vm_over_lambda_n_cubed"]
                w_min = meta["w_min_nm"]
                candidates.append((score, p, sd, max_r, A, q, q_rob, ret, drift, dvm, vm, w_min))
                if score > 0.15:
                    print(f"HIGH SCORE: {score:.6f} | p={p:.2f}, sd={sd:.0f}, R={max_r:.0f}, A={A:.1f} | Q={q:.1f}, Q_rob={q_rob:.1f}, ret={ret:.3f}, drift={drift:.4f}, w_min={w_min:.1f}")

print("\n--- TOP 10 CANDIDATES ---")
candidates.sort(key=lambda x: x[0], reverse=True)
for c in candidates[:10]:
    print(f"SCORE={c[0]:.6f} | p={c[1]:.2f}, sd={c[2]:.0f}, R={c[3]:.0f}, A={c[4]:.1f} | Q={c[5]:.1f}, Q_rob={c[6]:.1f}, ret={c[7]:.3f}, drift={c[8]:.4f}, w_min={c[11]:.1f}")
