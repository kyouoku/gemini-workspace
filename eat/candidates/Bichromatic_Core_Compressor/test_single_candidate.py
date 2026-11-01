#!/usr/bin/env python3
import time
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

from bichromatic_eval_helper import make_bichromatic_cavity, evaluate_candidate

t0 = time.time()
cand = make_bichromatic_cavity(
    A_in=12.0,
    sigmax_in=300.0,
    sigmay_in=240.0,
    p_in=2.0,
    A_out_core=163.0,
    sigmax_out=538.2,
    sigmay_out=493.4,
    p_out_core=2.2,
    name="cand_Ain12_Aout163_sy240"
)
ok, msg, score, metrics = evaluate_candidate(cand)
dt = time.time() - t0
print(f"ok={ok}, msg={msg}, score={score:.6f}, time={dt:.1f}s")
print(f"Vm={metrics.get('Vm_lambda_n3')}, Q_ideal={metrics.get('Q_ideal')}, Q_robust={metrics.get('Q_robust_sigma3nm')}, Q0/Q1={metrics.get('Q0_over_Q1')}, w_min={metrics.get('w_min_nm')}, r_cm/a={metrics.get('cm_drift_over_a')}")
print("Raw Vms:", metrics.get("raw_predictions", {}))
print("Outliers rejected:", metrics.get("outliers_rejected"))
