#!/usr/bin/env python3
"""Investigate envelope exponent p and Fourier apodization tapering
to suppress Fourier light-cone leakage and boost Q_ideal.
"""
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

def make_cavity_tapered(
    a_nm: float,
    r0_nm: float,
    A_nm: float = 168.50,
    sigmax_nm: float = 535.0,
    sigmay_nm: float = 499.0,
    p_power: float = 2.20,
    taper_r1: float = 0.0,
    taper_r2: float = 0.0,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    n_rings: int = 12
):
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
                
                # Optional cosine apodization window for s in [s1, s2]
                if taper_r1 > 0 and taper_r2 > taper_r1:
                    if s <= taper_r1:
                        w_taper = 1.0
                    elif s >= taper_r2:
                        w_taper = 0.0
                    else:
                        theta = math.pi * (s - taper_r1) / (taper_r2 - taper_r1)
                        w_taper = 0.5 * (1.0 + math.cos(theta))
                    u *= w_taper
                
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {
        "name": f"taper_p{p_power:.2f}_t{taper_r1:.1f}_{taper_r2:.1f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

candidates = [
    # Baseline
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.20, "t1": 0.0, "t2": 0.0, "desc": "Baseline p=2.20"},
    # Varying p around 2.20
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.15, "t1": 0.0, "t2": 0.0, "desc": "p=2.15 softer wall"},
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.25, "t1": 0.0, "t2": 0.0, "desc": "p=2.25 slightly steeper"},
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.30, "t1": 0.0, "t2": 0.0, "desc": "p=2.30 E4 optimal"},
    
    # Cosine apodization on outer tail (s in [1.5, 2.5] or [1.8, 2.8])
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.20, "t1": 1.5, "t2": 2.5, "desc": "Cosine apodization s in [1.5, 2.5]"},
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "p": 2.20, "t1": 1.8, "t2": 2.8, "desc": "Cosine apodization s in [1.8, 2.8]"},
    
    # Synergistic: a=195.0, r0=39.5, p=2.25
    {"a": 195.00, "r0": 39.50, "A": 168.50, "sx": 538.0, "sy": 494.0, "p": 2.25, "t1": 0.0, "t2": 0.0, "desc": "a=195.0, r0=39.5, sx=538, sy=494, p=2.25"},
]

print(f"=== Testing Envelope Tapering & Exponents ({len(candidates)} candidates) ===", flush=True)

results = []
for c in candidates:
    cand = make_cavity_tapered(
        c["a"], c["r0"], A_nm=c["A"], sigmax_nm=c["sx"], sigmay_nm=c["sy"],
        p_power=c["p"], taper_r1=c["t1"], taper_r2=c["t2"]
    )
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"FAILED GATES {c['desc']}: {msg}", flush=True)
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
    
    entry = {
        **c,
        "score": score,
        "Q_ideal": q_ideal,
        "Vm": vm,
        "Q0_over_Q1": q0_q1,
        "Gamma_GaN": gamma,
        "delta_lambda_nm": dlam,
        "w_min_nm": w_min,
        "dt_s": dt,
        "rejected": rejs,
    }
    results.append(entry)
    print(
        f"[{c['desc']}] SCORE={score:.6f} | Q_ideal={q_ideal:.1f} | Vm={vm:.4f} | Q0/Q1={q0_q1:.3f} | Gamma={gamma:.4f} | w_min={w_min:.2f} | rejs={rejs} | ({dt:.1f}s)",
        flush=True
    )

with open(repo_eat / "candidates" / "Q_Factor_Scientist" / "taper_results.json", "w") as f:
    json.dump(results, f, indent=2)

print("=== Finished Envelope Tapering Test ===", flush=True)
