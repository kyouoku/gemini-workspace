#!/usr/bin/env python3
"""Detailed evaluation of the two champion candidates for Disorder Retention Maximizer."""
import json
import sys
from pathlib import Path

workspace_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace_root))

from eat.evaluators.v3.surrogate_v3 import predict, check_gates
from eat.candidates.Disorder_Retention_Maximizer.explore import make_cavity

def test_cand(name, r0, sd, A, p):
    cand = make_cavity(a_nm=197.0, r0_nm=r0, t_nm=150.0, p=p, sigma_d=sd, A=A, name=name)
    ok, viols, meta = check_gates(cand)
    print(f"=== {name} ===")
    print(f"Gate OK: {ok}, viols: {viols}, w_min: {meta['w_min_nm']:.2f} nm, N={len(cand['holes_nm'])}")
    res = predict(cand, n_mc=8)
    print(json.dumps(res, indent=2))
    return res

if __name__ == "__main__":
    # Candidate 1: Drift-Suppressed Deep Pinning Champion (Target: r_cm/a <= 0.380, Q_ret >= 0.55)
    r1 = test_cand("drift_suppressed_deep_pinning_v1", r0=39.25, sd=502.30, A=182.0, p=1.5136)
    
    # Candidate 2: Retention-Maximized Safe-Bragg Champion (Target: Q_ret >= 0.55, Max SCORE with safe buffer)
    r2 = test_cand("safe_bragg_retention_maximized_v1", r0=39.30, sd=502.20, A=182.0, p=1.5210)

    # Candidate 3: Boundary-Peak Retention Champion (Target: Maximum SCORE at sd=502.50)
    r3 = test_cand("boundary_peak_retention_v1", r0=39.30, sd=502.50, A=182.0, p=1.5210)
