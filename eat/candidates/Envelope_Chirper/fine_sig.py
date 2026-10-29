import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity_params(A_nm, sigma_d_nm, r0_nm=48.0, a_nm=197.0, max_radius_nm=2000.0):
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
        "name": f"sweep_A{A_nm}_sig{sigma_d_nm}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Fine-tuning sigma_d with A=112.0, 114.0, a=197.0 ===")
for A in [112.0, 113.0, 114.0]:
    for sig in [560.0, 565.0, 570.0, 575.0, 580.0, 585.0]:
        cand = build_cavity_params(A_nm=A, sigma_d_nm=sig)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            continue
        score, met = official_eval.evaluate_surrogate(cand, geom)
        print(f"A={A:5.1f}, sig={sig:5.1f} | SCORE={score:.6f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | Vm={met['Vm_lambda_n3']:.4f} | w_min={met['w_min_nm']:.1f}")
