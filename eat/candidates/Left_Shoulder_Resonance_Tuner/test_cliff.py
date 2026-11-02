import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def test_point(A, p, sd):
    cand = make_cavity(A=A, p=p, sigma_d=sd)
    ok, viols, meta = check_gates(cand)
    res = predict(cand, n_mc=8, seed=20261102)
    print(f"A={A:6.2f}, p={p:5.3f}, sd={sd:5.2f} | max_ur={res['diagnostics']['max_ur_nm']:5.2f} | "
          f"SCORE={res['SCORE']:.6f} | Q_id={res['Q_ideal']:7.1f} | Q_rob={res['Q_robust_sigma3']:7.1f} | "
          f"Q_ret={res['Q_retention']:.4f} | drift={res['cm_drift_over_a']:.4f} | w_min={res['diagnostics']['w_min_nm']:.2f}")
    return res

print("=== Mapping cliff around sd=502.0 ~ 502.5 at A=182.00, p=1.521 ===")
for sd in [502.0, 502.2, 502.4, 502.5, 502.52, 502.54, 502.55, 502.56, 502.60]:
    test_point(182.00, 1.521, sd)

print("\n=== Mapping cliff around sd=502.0 ~ 502.5 at A=182.00, p=1.524 ===")
for sd in [502.0, 502.2, 502.4, 502.5, 502.52, 502.54, 502.55, 502.56, 502.60]:
    test_point(182.00, 1.524, sd)
