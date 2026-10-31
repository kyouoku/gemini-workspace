import math
import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

def make_aniso_cavity(
    A1=48.0, sigma1x=350.0, sigma1y=240.0, p1=2.0,
    A2=140.0, sigma2x=650.0, sigma2y=650.0, p2=3.60,
    a_nm=197.0, r0_nm=38.70, t_nm=150.0, max_radius_nm=2000.0,
    # Differential barrier leak: modulation of outer barrier
    leak_quad_amp=0.0,  # cos(2*theta) modulation on barrier
    leak_hex_amp=0.0,   # cos(6*theta) modulation
):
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
                theta = math.atan2(y0, x0)
                s1 = math.hypot(x0 / sigma1x, y0 / sigma1y)
                u1 = A1 * s1 * math.exp(-(s1 ** p1))

                # Anisotropic outer barrier
                s2 = math.hypot(x0 / sigma2x, y0 / sigma2y)
                
                # Optional angular leak modulation
                mod = 1.0 + leak_quad_amp * math.cos(2.0 * theta) + leak_hex_amp * math.cos(6.0 * theta)
                u2 = (A2 * mod) * s2 * math.exp(-(s2 ** p2))

                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "test_aniso_barrier",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("Running anisotropic barrier and differential transparency tests...")

test_cases = [
    # Baseline
    ("Baseline (s1x=350, s1y=240, s2=650)", dict(A1=48, sigma1x=350, sigma1y=240, A2=140, sigma2x=650, sigma2y=650)),
    # Higher aspect ratio core with baseline barrier
    ("Aspect 1.8 (s1x=450, s1y=250)", dict(A1=48, sigma1x=450, sigma1y=250, A2=140, sigma2x=650, sigma2y=650)),
    ("Aspect 2.0 (s1x=500, s1y=250)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=650, sigma2y=650)),
    ("Aspect 2.1 (s1x=520, s1y=250)", dict(A1=48, sigma1x=520, sigma1y=250, A2=140, sigma2x=650, sigma2y=650)),
    # Elliptical outer barrier (differential barrier transparency along dipole axis x)
    ("Barrier s2x=580, s2y=650 (thinner x barrier)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=580, sigma2y=650)),
    ("Barrier s2x=520, s2y=650 (thinner x barrier)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=520, sigma2y=650)),
    ("Barrier s2x=650, s2y=580 (thinner y barrier)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=650, sigma2y=580)),
    # Quadrupolar barrier modulation (lowers barrier along x-axis where dipole mode leaks)
    ("Quad mod -0.10 cos(2th)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=650, sigma2y=650, leak_quad_amp=-0.10)),
    ("Quad mod +0.10 cos(2th)", dict(A1=48, sigma1x=500, sigma1y=250, A2=140, sigma2x=650, sigma2y=650, leak_quad_amp=0.10)),
]

for label, kwargs in test_cases:
    cand = make_aniso_cavity(**kwargs)
    gate_ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not gate_ok:
        print(f"{label}: GATE FAIL {msg}")
        continue
    sc, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_dir)
    q0_q1 = met['Q0_over_Q1']
    vm = met['Vm_lambda_n3']
    w_min = geom['w_min_nm']
    raw = met['raw_predictions']
    print(f"{label}: SCORE={sc:.6f}, Q0/Q1={q0_q1:.3f}, Vm={vm:.3f}, w_min={w_min:.1f}nm")
    print(f"   E1={raw['evaluator_e1_fdfd']['Q0_over_Q1']:.3f}, E2={raw['evaluator_e2_coupled_mode']['Q0_over_Q1']:.3f}, E4={raw['evaluator_e4_gauss_bragg']['Q0_over_Q1']:.3f}, E6={raw['evaluator_e6_regression']['Q0_over_Q1']:.3f}, off={raw['eat_eval_official']['Q0_over_Q1']:.3f}")
    if met.get('outliers_rejected'):
        print(f"   outliers: {met['outliers_rejected']}")
