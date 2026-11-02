import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def test_sigma5(name, cand):
    res3 = predict(cand, n_mc=8, sigma_nm=3.0, seed=20261102)
    res5 = predict(cand, n_mc=8, sigma_nm=5.0, seed=20261102)
    print(f"\n=== {name} ===")
    print(f"  sigma=3.0nm: SCORE={res3['SCORE']:.6f}, Q_id={res3['Q_ideal']:.1f}, Q_rob={res3['Q_robust_sigma3']:.1f}, Q_ret={res3['Q_retention']:.4f}, drift={res3['cm_drift_over_a']:.4f}")
    print(f"  sigma=5.0nm: SCORE={res5['SCORE']:.6f}, Q_id={res5['Q_ideal']:.1f}, Q_rob={res5['Q_robust_sigma3']:.1f}, Q_ret={res5['Q_retention']:.4f}, drift={res5['cm_drift_over_a']:.4f}")

test_sigma5("Baseline (Iteration 13 Champion)", make_cavity(A=182.00, p=1.521, sigma_d=502.00))
test_sigma5("Candidate 1 (A=182.00, p=1.524, sd=502.50)", make_cavity(A=182.00, p=1.524, sigma_d=502.50))
test_sigma5("Candidate Safe (A=182.00, p=1.524, sd=502.00)", make_cavity(A=182.00, p=1.524, sigma_d=502.00))
