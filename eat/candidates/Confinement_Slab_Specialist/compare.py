#!/usr/bin/env python3
"""Direct side-by-side comparison between Iteration 12 champion and Iteration 13 candidates."""
import sys
from pathlib import Path
repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))
import eat.candidate.cavity_design as cd
from eat.candidates.Confinement_Slab_Specialist.explore_peak import make_cand
from eat.evaluators.v3.surrogate_v3 import predict

base = cd.build_cavity()
res_base = predict(base, n_mc=8)

cand_3920 = make_cand(A=182.0, p=1.521, sigma_d=502.0, r0_nm=39.20, t_nm=150.0)
res_3920 = predict(cand_3920, n_mc=8)

cand_3925 = make_cand(A=182.0, p=1.523, sigma_d=502.0, r0_nm=39.25, t_nm=150.0)
res_3925 = predict(cand_3925, n_mc=8)

print("=== Comparison under predict(n_mc=8) ===")
for name, r in [('Baseline Champion (Iter 12)', res_base), ('Cand r0=39.20', res_3920), ('Cand r0=39.25', res_3925)]:
    print(f"{name}:")
    print(f"  SCORE: {r['SCORE']:.6f}")
    print(f"  Q_ideal: {r['Q_ideal']:.2f}")
    print(f"  Q_robust: {r['Q_robust_sigma3']:.2f}")
    print(f"  Q_retention: {r['Q_retention']:.4f}")
    print(f"  cm_drift: {r['cm_drift_over_a']:.4f}")
    print(f"  dVm_rel: {r['dVm_rel_sigma3nm']:.4f}")
    print(f"  Gamma_GaN: {r['Gamma_GaN']:.4f}")
    print(f"  Q0/Q1: {r['Q0_over_Q1']:.3f}")
    print(f"  delta_lambda: {r['delta_lambda_nm']:.3f}")
    print(f"  w_min: {r['diagnostics']['w_min_nm']:.2f}")
