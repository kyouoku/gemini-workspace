#!/usr/bin/env python3
"""Investigate p between 1.510 and 1.515."""
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

for p_val in np.linspace(1.510, 1.516, 13):
    cand = make_cavity(p=p_val, r0_nm=39.20, sigma_d=502.0, A=182.0)
    res = predict(cand, n_mc=8)
    print(f"p={p_val:.4f} | SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, "
          f"Q_ret={res['Q_retention']:.4f}, drift={res['cm_drift_over_a']:.4f}, max_ur={res['diagnostics']['max_ur_nm']:.2f}")
