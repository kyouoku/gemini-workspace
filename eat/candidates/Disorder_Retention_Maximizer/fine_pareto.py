#!/usr/bin/env python3
"""Fine search for Pareto optimal candidates (maximizing SCORE under drift <= 0.380 and Q_ret >= 0.55)."""
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

def main():
    results = []
    
    # Fine sweep of p between 1.511 and 1.515, and A between 181.8 and 182.3
    p_vals = np.linspace(1.5110, 1.5130, 9)
    A_vals = [181.8, 181.9, 182.0, 182.05, 182.1]
    sd_vals = [501.8, 502.0, 502.2]
    r0_vals = [39.20, 39.25, 39.30]

    for p in p_vals:
        for A in A_vals:
            for sd in sd_vals:
                for r0 in r0_vals:
                    cand = make_cavity(a_nm=197.0, r0_nm=r0, t_nm=150.0, p=p, sigma_d=sd, A=A)
                    res = predict(cand, n_mc=8)
                    score = res['SCORE']
                    q_id = res['Q_ideal']
                    q_rob = res['Q_robust_sigma3']
                    q_ret = res['Q_retention']
                    drift = res['cm_drift_over_a']
                    dvm = res['dVm_rel_sigma3nm']
                    w_min = res['diagnostics']['w_min_nm']
                    results.append((score, r0, sd, A, p, q_id, q_rob, q_ret, drift, dvm, w_min))

    valid = [r for r in results if r[8] <= 0.380 and r[7] >= 0.55]
    print(f"Total evaluated: {len(results)}, Valid (drift<=0.380, Q_ret>=0.55): {len(valid)}")
    valid.sort(key=lambda x: x[0], reverse=True)
    print("\nTop 15 Valid Configurations by SCORE:")
    for r in valid[:15]:
        print(f"SCORE={r[0]:.6f} | r0={r[1]:.2f}, sd={r[2]:.1f}, A={r[3]:.2f}, p={r[4]:.4f} | "
              f"Q_id={r[5]:.1f}, Q_rob={r[6]:.1f}, Q_ret={r[7]:.4f}, drift={r[8]:.4f}, w_min={r[10]:.2f}")

if __name__ == "__main__":
    main()
