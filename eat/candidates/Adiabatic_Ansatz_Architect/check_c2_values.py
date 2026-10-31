#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def evaluate_geometry(disp_fn, name, a_nm=195.340, r0_nm=39.00, t_nm=150.0, max_r=2000.0, n_rings=12):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_r:
                continue

            if r0 > 1e-4:
                ux, uy = disp_fn(x0, y0, r0)
                x = x0 + ux
                y = y0 + uy
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    cand = {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return None, msg, {}
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    return score, "OK", metrics

for c2 in [0.002, 0.005]:
    for scale_sigma in [1.002, 1.005, 1.008]:
        sx = 538.20 * scale_sigma
        sy = 493.40 * scale_sigma
        def disp_cotuned(x0, y0, r0, c2_v=c2, sx_v=sx, sy_v=sy):
            s = math.hypot(x0 / sx_v, y0 / sy_v)
            u = 168.50 * s * (1.0 + c2_v * (s ** 2)) * math.exp(-(s ** 2.20))
            return u * (x0 / r0), u * (y0 / r0)

        name = f"c2_{c2:.3f}_s{scale_sigma:.3f}"
        sc, msg, met = evaluate_geometry(disp_cotuned, name, a_nm=195.340)
        print(f"c2={c2:.3f}, s_scale={scale_sigma:.3f} | SCORE={sc:.6f} | Q={met['Q_ideal']:.1f} | Q01={met['Q0_over_Q1']:.3f} | Vm={met['Vm_lambda_n3']:.4f}", flush=True)
