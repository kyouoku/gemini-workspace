import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

from super_gaussian_chirp import build_super_gaussian

print("=== Checking r0 sensitivity around 48.0 nm ===")
for r0 in [47.0, 47.5, 48.0, 48.5, 49.0, 50.0]:
    for A in [200.0, 202.0]:
        cand = build_super_gaussian(p_power=2.2, A_nm=A, sigma_d_nm=650.0, r0_nm=r0)
        ok, msg, geom = official_eval.check_fabrication_gates(cand)
        if not ok:
            continue
        score, met = official_eval.evaluate_surrogate(cand, geom)
        print(f"r0={r0:.1f}, A={A:.1f} | SCORE={score:.6f} | Vm={met['Vm_lambda_n3']:.4f} | drift={met['cm_drift_over_a']:.4f} | dVm={met['dVm_rel_sigma3nm']:.4f} | w_min={met['w_min_nm']:.2f}")
