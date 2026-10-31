#!/usr/bin/env python3
import math
import sys
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_candidate(
    A_core=168.50,
    sigmax=538.20,
    sigmay=493.40,
    p_core=2.20,
    rs_in=725.0,
    ss_in=130.0,
    alpha_in=-0.235,
    A_out=-60.0,
    r_out=1420.0,
    s_out=210.0,
    p_out=2.0,
    a_nm=195.340,
    r0_nm=39.00,
    t_nm=150.0,
    max_radius_nm=2000.0,
    n_rings=12,
):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue

            if r0 > 1e-4:
                # 1. Core anisotropic envelope
                s = math.hypot(x0 / sigmax, y0 / sigmay)
                u_core = A_core * s * math.exp(-(s ** p_core))

                # 2. Intermediate dipole mode sink
                cos2_theta = (x0 * x0) / (r0 * r0)
                w_leak_in = math.exp(-(((r0 - rs_in) / ss_in) ** 2))
                u1 = u_core * (1.0 + alpha_in * cos2_theta * w_leak_in)

                # 3. Decoupled outer directional conduit
                s_o = (r0 - r_out) / s_out
                u_out = A_out * cos2_theta * math.exp(-(s_o ** p_out))

                u_total = u1 + u_out
                x = x0 + u_total * (x0 / r0)
                y = y0 + u_total * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"core_cand_A{A_core:.1f}_sx{sigmax:.1f}_sy{sigmay:.1f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def eval_cand(cand):
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        return 0.0, {"gate_ok": False, "msg": msg}
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    metrics["gate_ok"] = True
    return score, metrics


if __name__ == "__main__":
    print("=== Step 1: Baseline Reference Evaluation ===")
    t0 = time.time()
    base_cand = make_candidate()
    base_score, base_metrics = eval_cand(base_cand)
    print(f"Baseline Score: {base_score:.6f} in {time.time()-t0:.1f}s")
    print(f"  Vm: {base_metrics['Vm_lambda_n3']}, Q_ideal: {base_metrics['Q_ideal']}, Q0/Q1: {base_metrics['Q0_over_Q1']}, w_min: {base_metrics['w_min_nm']:.2f}, drift: {base_metrics['cm_drift_over_a']:.4f}")
    print(f"  Raw Vm: official={base_metrics['raw_predictions']['eat_eval_official']['Vm']}, E3={base_metrics['raw_predictions']['evaluator_e3_perturbation']['Vm']}, E4={base_metrics['raw_predictions']['evaluator_e4_gauss_bragg']['Vm']}, E1={base_metrics['raw_predictions']['evaluator_e1_fdfd']['Vm']}, E2={base_metrics['raw_predictions']['evaluator_e2_coupled_mode']['Vm']}")

    print("\n=== Step 2: Sweep Core Amplitude A_core in [165.0, 175.0] ===")
    a_core_list = [165.0, 168.5, 170.0, 172.0, 174.0, 175.0]
    results_acore = []
    for a_c in a_core_list:
        cand = make_candidate(A_core=a_c)
        sc, m = eval_cand(cand)
        results_acore.append((a_c, sc, m))
        print(f"A_core={a_c:5.1f} -> SCORE: {sc:.6f} | Vm: {m['Vm_lambda_n3']:.4f} | Q_ideal: {m['Q_ideal']:.1f} | Q0/Q1: {m['Q0_over_Q1']:.3f} | w_min: {m['w_min_nm']:.2f} | drift: {m['cm_drift_over_a']:.4f}")

    with open("results_acore.json", "w") as f:
        json.dump([{"A_core": a, "score": sc, "metrics": m} for a, sc, m in results_acore], f, indent=2)
