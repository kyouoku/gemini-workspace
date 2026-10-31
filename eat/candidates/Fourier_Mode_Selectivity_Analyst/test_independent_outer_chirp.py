#!/usr/bin/env python3
"""Test independent outer displacement and core amplitude modulation.
Evaluates:
- Official surrogate v2.0 (solve_envelope_and_physics)
- Evaluator E3 perturbation (Vm and Q0/Q1)
- Evaluator E4 Gauss-Bragg
- Evaluator E6 Regression
Runs in ~0.5s per geometry.
"""
import math, sys
from pathlib import Path
repo_root = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_root))

from eat.eval import check_fabrication_gates, solve_envelope_and_physics
from eat.evaluators import evaluator_e3_perturbation, evaluator_e4_gauss_bragg, evaluator_e6_regression

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_independent_outer_cavity(
    a_nm=195.340, r0_nm=39.00, t_nm=150.0,
    # Core
    A_core=168.50, sigmax=538.20, sigmay=493.40, p_core=2.20,
    # Inner dipole leak
    rs_in=725.0, ss_in=130.0, alpha_in=-0.235,
    # Independent Outer dipole leak
    A_out=0.0, r_out=1450.0, s_out=200.0, p_out=2.0,
):
    holes = []
    n_rings = 12
    max_radius_nm = 2000.0
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                # 1. Core displacement
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 2. Independent outer chirp (active at r ~ r_out)
                if abs(A_out) > 1e-4:
                    s_o = (r0 - r_out) / s_out
                    u_out = A_out * cos2_theta * math.exp(-(s_o ** p_out))
                else:
                    u_out = 0.0

                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}

print("=== Testing Independent Outer Chirp Across [r_out, A_out] ===", flush=True)

# Baseline
base = make_independent_outer_cavity()
ok, msg, geom = check_fabrication_gates(base)
holes = [(float(h[0]), float(h[1])) for h in base["holes_nm"]]
radii = [geom["r0_nm"]] * len(holes)
r_base = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
e3_base = evaluator_e3_perturbation.predict(base, n_mc=1)
e4_base = evaluator_e4_gauss_bragg.predict(base, mc_seeds=1)
e6_base = evaluator_e6_regression.predict(base)

print(f"BASELINE: w_min={geom['w_min_nm']:.1f}nm | Off: Q={r_base['q_ideal']:.1f}, Vm={r_base['vm_norm']:.2f}, Q0/Q1={r_base['q0_over_q1']:.3f} | E3: Vm={e3_base.get('Vm_over_lambda_n_cubed'):.2f}, Q0/Q1={e3_base.get('Q0_over_Q1'):.2f} | E4: Q0/Q1={e4_base.get('Q0_over_Q1'):.2f} | E6: Q0/Q1={e6_base.get('Q0_over_Q1'):.2f}\n", flush=True)

for r_out in [1200.0, 1400.0, 1600.0]:
    for s_out in [150.0, 250.0]:
        for A_out in [-40.0, -20.0, +20.0, +40.0]:
            cand = make_independent_outer_cavity(A_out=A_out, r_out=r_out, s_out=s_out)
            ok, msg, geom = check_fabrication_gates(cand)
            if not ok:
                continue
            holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
            res = solve_envelope_and_physics(holes, radii, geom["t_nm"], geom["a_eff_nm"])
            e4 = evaluator_e4_gauss_bragg.predict(cand, mc_seeds=1)
            e6 = evaluator_e6_regression.predict(cand)
            e3 = evaluator_e3_perturbation.predict(cand, n_mc=1)
            
            diff_q0q1 = res['q0_over_q1'] - r_base['q0_over_q1']
            if abs(diff_q0q1) > 0.05 or res['q0_over_q1'] > 1.70:
                print(f"r_out={r_out:.0f}, s_out={s_out:.0f}, A_out={A_out:+5.1f} | w_min={geom['w_min_nm']:.1f} | Off: Q={res['q_ideal']:.1f}, Q0/Q1={res['q0_over_q1']:.3f} ({diff_q0q1:+.3f}) | E3: Vm={e3.get('Vm_over_lambda_n_cubed'):.2f} | E4: {e4.get('Q0_over_Q1'):.2f} | E6: {e6.get('Q0_over_Q1'):.2f}", flush=True)
