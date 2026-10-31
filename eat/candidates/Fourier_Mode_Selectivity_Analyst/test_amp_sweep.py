import sys, math
from pathlib import Path
sys.path.insert(0, str(Path("gemini-workspace").resolve()))

from eat.eval import check_fabrication_gates, evaluate_surrogate
from eat.evaluators import ensemble, evaluator_e1_fdfd, evaluator_e3_perturbation, evaluator_e4_gauss_bragg

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_test_cavity(A_nm=168.5, sigmax_nm=538.2, sigmay_nm=493.4, p_power=2.2,
                      rs_nm=725.0, ss_nm=130.0, alpha=-0.235, a_nm=195.34, r0_nm=39.0):
    t_nm = 150.0
    max_radius_nm = 2000.0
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
                w_leak = math.exp(-(((r0 - rs_nm) / ss_nm) ** 2))
                cos2_theta = (x0 * x0) / (r0 * r0)
                u = u_core * (1.0 + alpha * cos2_theta * w_leak)
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for A in [20.0, 35.0, 48.0, 65.0, 90.0, 120.0, 168.5]:
    design = build_test_cavity(A_nm=A)
    ok, msg, geom = check_fabrication_gates(design)
    if not ok:
        print(f"A={A}: GATE FAIL {msg}")
        continue
    score, metrics = ensemble.evaluate_ensemble(design, geom, repo=Path("gemini-workspace"), official_eval_fn=evaluate_surrogate)
    e3_vm = metrics["raw_predictions"].get("evaluator_e3_perturbation", {}).get("Vm")
    off_vm = metrics["raw_predictions"].get("eat_eval_official", {}).get("Vm")
    e4_vm = metrics["raw_predictions"].get("evaluator_e4_gauss_bragg", {}).get("Vm")
    ens_vm = metrics["Vm_lambda_n3"]
    ens_q0q1 = metrics["Q0_over_Q1"]
    ens_qideal = metrics["Q_ideal"]
    print(f"A={A:5.1f} | SCORE={score:.6f} | Vm_ens={ens_vm:.3f} (off={off_vm}, e3={e3_vm}, e4={e4_vm}) | Q0/Q1={ens_q0q1:.3f} | Q_ideal={ens_qideal:.1f}")
