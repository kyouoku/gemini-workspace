#!/usr/bin/env python3
"""Fine-tuning sweep for Geometry Lander Iteration 4."""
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
    a_nm: float = 195.20,
    r0_nm: float = 39.00,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    A_nm: float = 168.50,
    sigmax_nm: float = 532.0,
    sigmay_nm: float = 502.0,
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
    base = {
        "a_nm": 195.20,
        "r0_nm": 39.00,
        "t_nm": 150.0,
        "A_nm": 168.50,
        "sigmax_nm": 532.0,
        "sigmay_nm": 502.0,
        "p_power": 2.20,
    }

    configs: list[dict[str, Any]] = [
        # Baseline champion
        {**base, "name": "base_a195.20_A168.50_r39.00_sx532_sy502_p2.20"},
        # Lattice pitch a variations
        {**base, "name": "a195.10", "a_nm": 195.10},
        {**base, "name": "a195.15", "a_nm": 195.15},
        {**base, "name": "a195.25", "a_nm": 195.25},
        {**base, "name": "a195.30", "a_nm": 195.30},
        {**base, "name": "a195.40", "a_nm": 195.40},
        # Amplitude A variations
        {**base, "name": "A168.00", "A_nm": 168.00},
        {**base, "name": "A168.25", "A_nm": 168.25},
        {**base, "name": "A168.75", "A_nm": 168.75},
        {**base, "name": "A169.00", "A_nm": 169.00},
        {**base, "name": "A169.50", "A_nm": 169.50},
        # Hole radius r0 variations
        {**base, "name": "r38.90", "r0_nm": 38.90},
        {**base, "name": "r38.95", "r0_nm": 38.95},
        {**base, "name": "r39.05", "r0_nm": 39.05},
        {**base, "name": "r39.10", "r0_nm": 39.10},
        # Ellipticity variations
        {**base, "name": "sx530_sy504", "sigmax_nm": 530.0, "sigmay_nm": 504.0},
        {**base, "name": "sx531_sy503", "sigmax_nm": 531.0, "sigmay_nm": 503.0},
        {**base, "name": "sx533_sy501", "sigmax_nm": 533.0, "sigmay_nm": 501.0},
        {**base, "name": "sx534_sy500", "sigmax_nm": 534.0, "sigmay_nm": 500.0},
        {**base, "name": "sx534_sy502", "sigmax_nm": 534.0, "sigmay_nm": 502.0},
        # Super-Gaussian power p variations
        {**base, "name": "p2.19", "p_power": 2.19},
        {**base, "name": "p2.21", "p_power": 2.21},
    ]

    print(f"Starting parallel evaluation of {len(configs)} configurations with 6 workers...", flush=True)
    t_start = time.time()
    results = []

    with concurrent.futures.ProcessPoolExecutor(max_workers=6) as executor:
        futures = {executor.submit(eval_worker, cfg): cfg for cfg in configs}
        for fut in concurrent.futures.as_completed(futures):
            res = fut.result()
            if not res["ok"]:
                print(f"FAILED: {res['name']} - {res['msg']}", flush=True)
                continue
            m = res["metrics"]
            g = res["geom"]
            rej = m.get("outliers_rejected", {}).get("Vm", [])
            rej_str = ",".join(s.replace("evaluator_", "") for s in rej) if rej else "none"
            print(
                f"{res['name']:38s} | SCORE: {res['score']:.6f} | Vm: {m['Vm_lambda_n3']:.3f} | "
                f"Q_id: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm | "
                f"rej: {rej_str:10s} ({res['time']:.1f}s)",
                flush=True
            )
            results.append(res)

    t_end = time.time()
    print(f"\nAll evaluations complete in {t_end - t_start:.1f}s.\n", flush=True)
    print("=== TOP RESULTS SORTED BY SCORE ===")
    results.sort(key=lambda x: x["score"], reverse=True)
    for r in results:
        m = r["metrics"]
        g = r["geom"]
        print(
            f"SCORE: {r['score']:.6f} | Name: {r['name']:38s} | Vm: {m['Vm_lambda_n3']:.4f} | "
            f"Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {g['w_min_nm']:.2f} nm"
        )
