import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

from super_gaussian_chirp import build_super_gaussian

print("=== Fine-tuning A around 200.0 nm (p=2.2, sig=650.0, a=197.0) ===")
results = []
for A in [195.0, 196.0, 197.0, 198.0, 199.0, 200.0, 201.0, 202.0, 203.0, 204.0]:
    cand = build_super_gaussian(p_power=2.2, A_nm=A, sigma_d_nm=650.0)
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        continue
    score, met = official_eval.evaluate_surrogate(cand, geom)
    results.append((score, A, met))
    print(f"A={A:5.1f} | SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | w_min={met['w_min_nm']:.2f}")

results.sort(key=lambda x: x[0], reverse=True)
best_score, best_A, best_met = results[0]
print(f"\nOptimal A: {best_A} with SCORE: {best_score:.6f}")
