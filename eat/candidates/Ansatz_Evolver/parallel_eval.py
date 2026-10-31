#!/usr/bin/env python3
"""Parallel Evaluation Harness for Ansatz Evolver (Iteration 5)."""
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


def build_evolved_cavity(
    a_nm: float = 195.30,
    r0_nm: float = 39.00,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    A_nm: float = 168.50,
    sigmax_nm: float = 535.0,
    sigmay_nm: float = 499.0,
    p_power: float = 2.20,
    # Higher order formulation options
    q_ellipse: float = 2.0,       # Super-ellipse exponent for coordinate s: (|x/sx|^q + |y/sy|^q)^(1/q)
    c4_power: float = 0.0,        # Quartic barrier term: exp(-(s^p + c4*s^4))
    beta_poly: float = 0.0,       # Polynomial modulation: s * (1 + beta*s^2)
    disp_mode: str = "radial",    # "radial" (along r_hat) or "elliptic" (along gradient of s)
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
                # Coordinate s
                if abs(q_ellipse - 2.0) < 1e-6:
                    s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                    ds_dx = (x0 / (sigmax_nm ** 2)) / max(s, 1e-9)
                    ds_dy = (y0 / (sigmay_nm ** 2)) / max(s, 1e-9)
                else:
                    qx = (abs(x0) / sigmax_nm) ** q_ellipse
                    qy = (abs(y0) / sigmay_nm) ** q_ellipse
                    s = (qx + qy) ** (1.0 / q_ellipse)
                    s_pow = max(s, 1e-9) ** (1.0 - q_ellipse)
                    ds_dx = math.copysign(1.0, x0) * ((abs(x0) / sigmax_nm) ** (q_ellipse - 1.0)) * (s_pow / sigmax_nm)
                    ds_dy = math.copysign(1.0, y0) * ((abs(y0) / sigmay_nm) ** (q_ellipse - 1.0)) * (s_pow / sigmay_nm)

                # Amplitude modulation
                poly_factor = 1.0 + beta_poly * (s ** 2)
                exp_barrier = math.exp(-(s ** p_power + c4_power * (s ** 4)))
                u = A_nm * s * poly_factor * exp_barrier

                if disp_mode == "radial":
                    x = x0 + u * (x0 / r0)
                    y = y0 + u * (y0 / r0)
                elif disp_mode == "elliptic":
                    grad_norm = math.hypot(ds_dx, ds_dy) or 1.0
                    x = x0 + u * (ds_dx / grad_norm)
                    y = y0 + u * (ds_dy / grad_norm)
                else:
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
    cand = build_evolved_cavity(**cfg)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return {"name": cfg.get("name", "cand"), "ok": False, "msg": msg, "cfg": cfg}

    surr_sc, surr_m = official_eval.evaluate_surrogate(cand, geom)
    ens_sc, ens_m = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    t1 = time.time()

    return {
        "name": cfg.get("name", "cand"),
        "ok": True,
        "score": ens_sc,
        "surr_score": surr_sc,
        "metrics": ens_m,
        "surr_metrics": surr_m,
        "geom": geom,
        "time": t1 - t0,
        "cfg": cfg,
    }


def run_parallel_sweep(configs: list[dict[str, Any]], max_workers: int = 6) -> list[dict[str, Any]]:
    print(f"--- Launching Parallel Sweep of {len(configs)} Candidates across {max_workers} Workers ---", flush=True)
    t_start = time.time()
    results: list[dict[str, Any]] = []

    print(f"{'Candidate Name':45s} | {'SCORE':8s} | {'Vm':6s} | {'Q_id':7s} | {'Q0/Q1':5s} | {'Gamma':5s} | {'w_min':5s} | {'cm_dr':5s} | {'dVm':5s} | {'Rej Vm':12s} | {'Time':5s}", flush=True)
    print("-" * 140, flush=True)

    with concurrent.futures.ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            try:
                res = fut.result()
            except Exception as exc:
                print(f"[ERROR] Worker failed: {exc}", flush=True)
                continue

            if not res["ok"]:
                print(f"{res['name']:45s} | GATE FAIL: {res['msg']}", flush=True)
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
                f"{res['name']:45s} | {ens_score:8.6f} | {vm:6.3f} | {qid:7.1f} | {q01:5.3f} | "
                f"{gam:5.3f} | {wmin:5.1f} | {cm_dr:5.3f} | {dvm:5.3f} | {rej_str:12s} | {res['time']:4.1f}s",
                flush=True
            )
            results.append(res)

    t_end = time.time()
    print(f"\nSweep completed in {t_end - t_start:.1f}s ({len(results)}/{len(configs)} successful)", flush=True)
    print("\n=== TOP RESULTS SORTED BY SCORE ===", flush=True)
    results.sort(key=lambda x: x["score"], reverse=True)
    for r in results[:10]:
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']:45s} | Vm: {m['Vm_lambda_n3']:.4f} | "
            f"Q_id: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm",
            flush=True
        )

    return results


if __name__ == "__main__":
    baseline_cfg = {
        "name": "baseline_v2_landed",
        "a_nm": 195.30,
        "r0_nm": 39.00,
        "A_nm": 168.50,
        "sigmax_nm": 535.0,
        "sigmay_nm": 499.0,
        "p_power": 2.20,
    }
    res = eval_worker(baseline_cfg)
    print("Baseline test:", res["score"], res["metrics"]["Vm_lambda_n3"], res["metrics"]["Q0_over_Q1"])
