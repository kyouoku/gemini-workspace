import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cavity_params(a_nm=197.0, r0_nm=53.0, A_nm=90.0, sigma_d_nm=600.0, max_radius_nm=2050.0):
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

print("=== Fast Sweep r0 in [51, 55] with tuned A, sigma_d ===")
results = []
for r0 in [50.0, 51.0, 52.0, 53.0, 54.0, 55.0]:
    for sig in [550.0, 600.0, 650.0]:
        for A in [70.0, 85.0, 100.0, 115.0]:
            cand = build_cavity_params(a_nm=197.0, r0_nm=r0, A_nm=A, sigma_d_nm=sig)
            ok, msg, geom = official_eval.check_fabrication_gates(cand)
            if not ok:
                continue
            # Evaluate ideal first
            ideal = official_eval.solve_envelope_and_physics(
                [(float(h[0]), float(h[1])) for h in cand["holes_nm"]],
                [r0] * len(cand["holes_nm"]),
                geom["t_nm"],
                geom["a_eff_nm"]
            )
            vm = ideal["vm_norm"]
            if 1.55 <= vm <= 4.0:
                # Run full surrogate
                score, met = official_eval.evaluate_surrogate(cand, geom)
                results.append((score, r0, sig, A, met))
                print(f"r0={r0:.1f}, sig={sig:.0f}, A={A:.1f} -> SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.3f} | drift={met['cm_drift_over_a']:.3f} | dVm={met['dVm_rel_sigma3nm']:.3f} | Q_id={met['Q_ideal']:.1f} | gap={ideal['mean_mirror_fill']:.3f}")

results.sort(key=lambda x: x[0], reverse=True)
print("\nTop 5 results:")
for s, r0, sig, A, met in results[:5]:
    print(f"SCORE={s:.6f} | r0={r0}, sig={sig}, A={A} | Vm={met['Vm_lambda_n3']:.3f} | drift={met['cm_drift_over_a']:.3f} | w_min={met['w_min_nm']:.1f}")
