import sys
import math
from pathlib import Path
import numpy as np

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))

import surrogate_v3
from test_larger_r import make_cavity_full

print("=== Testing Center-Pinned Candidates with Full 8-MC Run ===")
configs = [
    (197.0, 39.0, 150.0, 220.0, 600.0, 2.2),
    (197.0, 39.0, 150.0, 220.0, 650.0, 2.2),
    (197.0, 39.0, 150.0, 250.0, 600.0, 2.2),
    (197.0, 39.0, 150.0, 250.0, 650.0, 2.2),
    (197.0, 39.0, 150.0, 280.0, 600.0, 2.2),
    (197.0, 39.0, 150.0, 280.0, 650.0, 2.2),
    (196.5, 39.0, 150.0, 250.0, 650.0, 2.2),
    (197.5, 39.0, 150.0, 250.0, 650.0, 2.2),
]

for a, r0, t, A, sd, p in configs:
    d = make_cavity_full(a, r0, t, A, sd, p, max_radius_nm=2000.0)
    res = surrogate_v3.predict(d, n_mc=8)
    q = res["Q_ideal"]
    q_rob = res["Q_robust_sigma3"]
    q_ret = res["Q_retention"]
    vm = res["Vm_over_lambda_n_cubed"]
    dvm = res["dVm_rel_sigma3nm"]
    drift = res["cm_drift_over_a"]
    score = res["SCORE"]
    max_ur = res["diagnostics"]["max_ur_nm"]
    w_min = res["diagnostics"]["w_min_nm"]
    gamma = res["Gamma_GaN"]
    q0_q1 = res["Q0_over_Q1"]
    all_met = res["all_6_targets_met"]
    print(f"a={a:.1f}, A={A:.1f}, sd={sd:.1f} | max_ur={max_ur:.2f}, w_min={w_min:.1f} | Q={q:.1f}, Q_rob={q_rob:.1f}, ret={q_ret:.3f} | Vm={vm:.4f}, dVm={dvm:.3f}, drift={drift:.4f} | Gamma={gamma:.4f}, Q0/Q1={q0_q1:.2f} | SCORE={score:.6f}")
