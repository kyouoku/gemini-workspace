import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity_params(a_nm=197.0, r0_nm=52.0, A_nm=114.0, sigma_d_nm=575.0, max_radius_nm=2050.0):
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
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** 2))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"test_a{a_nm}_r{r0_nm}_A{A_nm}_sig{sigma_d_nm}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Testing variations of sigma_d and A with r0=50.0 nm, a=197.0 nm ===")
for sig in [575.0, 650.0, 750.0, 850.0, 950.0]:
    for A in [60.0, 80.0, 100.0, 114.0, 130.0]:
        cand = build_cavity_params(a_nm=197.0, r0_nm=50.0, A_nm=A, sigma_d_nm=sig)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            continue
        score, met = official_eval.evaluate_surrogate(cand, geom)
        print(f"sig={sig:5.0f}, A={A:5.1f} | SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.3f} | drift={met['cm_drift_over_a']:.3f} | dVm={met['dVm_rel_sigma3nm']:.3f} | Q_id={met['Q_ideal']:.1f} | Q_rob={met['Q_robust_sigma3nm']:.1f}")
