#!/usr/bin/env python3
"""Benchmark test harness for Ansatz Architect prototyping."""
import sys
import os
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

def test_design(builder_fn, name="candidate"):
    cand = builder_fn()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"[{name}] GATE VIOLATION: {msg}")
        return 0.0, {"gate_ok": False, "msg": msg}
    
    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent)
    t1 = time.time()
    
    print(f"[{name}] Time: {t1-t0:.2f}s | SCORE: {score:.6f}")
    print(f"    Q_ideal: {metrics['Q_ideal']} | Vm: {metrics['Vm_lambda_n3']} | Q0/Q1: {metrics['Q0_over_Q1']} | Gamma: {metrics['Gamma_GaN']}")
    print(f"    w_min: {metrics['w_min_nm']:.2f} nm | 2r0: {2*geom['r0_nm']:.2f} nm | max_r: {geom['max_outer_r_nm']:.1f} nm")
    print(f"    Raw Vm: { {k: v.get('Vm') for k, v in metrics['raw_predictions'].items()} }")
    print(f"    Raw Q_ideal: { {k: v.get('Q_ideal') for k, v in metrics['raw_predictions'].items()} }")
    print(f"    Raw Q0/Q1: { {k: v.get('Q0_over_Q1') for k, v in metrics['raw_predictions'].items()} }")
    return score, metrics

if __name__ == "__main__":
    from candidate import cavity_design
    print("Testing current production candidate:")
    test_design(cavity_design.build_cavity, "current_production")
