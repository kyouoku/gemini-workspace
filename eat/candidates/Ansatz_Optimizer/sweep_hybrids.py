#!/usr/bin/env python3
"""Systematic exploration of Hybrid A and Hybrid B architectures."""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from bench_optimizer import make_hybrid_cavity

configs = [
    # 0. Profiler champion reference
    {
        "name": "ref_profiler_a195_r39_A170_s520_p2.20",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A1_nm": 0.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
        "A2_nm": 170.0, "sigma2_nm": 520.0, "p2_power": 2.20,
    },
    # 1. Hybrid A1: A1=42, sig1x=350, sig1y=240, A2=130, sig2=520, p2=2.3
    {
        "name": "hybridA_A1_42_A2_130_s520_p2.30",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A1_nm": 42.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
        "A2_nm": 130.0, "sigma2_nm": 520.0, "p2_power": 2.30,
    },
    # 2. Hybrid A2: A1=45, sig1x=350, sig1y=240, A2=130, sig2=520, p2=2.4
    {
        "name": "hybridA_A1_45_A2_130_s520_p2.40",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A1_nm": 45.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
        "A2_nm": 130.0, "sigma2_nm": 520.0, "p2_power": 2.40,
    },
    # 3. Hybrid A3: A1=40, sig1x=340, sig1y=235, A2=135, sig2=520, p2=2.3
    {
        "name": "hybridA_A1_40_A2_135_s520_p2.30",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A1_nm": 40.0, "sigma1x_nm": 340.0, "sigma1y_nm": 235.0, "p1_power": 2.0,
        "A2_nm": 135.0, "sigma2_nm": 520.0, "p2_power": 2.30,
    },
    # 4. Hybrid A4: a=197, r0=38.7, A1=44, sig1x=350, sig1y=240, A2=130, sig2=520, p2=2.3
    {
        "name": "hybridA_a197_r38.7_A1_44_A2_130_s520_p2.30",
        "a_nm": 197.0, "r0_nm": 38.70, "t_nm": 150.0,
        "A1_nm": 44.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
        "A2_nm": 130.0, "sigma2_nm": 520.0, "p2_power": 2.30,
    },
    # 5. Hybrid A5: a=197, r0=38.7, A1=40, sig1x=350, sig1y=240, A2=135, sig2=530, p2=2.3
    {
        "name": "hybridA_a197_r38.7_A1_40_A2_135_s530_p2.30",
        "a_nm": 197.0, "r0_nm": 38.70, "t_nm": 150.0,
        "A1_nm": 40.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
        "A2_nm": 135.0, "sigma2_nm": 530.0, "p2_power": 2.30,
    },
]

print(f"{'Candidate Name':40s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s}")
print("-" * 125)

results = []

for cfg in configs:
    cand = make_hybrid_cavity(**cfg)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"{cfg['name']:40s} | GATE FAIL: {msg}")
        continue

    surr_score, surr_m = official_eval.evaluate_surrogate(cand, geom)
    ens_score, ens_m = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    rej_vm = ens_m.get("outliers_rejected", {}).get("Vm", [])
    rej_str = ",".join(s.replace("evaluator_", "") for s in rej_vm) if rej_vm else "none"

    vm = ens_m.get("Vm_lambda_n3", 0.0)
    qid = ens_m.get("Q_ideal", 0.0)
    q01 = ens_m.get("Q0_over_Q1", 0.0)
    gam = ens_m.get("Gamma_GaN", 0.0)
    wmin = geom.get("w_min_nm", 0.0)
    cm_dr = surr_m.get("cm_drift_over_a", 0.0)
    dvm = surr_m.get("dVm_rel_sigma3nm", 0.0)

    print(f"{cfg['name']:40s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | {gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s}")
    results.append((ens_score, cfg["name"], ens_m, geom))

print("\n--- Sorted by SCORE ---")
for sc, nm, m, g in sorted(results, key=lambda x: x[0], reverse=True):
    print(f"SCORE: {sc:.6f} | Name: {nm} | Vm: {m['Vm_lambda_n3']:.3f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f}")
