import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_aniso_pinning import make_cavity_gen

print("=== Testing sigma_d in [500, 750] nm with p in [1.2, 1.8] ===")
results = []
for p in [1.2, 1.4, 1.5, 1.6]:
    s_max = (1.0 / p) ** (1.0 / p)
    ratio = s_max * math.exp(-(s_max ** p))
    A_target = 73.2 / ratio
    for sd in [500.0, 550.0, 600.0, 650.0, 700.0]:
        for max_r in [1650.0, 1800.0]:
            d = make_cavity_gen(197.0, 39.0, 150.0, A_target, sd, sd, p, max_r=max_r)
            gate_ok, viol, meta = surrogate_v3.check_gates(d)
            if not gate_ok:
                continue
            coords = meta["coords"]
            radii = meta["radii"]
            res = surrogate_v3.predict(d, n_mc=4)
            score = res["SCORE"]
            q = res["Q_ideal"]
            ret = res["Q_retention"]
            drift = res["cm_drift_over_a"]
            w_min = meta["w_min_nm"]
            max_ur = res["diagnostics"]["max_ur_nm"]
            results.append((score, p, sd, max_r, A_target, q, ret, drift, w_min, max_ur))
            print(f"p={p:.1f}, sd={sd:.0f}, R={max_r:.0f} | A={A_target:.1f}, max_ur={max_ur:.2f}, w_min={w_min:.1f} | Q={q:.1f}, ret={ret:.3f}, drift={drift:.4f} | SCORE={score:.6f}")

print("\n--- TOP CONFIGURATIONS ---")
results.sort(key=lambda x: x[0], reverse=True)
for r in results[:5]:
    print(f"SCORE={r[0]:.6f} | p={r[1]:.1f}, sd={r[2]:.0f}, R={r[3]:.0f}, A={r[4]:.1f} | Q={r[5]:.1f}, ret={r[6]:.3f}, drift={r[7]:.4f}")
