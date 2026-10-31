#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval
import candidate.cavity_design as current_best

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity_with_rings(max_r=2450.0, n_rings=15):
    a_nm = 195.340
    r0_nm = 39.00
    t_nm = 150.0

    A_nm = 168.50
    sigmax_nm = 538.20
    sigmay_nm = 493.40
    p_power = 2.20

    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r:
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
        "name": f"test_r{max_r}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for max_r in [2000.0, 2200.0, 2350.0, 2450.0]:
    cand = build_cavity_with_rings(max_r=max_r, n_rings=16)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"max_r={max_r} failed fab gates: {msg}")
        continue
    score, metrics = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
    print(f"max_r={max_r:6.1f} | N={len(cand['holes_nm']):3d} | SCORE={score:.6f} | Q={metrics['Q_ideal']:.1f} | Q0/Q1={metrics['Q0_over_Q1']:.3f} | Vm={metrics['Vm_lambda_n3']:.4f} | w_min={metrics['w_min_nm']:.2f}")
