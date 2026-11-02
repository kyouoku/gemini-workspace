#!/usr/bin/env python3
import json
import sys
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import predict, check_gates

configs = [
    ("Champion Peak-Q (A=189.0, p=1.550)", 189.00, 1.550),
    ("High-Q Preserved-Exponent (A=189.0, p=1.519)", 189.00, 1.519),
    ("Mid-Window Resonance (A=187.5, p=1.519)", 187.50, 1.519),
    ("Iteration 12 Baseline (A=182.1, p=1.519)", 182.10, 1.519),
]

for title, A, p in configs:
    cand = make_cavity(A=A, p=p)
    ok, viols, meta = check_gates(cand)
    res = predict(cand, n_mc=8)
    print(f"\n==========================================")
    print(f"{title}")
    print(f"==========================================")
    print(f"Gates OK: {ok} (viols: {viols})")
    print(f"N_holes: {len(cand['holes_nm'])}, w_min: {meta['w_min_nm']:.2f} nm, max_outer_r: {meta['max_outer_r_nm']:.1f} nm")
    print(f"max_ur: {res['diagnostics']['max_ur_nm']:.2f} nm, mean_rad_disp: {res['diagnostics']['mean_rad_disp_nm']:.3f} nm")
    print(f"Q_ideal: {res['Q_ideal']}, Q_robust: {res['Q_robust_sigma3']}, Q_retention: {res['Q_retention']}")
    print(f"Centroid drift (r_cm/a): {res['cm_drift_over_a']} (<= 0.40 target)")
    print(f"Mode volume Vm: {res['Vm_over_lambda_n_cubed']}, dVm_rel: {res['dVm_rel_sigma3nm']}")
    print(f"Q0/Q1: {res['Q0_over_Q1']}, delta_lambda: {res['delta_lambda_nm']} nm, Gamma_GaN: {res['Gamma_GaN']}")
    print(f"SCORE: {res['SCORE']}")
