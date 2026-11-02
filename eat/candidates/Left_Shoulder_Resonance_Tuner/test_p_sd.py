import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def test_p_sd(p, sd_vals):
    print(f"\n=== Mapping cliff for p={p:.3f} across sd ===")
    for sd in sd_vals:
        cand = make_cavity(A=182.00, p=p, sigma_d=sd)
        ok, viols, meta = check_gates(cand)
        res = predict(cand, n_mc=8, seed=20261102)
        print(f"p={p:5.3f}, sd={sd:5.2f} | max_ur={res['diagnostics']['max_ur_nm']:5.2f} | "
              f"SCORE={res['SCORE']:.6f} | Q_id={res['Q_ideal']:7.1f} | Q_rob={res['Q_robust_sigma3']:7.1f} | "
              f"Q_ret={res['Q_retention']:.4f} | drift={res['cm_drift_over_a']:.4f} | w_min={res['diagnostics']['w_min_nm']:.2f}")

sds = [502.5, 502.6, 502.7, 502.8, 502.9, 503.0, 503.2, 503.5]
test_p_sd(1.522, sds)
test_p_sd(1.523, sds)
test_p_sd(1.524, sds)
test_p_sd(1.525, sds)
