#!/usr/bin/env python3
"""Fast Bandgap & Fourier Apodization Explorer.

Maps the behavior of Q_ideal across:
  - a in [194.5, 196.5] nm
  - r0 in [39.0, 41.5] nm
  - envelope tapering / apodization parameters
across the active evaluators (Official Surrogate, E3 Perturbation, E4 Gauss-Bragg, E5 Multi-scattering, E6 Regression).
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
        "name": f"fast_a{a_nm:.2f}_r{r0_nm:.2f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

# Load fast evaluators
e3_mod = ensemble_eval.load_python_module("e3", repo_eat / "evaluators" / "evaluator_e3_perturbation.py")
e4_mod = ensemble_eval.load_python_module("e4", repo_eat / "evaluators" / "evaluator_e4_gauss_bragg.py")
e5_mod = ensemble_eval.load_python_module("e5", repo_eat / "evaluators" / "evaluator_e5_multiscattering.py")
e6_mod = ensemble_eval.load_python_module("e6", repo_eat / "evaluators" / "evaluator_e6_regression.py")
weights = ensemble_eval.load_weights(repo_eat.parent)

def evaluate_fast(cand):
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return None, msg
    
    # Run official surrogate (ideal only)
    holes = cand["holes_nm"]
    r0 = cand["hole_radius_nm"]
    t = cand["slab_thickness_nm"]
    a_eff = geom["a_eff_nm"]
    off_phys = official_eval.solve_envelope_and_physics(holes, [r0] * len(holes), t, a_eff)
    q_off = off_phys["q_ideal"]
    
    # E3
    res_e3 = e3_mod.predict(cand, n_mc=1)
    norm_e3 = ensemble_eval.normalize_prediction_dict(res_e3)
    q_e3 = norm_e3.get("Q_ideal", 5000.0)
    
    # E4
    res_e4 = e4_mod.predict(cand)
    norm_e4 = ensemble_eval.normalize_prediction_dict(res_e4)
    q_e4 = norm_e4.get("Q_ideal", 400.0)
    
    # E5
    res_e5 = e5_mod.predict(cand, n_mc_seeds=1)
    norm_e5 = ensemble_eval.normalize_prediction_dict(res_e5)
    q_e5 = norm_e5.get("Q_ideal", 120000.0)
    
    # E6
    res_e6 = e6_mod.predict(cand)
    norm_e6 = ensemble_eval.normalize_prediction_dict(res_e6)
    q_e6 = norm_e6.get("Q_ideal", 100000.0)
    
    preds = {
        "eat_eval_official": q_off,
        "evaluator_e3_perturbation": q_e3,
        "evaluator_e4_gauss_bragg": q_e4,
        "evaluator_e5_multiscattering": q_e5,
        "evaluator_e6_regression": q_e6,
    }
    
    # Ensemble Q_ideal geometric mean
    q_weights = weights["Q_ideal"]
    log_sum = 0.0
    w_sum = 0.0
    for ev, q_val in preds.items():
        w = q_weights.get(ev, 0.0)
        if w > 0:
            log_sum += w * math.log10(max(q_val, 1e-9))
            w_sum += w
    q_ens = 10.0 ** (log_sum / w_sum) if w_sum > 0 else 0.0
    
    return {
        "Q_ens": q_ens,
        "preds": preds,
        "w_min": geom["w_min_nm"],
        "a_eff": a_eff,
        "Vm_off": off_phys["vm_norm"],
        "Vm_e4": norm_e4.get("Vm", 2.9),
        "Gamma_off": off_phys["gamma_gan"],
    }, "OK"

if __name__ == "__main__":
    print("=== Fast 2D Grid: a in [194.5, 196.5], r0 in [39.0, 41.5] ===", flush=True)
    a_grid = [194.5, 195.0, 195.3, 195.5, 196.0, 196.5]
    r0_grid = [39.0, 39.5, 40.0, 40.5, 41.0, 41.5]
    
    for a in a_grid:
        for r0 in r0_grid:
            cand = make_cavity(a, r0)
            res, msg = evaluate_fast(cand)
            if res:
                print(f"a={a:.1f}, r0={r0:.2f} | Q_ens={res['Q_ens']:.1f} | Off={res['preds']['eat_eval_official']:.1f}, E3={res['preds']['evaluator_e3_perturbation']:.1f}, E4={res['preds']['evaluator_e4_gauss_bragg']:.1f}, E5={res['preds']['evaluator_e5_multiscattering']:.1f}, E6={res['preds']['evaluator_e6_regression']:.1f} | Vm_e4={res['Vm_e4']:.2f}, w_min={res['w_min']:.1f}", flush=True)
