#!/usr/bin/env python3
"""Fine-tune outer leak channel width (s_out in [150, 220]) and core amplitude
to compress ensemble Vm < 5.0 and maximize score."""
import math, sys
from pathlib import Path
repo_root = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_root))

from eat.eval import check_fabrication_gates, evaluate_surrogate
from eat.evaluators import ensemble

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_candidate(
    a_nm=195.340, r0_nm=39.00, t_nm=150.0,
    A_core=168.50, sigmax=538.20, sigmay=493.40, p_core=2.20,
    rs_in=725.0, ss_in=130.0, alpha_in=-0.235,
    A_out=-40.0, r_out=1400.0, s_out=180.0, p_out=2.0,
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
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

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

for s_out in [160.0, 180.0, 200.0, 220.0]:
    for A_out in [-35.0, -40.0, -45.0]:
        cand = make_candidate(s_out=s_out, A_out=A_out)
        ok, msg, geom = check_fabrication_gates(cand)
        if not ok:
            continue
        score, metrics = ensemble.evaluate_ensemble(cand, geom, repo=repo_root, official_eval_fn=evaluate_surrogate)
        vm = metrics["Vm_lambda_n3"]
        q0q1 = metrics["Q0_over_Q1"]
        q_ideal = metrics["Q_ideal"]
        w_min = metrics["w_min_nm"]
        off_q0q1 = metrics["raw_predictions"]["eat_eval_official"]["Q0_over_Q1"]
        e3_vm = metrics["raw_predictions"]["evaluator_e3_perturbation"]["Vm"]
        print(f"s_out={s_out:.0f}, A_out={A_out:.0f} | SCORE={score:.6f} | Vm={vm:.3f} (e3={e3_vm:.2f}) | Q0/Q1={q0q1:.3f} (off={off_q0q1:.2f}) | Q_ideal={q_ideal:.1f} | w_min={w_min:.1f}nm", flush=True)
