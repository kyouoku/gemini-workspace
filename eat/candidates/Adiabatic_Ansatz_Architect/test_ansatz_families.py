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

# Test Family 1: Sine-envelope u(s) = A * sin(pi*s/2) * exp(-s^p)
print("=== Family 1: Sine-envelope ===", flush=True)
for A in [110.0, 120.0, 130.0, 140.0]:
    def disp_sine(x0, y0, r0, A_val=A):
        s = math.hypot(x0 / sx_nom, y0 / sy_nom)
        u = A_val * math.sin(0.5 * math.pi * min(2.0, s)) * math.exp(-(s ** p_nom))
        return u * (x0 / r0), u * (y0 / r0)

    score, msg, met = evaluate_geometry(disp_sine, f"sine_A{A}")
    if score is not None:
        print(f"sine A={A:5.1f} | SCORE={score:.6f} | Q={met['Q_ideal']:.1f} | Q0/Q1={met['Q0_over_Q1']:.3f} | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.2f} | rej={met.get('outliers_rejected', {})}", flush=True)

# Test Family 2: Rational Algebraic Spline u(s) = A * s / (1 + (s/s0)^2)^p
print("=== Family 2: Rational Algebraic Spline ===", flush=True)
for p_alg in [1.5, 2.0, 2.5]:
    for A_alg in [140.0, 160.0, 180.0]:
        def disp_alg(x0, y0, r0, A_val=A_alg, p_val=p_alg):
            s = math.hypot(x0 / sx_nom, y0 / sy_nom)
            u = A_val * s / ((1.0 + (s ** 2)) ** p_val)
            return u * (x0 / r0), u * (y0 / r0)

        score, msg, met = evaluate_geometry(disp_alg, f"alg_A{A_alg}_p{p_alg}")
        if score is not None:
            print(f"alg A={A_alg:5.1f}, p={p_alg:.1f} | SCORE={score:.6f} | Q={met['Q_ideal']:.1f} | Q0/Q1={met['Q0_over_Q1']:.3f} | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.2f} | rej={met.get('outliers_rejected', {})}", flush=True)
