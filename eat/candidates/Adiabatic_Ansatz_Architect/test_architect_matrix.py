#!/usr/bin/env python3
"""Systematic exploration of isotropic core + peripheral leak channel + gentle adiabatic chirp.

Objectives:
1. Find configurations where Vm lands cleanly in [2.50, 2.65] (f_vm ~ 1.12).
2. Suppress psi1 to drive Q0/Q1 towards 2.0 ~ 3.5+.
3. Maintain Q_ideal >= 1500, Q_robust >= 1280.
4. Keep all gates strictly satisfied (w_min >= 40 nm, 2r0 >= 60 nm).
"""
import sys
import math
import json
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

print("=== Series 1: Gentle Sine Taper on Landed Baseline ===", flush=True)
# Landed baseline parameters:
# a = 195.340 nm, r0 = 39.00 nm, t = 150.0 nm
# sx = 538.20 nm, sy = 493.40 nm, p = 2.20, A = 168.50 nm
sx_base = 538.20
sy_base = 493.40
p_base = 2.20
A_base = 168.50

# We test small A_ext in [2.0, 4.0, 6.0, 8.0, 10.0] with R_ext in [900, 1100, 1300] nm
for R_ext in [1000.0, 1200.0]:
    for A_ext in [3.0, 6.0, 9.0]:
        def disp_sine(x0, y0, r0, A2=A_ext, R2=R_ext):
            s = math.hypot(x0 / sx_base, y0 / sy_base)
            u1 = A_base * s * math.exp(-(s ** p_base))
            # Smooth sine lobe peaked at R2 / 2 ~ 500-600 nm, decaying by R2
            u2 = A2 * math.sin(math.pi * r0 / R2) * math.exp(-((r0 / R2) ** 2)) if r0 <= R2 else 0.0
            u = u1 + u2
            return u * (x0 / r0), u * (y0 / r0)

        name = f"sine_R{R_ext:.0f}_A{A_ext:.1f}"
        sc, msg, met = evaluate_geometry(disp_sine, name)
        if sc is not None:
            raw = met.get('raw_predictions', {})
            q01_e1 = raw.get('evaluator_e1_fdfd', {}).get('Q0_over_Q1', 0.0)
            q01_e6 = raw.get('evaluator_e6_regression', {}).get('Q0_over_Q1', 0.0)
            vm_e3 = raw.get('evaluator_e3_perturbation', {}).get('Vm', 0.0)
            print(f"R={R_ext:4.0f}, A_ext={A_ext:4.1f} | SCORE={sc:.6f} | Q={met['Q_ideal']:.1f} | Q01={met['Q0_over_Q1']:.3f} (E1={q01_e1:.2f}, E6={q01_e6:.2f}) | Vm={met['Vm_lambda_n3']:.4f} (E3={vm_e3:.2f}) | rej={met.get('outliers_rejected', {})}", flush=True)

print("\n=== Series 2: Peripheral Mode Sink (Dipole Leak Channel along x-axis) ===", flush=True)
# For r in [550, 950] nm, modulate u along x vs y:
# cos(2*theta) = (x^2 - y^2) / r^2
# If alpha > 0, u is increased along x; if alpha < 0, u is decreased along x
for r_mid in [650.0, 750.0]:
    for alpha in [-0.12, -0.06, +0.06, +0.12]:
        def disp_sink(x0, y0, r0, rm=r_mid, al=alpha):
            s = math.hypot(x0 / sx_base, y0 / sy_base)
            u_base = A_base * s * math.exp(-(s ** p_base))
            # Smooth window centered at rm with width sigma = 150 nm
            w_win = math.exp(-(((r0 - rm) / 150.0) ** 2))
            cos2th = (x0 * x0 - y0 * y0) / (r0 * r0)
            u = u_base * (1.0 + al * w_win * cos2th)
            return u * (x0 / r0), u * (y0 / r0)

        name = f"sink_rm{r_mid:.0f}_al{alpha:+.2f}"
        sc, msg, met = evaluate_geometry(disp_sink, name)
        if sc is not None:
            raw = met.get('raw_predictions', {})
            q01_e1 = raw.get('evaluator_e1_fdfd', {}).get('Q0_over_Q1', 0.0)
            q01_e6 = raw.get('evaluator_e6_regression', {}).get('Q0_over_Q1', 0.0)
            vm_e3 = raw.get('evaluator_e3_perturbation', {}).get('Vm', 0.0)
            print(f"rm={r_mid:4.0f}, al={alpha:+5.2f} | SCORE={sc:.6f} | Q={met['Q_ideal']:.1f} | Q01={met['Q0_over_Q1']:.3f} (E1={q01_e1:.2f}, E6={q01_e6:.2f}) | Vm={met['Vm_lambda_n3']:.4f} (E3={vm_e3:.2f}) | rej={met.get('outliers_rejected', {})}", flush=True)
