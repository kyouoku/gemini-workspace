import math
import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
import evaluator_e1_fdfd as e1
import evaluator_e2_coupled_mode as e2
import evaluator_e4_gauss_bragg as e4
import evaluator_e6_regression as e6

def make_test_cavity(A1=48.0, sigma1x=350.0, sigma1y=240.0, p1=2.0,
                     A2=140.0, sigma2=650.0, p2=3.60,
                     a_nm=197.0, r0_nm=38.70, t_nm=150.0, max_radius_nm=2000.0,
                     aniso_barrier=False, barrier_ratio=1.0):
    SQRT3_2 = math.sqrt(3.0) / 2.0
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
                s1 = math.hypot(x0 / sigma1x, y0 / sigma1y)
                u1 = A1 * s1 * math.exp(-(s1 ** p1))

                if aniso_barrier:
                    s2 = math.hypot(x0 / (sigma2 * barrier_ratio), y0 / sigma2)
                else:
                    s2 = r0 / sigma2
                u2 = A2 * s2 * math.exp(-(s2 ** p2))

                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "test_cavity",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

for test_A1 in [45.0, 48.0, 50.0, 52.0]:
    cand = make_test_cavity(A1=test_A1)
    gate_ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not gate_ok:
        print(f"A1={test_A1}: GATE FAIL {msg}")
        continue
    sc, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_dir)
    print(f"A1={test_A1:.1f}: Score={sc:.6f}, Q0/Q1={met['Q0_over_Q1']:.3f}, Vm={met['Vm_lambda_n3']:.3f}, w_min={geom['w_min_nm']:.2f}")
    print(f"   raw Q0/Q1: off={met['raw_predictions']['eat_eval_official']['Q0_over_Q1']:.3f}, E1={met['raw_predictions']['evaluator_e1_fdfd']['Q0_over_Q1']:.3f}, E2={met['raw_predictions']['evaluator_e2_coupled_mode']['Q0_over_Q1']:.3f}, E4={met['raw_predictions']['evaluator_e4_gauss_bragg']['Q0_over_Q1']:.3f}, E6={met['raw_predictions']['evaluator_e6_regression']['Q0_over_Q1']:.3f}")
    if met.get("outliers_rejected"):
        print(f"   outliers: {met['outliers_rejected']}")
