#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_candidate_ansatz(
    name: str,
    a_nm: float = 195.340,
    r0_nm: float = 39.00,
    t_nm: float = 150.0,
    max_radius_nm: float = 2000.0,
    n_rings: int = 12,
    disp_fn = None,
):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4 and disp_fn is not None:
                ux, uy = disp_fn(x0, y0, r0)
                x = x0 + ux
                y = y0 + uy
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

# Baseline landed function:
def baseline_disp(x0, y0, r0):
    A_nm = 168.50
    sigmax_nm = 538.20
    sigmay_nm = 493.40
    p_power = 2.20
    s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
    u = A_nm * s * math.exp(-(s ** p_power))
    return u * (x0 / r0), u * (y0 / r0)

cand_base = build_candidate_ansatz("baseline", disp_fn=baseline_disp)
ok, msg, geom = official_eval.check_fabrication_gates(cand_base)
score, metrics = ensemble_eval.evaluate_ensemble(cand_base, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
print(f"BASELINE: SCORE={score:.6f} | Q={metrics['Q_ideal']:.1f} | Q0/Q1={metrics['Q0_over_Q1']:.3f} | Vm={metrics['Vm_lambda_n3']:.4f} | w_min={metrics['w_min_nm']:.2f}", flush=True)

# Family A: Isotropic core with transition to elliptical peripheral sink (r > 3a)
for r_trans in [450.0, 550.0, 650.0]:
    for delta_sigma in [25.0, 45.0, 65.0]:
        def iso_core_periph_sink_disp(x0, y0, r0, rt=r_trans, ds=delta_sigma):
            A_nm = 168.50
            sigma_core = 516.0
            w_periph = 0.5 * (1.0 + math.tanh((r0 - rt) / 120.0))
            sx = sigma_core + w_periph * (ds / 2.0)
            sy = sigma_core - w_periph * (ds / 2.0)
            s = math.hypot(x0 / sx, y0 / sy)
            p_power = 2.20
            u = A_nm * s * math.exp(-(s ** p_power))
            return u * (x0 / r0), u * (y0 / r0)

        cand = build_candidate_ansatz(f"iso_rt{r_trans}_ds{delta_sigma}", disp_fn=iso_core_periph_sink_disp)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            continue
        sc, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
        print(f"rt={r_trans:5.0f}, ds={delta_sigma:4.1f} | SCORE={sc:.6f} | Q={met['Q_ideal']:.1f} | Q0/Q1={met['Q0_over_Q1']:.3f} | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.2f}", flush=True)
