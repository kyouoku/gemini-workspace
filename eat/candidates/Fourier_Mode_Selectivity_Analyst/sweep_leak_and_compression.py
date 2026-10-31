#!/usr/bin/env python3
"""Targeted sweep testing:
1. Outer peripheral dipole leak channel to elevate official q0/q1 and E1 q0/q1
2. Core amplitude / decay length to compress E3 Vm into [1.5, 5.0]
"""
import math, sys, time
from pathlib import Path
repo_root = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_root))

from eat.eval import check_fabrication_gates, solve_envelope_and_physics
from eat.evaluators import (
    evaluator_e1_fdfd, evaluator_e3_perturbation, evaluator_e4_gauss_bragg,
    evaluator_e6_regression, evaluator_e2_coupled_mode, ensemble
)

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(
    a_nm=195.340, r0_nm=39.00, t_nm=150.0,
    A_nm=168.50, sigmax_nm=538.20, sigmay_nm=493.40, p_power=2.20,
    rs_nm=725.0, ss_nm=130.0, alpha=-0.235,
    r_outer_leak_nm=0.0, s_outer_leak_nm=150.0, alpha_outer=0.0,
    max_radius_nm=2000.0,
):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u_core = A_nm * s * math.exp(-(s ** p_power))
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak = math.exp(-(((r0 - rs_nm) / ss_nm) ** 2))
                mod = 1.0 + alpha * cos2_theta * w_leak
                if r_outer_leak_nm > 0 and abs(alpha_outer) > 1e-5:
                    w_leak2 = math.exp(-(((r0 - r_outer_leak_nm) / s_outer_leak_nm) ** 2))
                    mod += alpha_outer * cos2_theta * w_leak2
                u = u_core * mod
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

def eval_fast(design, label=""):
    ok, msg, geom = check_fabrication_gates(design)
    if not ok:
        print(f"[{label}] GATE FAIL: {msg}", flush=True)
        return None
    holes = [(float(h[0]), float(h[1])) for h in design["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    
    # Official surrogate
    res_off = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
    # E4
    res_e4 = evaluator_e4_gauss_bragg.predict(design, mc_seeds=1)
    # E6
    res_e6 = evaluator_e6_regression.predict(design)
    # E3
    res_e3 = evaluator_e3_perturbation.predict(design, n_mc=1)
    # E1
    res_e1 = evaluator_e1_fdfd.predict(design, num_mc_seeds=1)
    # E2
    res_e2 = evaluator_e2_coupled_mode.predict(design, n_mc_seeds=1)

    preds = {
        "eat_eval_official": {
            "Q_ideal": res_off["q_ideal"], "Vm": res_off["vm_norm"],
            "Q0_over_Q1": res_off["q0_over_q1"], "Gamma": res_off["gamma_gan"],
            "delta_lambda": res_off["delta_lambda_nm"],
        },
        "evaluator_e1_fdfd": {
            "Q_ideal": res_e1.get("Q_ideal"), "Vm": res_e1.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e1.get("Q0_over_Q1"), "Gamma": res_e1.get("Gamma_GaN"),
            "delta_lambda": res_e1.get("delta_lambda_nm"),
        },
        "evaluator_e2_coupled_mode": {
            "Q_ideal": res_e2.get("Q_ideal"), "Vm": res_e2.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e2.get("Q0_over_Q1"), "Gamma": res_e2.get("Gamma_GaN"),
            "delta_lambda": res_e2.get("delta_lambda_nm"),
        },
        "evaluator_e3_perturbation": {
            "Q_ideal": res_e3.get("Q_ideal"), "Vm": res_e3.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e3.get("Q0_over_Q1"), "Gamma": res_e3.get("Gamma_GaN"),
            "delta_lambda": res_e3.get("delta_lambda_nm"),
        },
        "evaluator_e4_gauss_bragg": {
            "Q_ideal": res_e4.get("Q_ideal"), "Vm": res_e4.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e4.get("Q0_over_Q1"), "Gamma": res_e4.get("Gamma_GaN"),
            "delta_lambda": res_e4.get("delta_lambda_nm"),
        },
        "evaluator_e6_regression": {
            "Q_ideal": res_e6.get("Q_ideal"), "Vm": res_e6.get("Vm_over_lambda_n_cubed"),
            "Q0_over_Q1": res_e6.get("Q0_over_Q1"), "Gamma": res_e6.get("Gamma_GaN"),
            "delta_lambda": res_e6.get("delta_lambda_nm"),
        },
    }
    weights_map = ensemble.load_weights(repo_root)
    ens_vals = {}
    for m in ("Q_ideal", "Vm", "Q0_over_Q1", "Gamma", "delta_lambda"):
        w_map = weights_map.get(m, {})
        val, _ = ensemble.compute_ensemble_prediction(m, w_map, preds)
        ens_vals[m] = val

    q_ideal = ens_vals["Q_ideal"]
    vm = ens_vals["Vm"]
    q_ratio = ens_vals["Q0_over_Q1"]
    gamma = ens_vals["Gamma"]
    dlam = ens_vals["delta_lambda"]
    q_retention = 0.85
    q_robust = q_ideal * q_retention

    f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_ideal) / 100.0)))
    f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_robust) / 100.0))) * min(1.15, q_retention / 0.30)
    if 1.5 <= vm <= 5.0:
        f_vm = 1.0 + 0.12 * math.exp(-((vm - 2.6) / 1.1) ** 2)
    elif vm < 1.5:
        f_vm = max(0.25, vm / 1.5)
    else:
        f_vm = max(0.20, 5.0 / vm)
    f_stability = 1.0
    f_single_mode = min(1.20, q_ratio / 5.0) * min(1.10, dlam / 3.0)
    f_gamma = min(1.10, gamma / 0.80) if gamma >= 0.80 else max(0.25, (gamma / 0.80) ** 2)
    score = 0.55 * (0.45 * f_q_ideal + 0.55 * f_q_robust) * f_vm * f_stability * f_single_mode * f_gamma

    print(f"[{label:30s}] SCORE={score:.6f} | Vm={vm:.3f} (off={res_off['vm_norm']:.2f}, e3={res_e3.get('Vm_over_lambda_n_cubed'):.2f}, e4={res_e4.get('Vm_over_lambda_n_cubed'):.2f}) | Q0/Q1={q_ratio:.3f} (off={res_off['q0_over_q1']:.2f}, e1={res_e1.get('Q0_over_Q1'):.2f}, e4={res_e4.get('Q0_over_Q1'):.2f}, e6={res_e6.get('Q0_over_Q1'):.2f}) | w_min={geom['w_min_nm']:.2f}", flush=True)
    return score

if __name__ == "__main__":
    print("=== Test Set 1: Core Amplitude Sweep (A_nm) ===", flush=True)
    for A in [45.0, 70.0, 95.0, 120.0, 145.0]:
        c = make_cavity(A_nm=A)
        eval_fast(c, f"A={A:.1f}")

    print("\n=== Test Set 2: Outer Dipole Leak Channel (r_outer_leak) ===", flush=True)
    for r_out in [1100.0, 1300.0, 1500.0]:
        for a_out in [-0.20, -0.35]:
            c = make_cavity(r_outer_leak_nm=r_out, s_outer_leak_nm=180.0, alpha_outer=a_out)
            eval_fast(c, f"r_out={r_out:.0f}, a_out={a_out:.2f}")

    print("\n=== Test Set 3: Anisotropic Aspect Ratio (sigmax / sigmay) ===", flush=True)
    for sx in [510.0, 540.0, 570.0]:
        for sy in [460.0, 480.0, 500.0]:
            c = make_cavity(sigmax_nm=sx, sigmay_nm=sy)
            eval_fast(c, f"sx={sx:.0f}, sy={sy:.0f} (ratio={sx/sy:.3f})")
