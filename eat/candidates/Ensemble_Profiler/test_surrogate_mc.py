#!/usr/bin/env python3
"""Check surrogate MC disorder on the candidates."""
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent.parent
EAT_DIR = REPO_ROOT / "gemini-workspace" / "eat" if (REPO_ROOT / "gemini-workspace" / "eat").is_dir() else REPO_ROOT / "eat"
sys.path.insert(0, str(EAT_DIR))

import eval as official_eval
from inspect_models import make_cavity_design

configs = [
    ("Current candidate (A=200, sig=655, p=2.30)", 197.0, 38.7, 200.0, 655.0, 2.30),
    ("Sweet Spot 1 (A=170, sig=655, p=2.30)", 197.0, 38.7, 170.0, 655.0, 2.30),
    ("Sweet Spot 2 (A=170, sig=520, p=2.20)", 197.0, 38.7, 170.0, 520.0, 2.20),
    ("Sweet Spot 3 (A=140, sig=655, p=2.30)", 197.0, 38.7, 140.0, 655.0, 2.30),
]

for label, a, r0, A, sig, p in configs:
    d = make_cavity_design(a_nm=a, r0_nm=r0, A_nm=A, sigma_d_nm=sig, p_power=p)
    ok, msg, geom = official_eval.check_fabrication_gates(d)
    sc, m = official_eval.evaluate_surrogate(d, geom)
    print(f"\n{label}:")
    print(f"  Surrogate SCORE: {sc:.6f}")
    print(f"  Q_retention: {m['Q_retention']:.4f} (gate >= 0.30)")
    print(f"  dVm_rel: {m['dVm_rel_sigma3nm']:.4f} (gate <= 0.20)")
    print(f"  cm_drift: {m['cm_drift_over_a']:.4f} (gate <= 0.50)")
    print(f"  Vm: {m['Vm_lambda_n3']:.4f} (target [1.5, 5.0])")
    print(f"  w_min: {m['w_min_nm']:.2f} nm (gate >= 40 nm)")
