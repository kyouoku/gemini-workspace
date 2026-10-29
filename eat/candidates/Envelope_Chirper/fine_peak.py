import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

from super_gaussian_chirp import build_super_gaussian

print("=== Fine-tuning around r0=37.5-38.5 nm, A=199-201 nm ===")
results = []
for r0 in [37.2, 37.5, 37.8, 38.0, 38.2, 38.5]:
    for A in [198.5, 199.0, 199.5, 200.0, 200.5, 201.0]:
        cand = build_super_gaussian(p_power=2.2, A_nm=A, sigma_d_nm=650.0, r0_nm=r0)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            continue
        score, met = official_eval.evaluate_surrogate(cand, geom)
        results.append((score, r0, A, met))

results.sort(key=lambda x: x[0], reverse=True)
print("\nTop 10 configurations:")
for s, r0, A, met in results[:10]:
    print(f"SCORE={s:.6f} | r0={r0:.2f}, A={A:.1f} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | w_min={met['w_min_nm']:.2f}")
