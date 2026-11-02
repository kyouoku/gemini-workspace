import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def test_p_cliff():
    print("=== Testing A cliff across p for sd=502.0 ===")
    for p in [1.518, 1.520, 1.521, 1.522, 1.524, 1.526, 1.528, 1.530]:
        for A in [182.00, 182.02, 182.04, 182.06, 182.08, 182.10]:
            cand = make_cavity(A=A, p=p, sigma_d=502.0)
            res = predict(cand, n_mc=8, seed=20261102)
            if res['Q_robust_sigma3'] > 1000.0:
                print(f"PASS: p={p:.3f}, A={A:.2f} | score={res['SCORE']:.6f} | Q_id={res['Q_ideal']:.1f} | Q_rob={res['Q_robust_sigma3']:.1f} | Q_ret={res['Q_retention']:.4f}")
            else:
                print(f"CLIFF: p={p:.3f}, A={A:.2f} | score={res['SCORE']:.6f} | Q_rob={res['Q_robust_sigma3']:.1f}")
                break

test_p_cliff()
