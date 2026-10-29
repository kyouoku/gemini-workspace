import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_dual_gaussian(
    a_nm=197.0,
    r0_nm=48.0,
    A1=100.0,
    sig1=500.0,
    A2=40.0,
    sig2=900.0,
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
                ur1 = A1 * (r0 / sig1) * math.exp(-((r0 / sig1) ** 2))
                ur2 = A2 * (r0 / sig2) * math.exp(-((r0 / sig2) ** 2))
                ur = ur1 + ur2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"dual_A1_{A1}_s1_{sig1}_A2_{A2}_s2_{sig2}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Exploring Dual-Gaussian Envelope Families ===")
best_score = 0.075697
best_config = None

for A1 in [90.0, 105.0, 114.0, 120.0]:
    for sig1 in [500.0, 550.0, 575.0]:
        for A2 in [10.0, 20.0, 30.0, 40.0, 50.0]:
            for sig2 in [750.0, 900.0, 1100.0]:
                cand = build_dual_gaussian(A1=A1, sig1=sig1, A2=A2, sig2=sig2)
                ok, msg, geom = official_eval.check_fabrication_gates(cand)
                if not ok:
                    continue
                # Fast pre-check: solve ideal envelope mode
                ideal = official_eval.solve_envelope_and_physics(
                    [(float(h[0]), float(h[1])) for h in cand["holes_nm"]],
                    [48.0] * len(cand["holes_nm"]),
                    geom["t_nm"],
                    geom["a_eff_nm"]
                )
                vm = ideal["vm_norm"]
                # Target sweet spot: vm in [1.70, 2.50]
                if not (1.68 <= vm <= 2.80):
                    continue
                
                # Run full surrogate with 8 disorder realizations
                score, met = official_eval.evaluate_surrogate(cand, geom)
                if score > best_score:
                    best_score = score
                    best_config = (A1, sig1, A2, sig2, met)
                    print(f"*** NEW BEST: SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | w_min={met['w_min_nm']:.1f} | A1={A1}, s1={sig1}, A2={A2}, s2={sig2}")

if best_config:
    print(f"\nFinal Best Score: {best_score:.6f} with config {best_config}")
else:
    print("\nNo candidate exceeded 0.075697")
