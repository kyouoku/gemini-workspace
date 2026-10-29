import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_super_gaussian(
    a_nm=197.0,
    r0_nm=48.0,
    A_nm=200.0,
    sigma_d_nm=650.0,
    p_power=2.2,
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
                ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0

            holes.append((round(x, 4), round(y, 4)))

    return {
        "name": f"super_gauss_a{a_nm}_A{A_nm}_sig{sigma_d_nm}_p{p_power}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

print("=== Benchmarking Baseline Super-Gaussian (p=2.2, A=200, sig=650) ===")
cand_base = build_super_gaussian(p_power=2.2, A_nm=200.0, sigma_d_nm=650.0)
ok, msg, geom = official_eval.check_fabrication_gates(cand_base)
print(f"Gates ok={ok}, msg={msg}")
if ok:
    score, met = official_eval.evaluate_surrogate(cand_base, geom)
    print(f"SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | w_min={met['w_min_nm']:.2f}")

print("\n=== Exploring Parameter Grid (p, sigma_d, A) ===")
results = []
for p in [2.1, 2.2, 2.3, 2.4]:
    for sig in [650.0, 670.0, 690.0, 710.0]:
        for A in [190.0, 205.0, 220.0, 235.0, 250.0]:
            cand = build_super_gaussian(p_power=p, A_nm=A, sigma_d_nm=sig)
            ok, msg, geom = official_eval.check_fabrication_gates(cand)
            if not ok:
                continue
            # Evaluate surrogate
            score, met = official_eval.evaluate_surrogate(cand, geom)
            drift = met["cm_drift_over_a"]
            dVm = met["dVm_rel_sigma3nm"]
            vm = met["Vm_lambda_n3"]
            wmin = met["w_min_nm"]
            
            # Check gates strictly
            if drift <= 0.50 and dVm <= 0.20 and 1.50 <= vm <= 5.0 and wmin >= 40.0:
                results.append((score, p, sig, A, met))
                print(f"p={p:.1f}, sig={sig:.0f}, A={A:.0f} -> SCORE={score:.6f} | Vm={vm:.4f} | drift={drift:.4f} | dVm={dVm:.4f} | w_min={wmin:.1f}")

results.sort(key=lambda x: x[0], reverse=True)
print("\nTop 5 Candidates:")
for s, p, sig, A, met in results[:5]:
    print(f"SCORE={s:.6f} | p={p}, sig={sig}, A={A} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | w_min={met['w_min_nm']:.1f}")
