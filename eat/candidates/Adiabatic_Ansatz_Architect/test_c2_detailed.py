#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_c2_cavity(c2=0.03, A_nm=168.50, sx=538.20, sy=493.40, a_nm=195.340):
    r0_nm = 39.00
    t_nm = 150.0
    p_power = 2.20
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
                u = A_nm * s * (1.0 + c2 * (s ** 2)) * math.exp(-(s ** p_power))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"c2_{c2}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for c2 in [0.01, 0.02, 0.03, 0.04]:
    cand = build_c2_cavity(c2=c2)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    score, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
    print(f"c2={c2:.2f} | SCORE={score:.6f} | Q={met['Q_ideal']:.1f} | Q0/Q1={met['Q0_over_Q1']:.3f} | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.2f}", flush=True)
    raw = met['raw_predictions']
    print(f"   Q01: off={raw['eat_eval_official']['Q0_over_Q1']:.3f}, E1={raw['evaluator_e1_fdfd']['Q0_over_Q1']:.3f}, E2={raw['evaluator_e2_coupled_mode']['Q0_over_Q1']:.3f}, E4={raw['evaluator_e4_gauss_bragg']['Q0_over_Q1']:.3f}, E6={raw['evaluator_e6_regression']['Q0_over_Q1']:.3f}", flush=True)
    print(f"   Vm:  off={raw['eat_eval_official']['Vm']:.3f}, E3={raw['evaluator_e3_perturbation']['Vm']:.3f}, E4={raw['evaluator_e4_gauss_bragg']['Vm']:.3f}", flush=True)
