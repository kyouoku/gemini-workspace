#!/usr/bin/env python3
"""Fine-tune the boundary around sd=502.2-502.35 and p=1.5130-1.5140."""
import sys
from pathlib import Path
import numpy as np

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

print("=== Fine-tuning around sd in [502.1, 502.35] and p in [1.5130, 1.5140] ===")
results = []
for sd in [502.10, 502.20, 502.25, 502.30, 502.35]:
    for p in [1.5130, 1.5132, 1.5134, 1.5135, 1.5136, 1.5137, 1.5138, 1.5140]:
        for A in [182.00, 182.02]:
            for r0 in [39.25, 39.30]:
                cand = make_cavity(a_nm=197.0, r0_nm=r0, t_nm=150.0, p=p, sigma_d=sd, A=A)
                res = predict(cand, n_mc=8)
                score = res['SCORE']
                drift = res['cm_drift_over_a']
                q_ret = res['Q_retention']
                q_rob = res['Q_robust_sigma3']
                q_id = res['Q_ideal']
                results.append((score, r0, sd, A, p, q_id, q_rob, q_ret, drift))
                if drift <= 0.380 and q_ret >= 0.55:
                    print(f"PASS: SCORE={score:.6f} | r0={r0:.2f}, sd={sd:.2f}, A={A:.2f}, p={p:.4f} | "
                          f"Q_id={q_id:.1f}, Q_rob={q_rob:.1f}, Q_ret={q_ret:.4f}, drift={drift:.4f}")

valid = [r for r in results if r[8] <= 0.380 and r[7] >= 0.55]
valid.sort(key=lambda x: x[0], reverse=True)
print("\nTop 5 Valid Candidates:")
for r in valid[:5]:
    print(f"SCORE={r[0]:.6f} | r0={r[1]:.2f}, sd={r[2]:.2f}, A={r[3]:.2f}, p={r[4]:.4f} | "
          f"Q_id={r[5]:.1f}, Q_rob={r[6]:.1f}, Q_ret={r[7]:.4f}, drift={r[8]:.4f}")
