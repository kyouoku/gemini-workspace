#!/usr/bin/env python3
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

print("=== Testing p in [1.513, 1.520] at sd=502.2 and sd=502.4 ===")
for sd in [502.2, 502.3, 502.4, 502.5]:
    for p in [1.5130, 1.5135, 1.5140, 1.5145, 1.5150, 1.5160, 1.5180, 1.5200]:
        cand = make_cavity(a_nm=197.0, r0_nm=39.30, t_nm=150.0, p=p, sigma_d=sd, A=182.0)
        res = predict(cand, n_mc=8)
        print(f"sd={sd:.1f}, p={p:.4f} | SCORE={res['SCORE']:.6f}, Q_id={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, "
              f"Q_ret={res['Q_retention']:.4f}, drift={res['cm_drift_over_a']:.4f}, dVm={res['dVm_rel_sigma3nm']:.4f}")
