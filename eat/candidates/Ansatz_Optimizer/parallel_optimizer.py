#!/usr/bin/env python3
"""Parallel optimization sweep for EAT Iteration 4 Ansatz Optimizer."""
from __future__ import annotations

import concurrent.futures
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


def build_candidate(
    a_nm: float = 195.0,
    r0_nm: float = 39.0,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    A_nm: float = 170.0,
    sigmax_nm: float = 520.0,
    sigmay_nm: float = 520.0,
    p_power: float = 2.20,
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
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u = A_nm * s * math.exp(-(s ** p_power))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def eval_worker(cfg: dict[str, Any]) -> dict[str, Any]:
    t0 = time.time()
    cand = build_candidate(**cfg)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return {"name": cfg["name"], "ok": False, "msg": msg, "cfg": cfg}

    surr_sc, surr_m = official_eval.evaluate_surrogate(cand, geom)
    ens_sc, ens_m = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    t1 = time.time()

    return {
        "name": cfg["name"],
        "ok": True,
        "score": ens_sc,
        "surr_score": surr_sc,
        "metrics": ens_m,
        "surr_metrics": surr_m,
        "geom": geom,
        "time": t1 - t0,
        "cfg": cfg,
    }


if __name__ == "__main__":
    # Define a focused set of high-potential configurations:
    configs = [
        # Baseline reference
        {"name": "profiler_ref_a195_r39_A170_s520_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20},
        # Group 1: Amplitude tuning around A=170 at a=195, r0=39, s=520, p=2.20
        {"name": "a195_r39_A165_s520_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 165.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20},
        {"name": "a195_r39_A175_s520_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 175.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20},
        # Group 2: Envelope width tuning around s=520
        {"name": "a195_r39_A170_s515_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 515.0, "sigmay_nm": 515.0, "p_power": 2.20},
        {"name": "a195_r39_A170_s525_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 525.0, "sigmay_nm": 525.0, "p_power": 2.20},
        {"name": "a195_r39_A175_s525_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 175.0, "sigmax_nm": 525.0, "sigmay_nm": 525.0, "p_power": 2.20},
        # Group 3: Subtle elliptic tuning (sx slightly > sy) to lift Q0/Q1 while expanding Vm to 2.4-2.6
        {"name": "ellip_a195_r39_A170_sx525_sy510_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 525.0, "sigmay_nm": 510.0, "p_power": 2.20},
        {"name": "ellip_a195_r39_A170_sx530_sy505_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 530.0, "sigmay_nm": 505.0, "p_power": 2.20},
        {"name": "ellip_a195_r39_A172_sx528_sy508_p2.20", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 172.0, "sigmax_nm": 528.0, "sigmay_nm": 508.0, "p_power": 2.20},
        # Group 4: Super-Gaussian exponent tuning around p=2.20
        {"name": "a195_r39_A170_s520_p2.18", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.18},
        {"name": "a195_r39_A170_s520_p2.22", "a_nm": 195.0, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.22},
        # Group 5: Fine Bragg matching at a=195.5 and a=195.0 with r0=39.2
        {"name": "a195.5_r39.0_A170_s520_p2.20", "a_nm": 195.5, "r0_nm": 39.0, "A_nm": 170.0, "sigmax_nm": 520.0, "sigmay_nm": 520.0, "p_power": 2.20},
    ]

    print(f"Launching parallel evaluation of {len(configs)} candidates across 6 workers...", flush=True)
    print(f"{'Candidate Name':42s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s}", flush=True)
    print("-" * 135, flush=True)

    results = []
    t_all_start = time.time()

    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            res = fut.result()
            if not res["ok"]:
                print(f"{res['name']:42s} | GATE FAIL: {res['msg']}", flush=True)
                continue

            ens_score = res["score"]
            ens_m = res["metrics"]
            surr_m = res["surr_metrics"]
            geom = res["geom"]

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
                f"{res['name']:42s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | "
                f"{gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_all_end = time.time()
    print(f"\nCompleted in {t_all_end - t_all_start:.1f}s. Total candidates evaluated: {len(results)}", flush=True)
    print("\n--- Top Candidates Sorted by OFFICIAL SCORE ---", flush=True)
    for r in sorted(results, key=lambda x: x["score"], reverse=True):
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']} | Vm: {m['Vm_lambda_n3']:.3f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm",
            flush=True
        )
