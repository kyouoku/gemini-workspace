import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def seed_audit(name, cand):
    seeds = [20261102, 12345, 67890, 42, 99999, 10101, 777777, 314159, 271828, 54321]
    scores = []
    q_robs = []
    q_rets = []
    drifts = []
    for s in seeds:
        res = predict(cand, n_mc=8, seed=s)
        scores.append(res["SCORE"])
        q_robs.append(res["Q_robust_sigma3"])
        q_rets.append(res["Q_retention"])
        drifts.append(res["cm_drift_over_a"])
    
    print(f"\n=== Seed Audit: {name} ===")
    print(f"SCORE: mean={np.mean(scores):.6f}, min={np.min(scores):.6f}, max={np.max(scores):.6f}, std={np.std(scores):.6f}")
    print(f"Q_robust: mean={np.mean(q_robs):.1f}, min={np.min(q_robs):.1f}, max={np.max(q_robs):.1f}")
    print(f"Q_ret: mean={np.mean(q_rets):.4f}, min={np.min(q_rets):.4f}, max={np.max(q_rets):.4f}")
    print(f"drift: mean={np.mean(drifts):.4f}, min={np.min(drifts):.4f}, max={np.max(drifts):.4f}")
    all_pass = all(s > 0.170 and r >= 0.50 and d <= 0.40 for s, r, d in zip(scores, q_rets, drifts))
    print(f"All 10 seeds pass strict gates: {all_pass}")
    return scores, q_robs, q_rets, drifts

cand_base = make_cavity(A=182.00, p=1.521, sigma_d=502.00)
seed_audit("Baseline (Iteration 13 Champion)", cand_base)

cand_c1 = make_cavity(A=182.00, p=1.524, sigma_d=502.50)
seed_audit("Candidate 1 (A=182.0, p=1.524, sd=502.50)", cand_c1)

cand_c2 = make_cavity(A=182.00, p=1.524, sigma_d=502.55)
seed_audit("Candidate 2 (A=182.0, p=1.524, sd=502.55)", cand_c2)

cand_c3 = make_cavity(A=182.00, p=1.524, sigma_d=502.60)
seed_audit("Candidate 3 (A=182.0, p=1.524, sd=502.60)", cand_c3)

cand_c4 = make_cavity(A=182.00, p=1.525, sigma_d=502.60)
seed_audit("Candidate 4 (A=182.0, p=1.525, sd=502.60)", cand_c4)

cand_safe = make_cavity(A=182.00, p=1.524, sigma_d=502.00)
seed_audit("Candidate Safe (A=182.0, p=1.524, sd=502.00)", cand_safe)
