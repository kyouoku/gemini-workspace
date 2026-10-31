#!/usr/bin/env python3
"""Fine sweep around Sweet Spot 2 (compact envelope)."""
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent.parent
EAT_DIR = REPO_ROOT / "gemini-workspace" / "eat" if (REPO_ROOT / "gemini-workspace" / "eat").is_dir() else REPO_ROOT / "eat"
sys.path.insert(0, str(EAT_DIR))

import eval as official_eval
from evaluators import ensemble as ens_mod
from inspect_models import make_cavity_design

configs = [
    # (a, r0, A, sigma_d, p)
    (197.0, 38.7, 160.0, 500.0, 2.10),
    (197.0, 38.7, 170.0, 500.0, 2.20),
    (197.0, 38.7, 160.0, 520.0, 2.10),
    (197.0, 38.7, 170.0, 520.0, 2.20),
    (197.0, 38.7, 180.0, 520.0, 2.20),
    (197.0, 38.7, 170.0, 540.0, 2.20),
    (197.0, 38.7, 180.0, 540.0, 2.25),
    (197.0, 38.7, 190.0, 540.0, 2.25),
    (195.0, 39.0, 170.0, 520.0, 2.20),
    (195.0, 39.0, 180.0, 530.0, 2.20),
    (197.0, 42.0, 170.0, 520.0, 2.20),
]

print(f"{'Config':32s} | {'Ens SCORE':9s} | {'Surr SC':8s} | {'Ens Vm':6s} | {'Surr Vm':7s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'cm_drift':8s} | {'w_min':5s} | {'Rej Vm':10s}")
print("-" * 125)

for a, r0, A, sig, p in configs:
    label = f"a{a:.0f}_r{r0:.1f}_A{A:.0f}_s{sig:.0f}_p{p:.2f}"
    d = make_cavity_design(a_nm=a, r0_nm=r0, A_nm=A, sigma_d_nm=sig, p_power=p)
    ok, msg, geom = official_eval.check_fabrication_gates(d)
    if not ok:
        print(f"{label:32s} | GATE FAIL: {msg}")
        continue
    surr_sc, surr_m = official_eval.evaluate_surrogate(d, geom)
    ens_sc, ens_m = ens_mod.evaluate_ensemble(
        d, geom, EAT_DIR.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    rej_vm = ens_m.get("outliers_rejected", {}).get("Vm", [])
    rej_str = ",".join(s.replace("evaluator_", "") for s in rej_vm) if rej_vm else "none"
    print(f"{label:32s} | {ens_sc:9.6f} | {surr_sc:8.6f} | {ens_m.get('Vm_lambda_n3'):6.2f} | {surr_m.get('Vm_lambda_n3'):7.2f} | {ens_m.get('Q_ideal'):7.1f} | {ens_m.get('Q0_over_Q1'):5.2f} | {surr_m.get('cm_drift_over_a'):8.4f} | {geom.get('w_min_nm'):5.2f} | {rej_str:10s}")
