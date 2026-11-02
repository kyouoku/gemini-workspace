import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def test_A_sweep(p=1.524, sd=502.0):
    print(f"\n=== Sweep A for p={p:.3f}, sd={sd:.1f} ===")
    for A in np.linspace(182.00, 182.40, 17):
        cand = make_cavity(A=float(A), p=p, sigma_d=sd)
        res = predict(cand, n_mc=8, seed=20261102)
        print(f"A={A:6.2f} | max_ur={res['diagnostics']['max_ur_nm']:5.2f} | "
              f"SCORE={res['SCORE']:.6f} | Q_id={res['Q_ideal']:7.1f} | Q_rob={res['Q_robust_sigma3']:7.1f} | "
              f"Q_ret={res['Q_retention']:.4f} | drift={res['cm_drift_over_a']:.4f}")

test_A_sweep(p=1.524, sd=502.0)
test_A_sweep(p=1.524, sd=501.5)
test_A_sweep(p=1.524, sd=501.0)
