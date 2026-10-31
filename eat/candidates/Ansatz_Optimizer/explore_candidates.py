#!/usr/bin/env python3
"""Batch evaluation of promising Hybrid A and Hybrid B candidates with real-time flushing."""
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

SQRT3_2 = math.sqrt(3.0) / 2.0


def make_candidate_cavity(
    a_nm: float = 195.0,
    r0_nm: float = 39.0,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    # Elliptic or isotropic single envelope:
    A_nm: float = 170.0,
    sigmax_nm: float = 520.0,
    sigmay_nm: float = 520.0,
    p_power: float = 2.20,
    # Optional dual-scale core (if A1 > 0):
    A1_nm: float = 0.0,
    sigma1x_nm: float = 350.0,
    sigma1y_nm: float = 280.0,
    p1_power: float = 2.0,
    n_rings: int = 12,
    name: str = "cand",
) -> dict[str, Any]:
    holes: list[tuple[float, float]] = []

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # Main compact envelope (elliptic or isotropic)
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u_main = A_nm * s * math.exp(-(s ** p_power))

                # Optional gentle core addition
                if A1_nm > 0.0:
                    s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                    u_core = A1_nm * s1 * math.exp(-(s1 ** p1_power))
                else:
                    u_core = 0.0

                ur = u_main + u_core
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


test_candidates = [
    # Reference profiler champion
    {
        "name": "ref_profiler_a195_r39.0_A170_s520_p2.20",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A_nm": 170.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20,
    },
    # Cand 1: Hybrid B with fine Bragg tuning: a=196.0, r0=38.9, A=172.0, s=520, p=2.20
    {
        "name": "hybridB_a196_r38.9_A172_s520_p2.20",
        "a_nm": 196.0, "r0_nm": 38.9, "t_nm": 150.0,
        "A_nm": 172.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20,
    },
    # Cand 2: Hybrid B with a=196.5, r0=38.8, A=174.0, s=525, p=2.22
    {
        "name": "hybridB_a196.5_r38.8_A174_s525_p2.22",
        "a_nm": 196.5, "r0_nm": 38.8, "t_nm": 150.0,
        "A_nm": 174.0, "sigmax_nm": 525.0, "sigmay_nm": 525.0, "p_power": 2.22,
    },
    # Cand 3: Hybrid A-elliptic: gentle elliptic compact envelope sigx=535, sigy=495, A=170, p=2.20, a=195, r0=39.0
    {
        "name": "hybridA_ellip_a195_r39.0_A170_sx535_sy495_p2.20",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A_nm": 170.0, "sigmax_nm": 535.0, "sigmay_nm": 495.0, "p_power": 2.20,
    },
    # Cand 4: Hybrid A-elliptic: sigx=540, sigy=490, A=172, p=2.22, a=196, r0=38.9
    {
        "name": "hybridA_ellip_a196_r38.9_A172_sx540_sy490_p2.22",
        "a_nm": 196.0, "r0_nm": 38.9, "t_nm": 150.0,
        "A_nm": 172.0, "sigmax_nm": 540.0, "sigmay_nm": 490.0, "p_power": 2.22,
    },
    # Cand 5: Gentle dual-scale: A_main=152, A1=18, s1x=380, s1y=300, sig_main=520, p=2.20
    {
        "name": "hybridA_dual_gentle_A152_A1_18_s520_p2.20",
        "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
        "A_nm": 152.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20,
        "A1_nm": 18.0, "sigma1x_nm": 380.0, "sigma1y_nm": 300.0, "p1_power": 2.0,
    },
]

print(f"{'Candidate Name':46s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s}", flush=True)
print("-" * 135, flush=True)

results = []

for cfg in test_candidates:
    t_start = time.time()
    cand = make_candidate_cavity(**cfg)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"{cfg['name']:46s} | GATE FAIL: {msg}", flush=True)
        continue

    surr_score, surr_m = official_eval.evaluate_surrogate(cand, geom)
    ens_score, ens_m = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    t_end = time.time()

    rej_vm = ens_m.get("outliers_rejected", {}).get("Vm", [])
    rej_str = ",".join(s.replace("evaluator_", "") for s in rej_vm) if rej_vm else "none"

    vm = ens_m.get("Vm_lambda_n3", 0.0)
    qid = ens_m.get("Q_ideal", 0.0)
    q01 = ens_m.get("Q0_over_Q1", 0.0)
    gam = ens_m.get("Gamma_GaN", 0.0)
    wmin = geom.get("w_min_nm", 0.0)
    cm_dr = surr_m.get("cm_drift_over_a", 0.0)
    dvm = surr_m.get("dVm_rel_sigma3nm", 0.0)

    print(
        f"{cfg['name']:46s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | "
        f"{gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s} ({t_end-t_start:.1f}s)",
        flush=True
    )
    results.append((ens_score, cfg["name"], ens_m, geom))

print("\n--- Sorted by OFFICIAL SCORE ---", flush=True)
for sc, nm, m, g in sorted(results, key=lambda x: x[0], reverse=True):
    print(f"SCORE: {sc:.6f} | Name: {nm} | Vm: {m['Vm_lambda_n3']:.3f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f}", flush=True)
