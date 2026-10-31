#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import evaluators.evaluator_e3_perturbation as e3
import evaluators.evaluator_e1_fdfd as e1
import evaluators.evaluator_e6_regression as e6
import evaluators.ensemble as ensemble_eval
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_alg_cavity(A=180.0, p=1.5, sx=538.20, sy=493.40, a_nm=195.340):
    r0_nm = 39.00
    t_nm = 150.0
    max_r = 2000.0
    n_rings = 12

    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r:
                continue

            if r0 > 1e-4:
                s = math.hypot(x0 / sx, y0 / sy)
                u = A * s / ((1.0 + (s ** 2)) ** p)
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"alg_A{A}_p{p}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for A in [60.0, 80.0, 100.0, 120.0, 140.0, 160.0]:
    cand = build_alg_cavity(A=A, p=1.5)
    r3 = e3.predict(cand)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    score, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
    print(f"A={A:5.1f} | E3_Vm={r3['Vm_over_lambda_n_cubed']:.4f} | Ens_Vm={met['Vm_lambda_n3']:.4f} | Ens_Q01={met['Q0_over_Q1']:.3f} | Ens_SCORE={score:.6f} | rej={met.get('outliers_rejected', {})}", flush=True)
