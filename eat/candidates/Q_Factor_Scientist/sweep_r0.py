#!/usr/bin/env python3
"""Sweep uniform hole radius r0 at baseline a = 195.30 nm across the full ensemble."""
import sys
import math
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm: float, r0_nm: float, A_nm=168.50, sigmax_nm=535.0, sigmay_nm=499.0, p_power=2.20, t_nm=150.0, max_radius_nm=2000.0, n_rings=12):
    holes = []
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
        "name": f"aniso_super_gaussian_a{a_nm:.2f}_r{r0_nm:.2f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

results = []
r0_list = [39.0, 39.5, 40.0, 40.5, 41.0, 41.5]
a_nm = 195.30

print(f"=== Starting r0 sweep for a = {a_nm} nm ===", flush=True)

for r0 in r0_list:
    cand = make_cavity(a_nm, r0)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"r0={r0:.2f} failed gates: {msg}", flush=True)
        continue
    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    dt = time.time() - t0
    q_ideal = metrics["Q_ideal"]
    vm = metrics["Vm_lambda_n3"]
    q0_q1 = metrics["Q0_over_Q1"]
    gamma = metrics["Gamma_GaN"]
    dlam = metrics["delta_lambda_nm"]
    w_min = metrics["w_min_nm"]
    rejs = metrics.get("outliers_rejected", {})
    raw_q = {ev: metrics["raw_predictions"][ev].get("Q_ideal") for ev in metrics["raw_predictions"]}
    
    res_entry = {
        "a_nm": a_nm,
        "r0_nm": r0,
        "score": score,
        "Q_ideal": q_ideal,
        "Vm": vm,
        "Q0_over_Q1": q0_q1,
        "Gamma_GaN": gamma,
        "delta_lambda": dlam,
        "w_min_nm": w_min,
        "dt_s": dt,
        "rejected": rejs,
        "raw_q": raw_q,
    }
    results.append(res_entry)
    print(
        f"[r0={r0:.2f} nm] SCORE={score:.6f} | Q_ideal={q_ideal:.1f} | Vm={vm:.4f} | Q0/Q1={q0_q1:.3f} | Gamma={gamma:.4f} | w_min={w_min:.2f} | rejs={rejs} | ({dt:.1f}s)",
        flush=True
    )
    print(f"   raw Q_ideal: {raw_q}", flush=True)

with open(repo_eat / "candidates" / "Q_Factor_Scientist" / "r0_sweep_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("=== Finished r0 sweep ===", flush=True)
