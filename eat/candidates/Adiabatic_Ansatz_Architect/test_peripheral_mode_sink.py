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

sx_nom = 538.20
sy_nom = 493.40
p_nom = 2.20
A_nom = 168.50

print("=== Testing Peripheral Mode Sink (Dipole Leak Channel along x-axis for r > 3a) ===", flush=True)

# Test 1: Peripheral cos(2*theta) modulation
# For r > r_sink, u is boosted or weakened by alpha * cos(2*theta)
# cos(2*theta) = (x^2 - y^2) / r^2
for r_sink in [550.0, 650.0, 750.0]:
    for alpha in [-0.15, -0.08, -0.04, +0.04, +0.08, +0.15]:
        def disp_sink(x0, y0, r0, rs=r_sink, al=alpha):
            s = math.hypot(x0 / sx_nom, y0 / sy_nom)
            u_base = A_nom * s * math.exp(-(s ** p_nom))
            
            # Smooth turn-on of peripheral modulation for r > rs
            w_sink = 0.5 * (1.0 + math.tanh((r0 - rs) / 100.0))
            cos2th = (x0 * x0 - y0 * y0) / (r0 * r0)
            mod = 1.0 + al * w_sink * cos2th
            
            u = u_base * mod
            return u * (x0 / r0), u * (y0 / r0)

        score, msg, met = evaluate_geometry(disp_sink, f"sink_rs{r_sink}_al{alpha}")
        if score is not None:
            raw = met.get('raw_predictions', {})
            q01_e1 = raw.get('evaluator_e1_fdfd', {}).get('Q0_over_Q1', 0.0)
            q01_e6 = raw.get('evaluator_e6_regression', {}).get('Q0_over_Q1', 0.0)
            print(f"rs={r_sink:5.0f}, al={alpha:+5.2f} | SCORE={score:.6f} | Q={met['Q_ideal']:.1f} | Q0/Q1={met['Q0_over_Q1']:.3f} (E1={q01_e1:.2f}, E6={q01_e6:.2f}) | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.2f} | rej={met.get('outliers_rejected', {})}", flush=True)
