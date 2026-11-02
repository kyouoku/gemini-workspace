#!/usr/bin/env python3
"""Co-tuning search for high SCORE, Q_retention >= 0.55, and drift <= 0.380."""
import sys
from pathlib import Path

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

def main():
    candidates = []
    
    # We want:
    # 1. drift <= 0.380 (strict requirement from prompt)
    # 2. Q_retention >= 0.55
    # 3. SCORE as high as possible
    # 4. w_min >= 40.0 (charter >= 50.0)
    
    # Let's test a fine grid of p around 1.512 and also examine if higher A or sd can restore Q while keeping drift <= 0.38
    print("Testing p in [1.510, 1.521] x sd in [501.5, 502.5] x r0 in [39.20, 39.30]")
    for p_val in [1.510, 1.512, 1.514, 1.516, 1.518, 1.520, 1.521]:
        for r0_val in [39.20, 39.25, 39.30]:
            for sd_val in [501.8, 502.0, 502.2, 502.5]:
                for A_val in [182.0, 182.5, 183.0]:
                    cand = make_cavity(a_nm=197.0, r0_nm=r0_val, t_nm=150.0, p=p_val, sigma_d=sd_val, A=A_val)
                    res = predict(cand, n_mc=8)
                    score = res['SCORE']
                    q_id = res['Q_ideal']
                    q_rob = res['Q_robust_sigma3']
                    q_ret = res['Q_retention']
                    drift = res['cm_drift_over_a']
                    dvm = res['dVm_rel_sigma3nm']
                    w_min = res['diagnostics']['w_min_nm']
                    candidates.append((score, r0_val, sd_val, A_val, p_val, q_id, q_rob, q_ret, drift, dvm, w_min))
                    if drift <= 0.380 and q_ret >= 0.55:
                        print(f"MATCH: SCORE={score:.6f}, r0={r0_val:.2f}, sd={sd_val:.1f}, A={A_val:.1f}, p={p_val:.3f} | "
                              f"Q_id={q_id:.1f}, Q_rob={q_rob:.1f}, Q_ret={q_ret:.4f}, drift={drift:.4f}, w_min={w_min:.2f}")

    print("\n" + "="*60)
    matching = [c for c in candidates if c[8] <= 0.380 and c[7] >= 0.55]
    print(f"Total matching candidates with drift <= 0.380 and Q_ret >= 0.55: {len(matching)}")
    matching.sort(key=lambda x: x[0], reverse=True)
    print("\nTop 10 Matching Candidates by SCORE:")
    for row in matching[:10]:
        print(f"SCORE={row[0]:.6f} | r0={row[1]:.2f}, sd={row[2]:.1f}, A={row[3]:.1f}, p={row[4]:.3f} | "
              f"Q_rob={row[6]:.1f}, Q_ret={row[7]:.4f}, drift={row[8]:.4f}, dVm={row[9]:.4f}, w_min={row[10]:.2f}")

if __name__ == "__main__":
    main()
