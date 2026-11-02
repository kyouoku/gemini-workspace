import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, predict
from sweep import make_cavity

def fine_sweep():
    print("=== High Resolution Grid: Left Shoulder Resonance Window ===")
    
    # We want max_ur in [69.85, 70.30] nm
    # Let's explore A in [181.9, 182.8], p in [1.518, 1.526], sigma_d in [500.5, 503.0]
    A_list = np.linspace(181.90, 182.60, 15)
    p_list = [1.518, 1.520, 1.521, 1.522, 1.523, 1.524, 1.525, 1.526]
    sd_list = [501.0, 501.5, 502.0, 502.3, 502.5, 502.8, 503.0]

    winners = []
    total = len(A_list) * len(p_list) * len(sd_list)
    print(f"Total configurations to evaluate: {total}")
    
    count = 0
    for sd in sd_list:
        for p in p_list:
            for A in A_list:
                cand = make_cavity(A=float(A), p=float(p), sigma_d=float(sd))
                ok, viols, meta = check_gates(cand)
                if not ok:
                    continue
                res = predict(cand, n_mc=8, seed=20261102)
                count += 1
                
                score = res["SCORE"]
                q_id = res["Q_ideal"]
                q_rob = res["Q_robust_sigma3"]
                q_ret = res["Q_retention"]
                drift = res["cm_drift_over_a"]
                max_ur = res["diagnostics"]["max_ur_nm"]
                w_min = res["diagnostics"]["w_min_nm"]
                dvm = res["dVm_rel_sigma3nm"]

                # We look for Q_ideal >= 2000, Q_ret >= 0.50, drift <= 0.40, score >= 0.173643
                if q_id >= 2000.0 and q_ret >= 0.50 and drift <= 0.40:
                    winners.append({
                        "A": float(A), "p": float(p), "sd": float(sd),
                        "max_ur": max_ur, "score": score,
                        "q_ideal": q_id, "q_robust": q_rob, "q_ret": q_ret,
                        "drift": drift, "w_min": w_min, "dvm": dvm,
                        "cand": cand
                    })

    winners.sort(key=lambda x: x["score"], reverse=True)
    print(f"\nCompleted {count} evaluations. Found {len(winners)} candidates meeting strict criteria!")
    
    header = f"{'A (nm)':>7} {'p':>6} {'sd (nm)':>7} {'max_ur':>7} {'SCORE':>8} {'Q_ideal':>8} {'Q_robust':>8} {'Q_ret':>6} {'drift':>6} {'w_min':>6}"
    print("\n--- Top 20 Candidates ---")
    print(header)
    print("-" * len(header))
    for w in winners[:20]:
        print(f"{w['A']:7.2f} {w['p']:6.3f} {w['sd']:7.1f} {w['max_ur']:7.2f} {w['score']:8.6f} {w['q_ideal']:8.2f} {w['q_robust']:8.2f} {w['q_ret']:6.4f} {w['drift']:6.4f} {w['w_min']:6.2f}")

    import json
    # Save top winners
    out_winners = [{k: v for k, v in w.items() if k != "cand"} for w in winners]
    with open(Path(__file__).parent / "fine_winners.json", "w") as f:
        json.dump(out_winners, f, indent=2)

if __name__ == "__main__":
    fine_sweep()
