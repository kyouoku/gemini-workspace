#!/usr/bin/env python3
"""Evaluation utility for Ansatz Evolver (Iteration 5)."""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

REPO_EAT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_EAT))

import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def evaluate_candidate(cand: dict[str, Any], verbose: bool = True) -> tuple[float, dict[str, Any]]:
    name = cand.get("name", "candidate")
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        if verbose:
            print(f"[{name}] FABRICATION GATE FAIL: {msg}")
        return 0.0, {"ok": False, "msg": msg}

    t0 = time.time()
    surr_score, surr_m = official_eval.evaluate_surrogate(cand, geom)
    score, ens_m = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=REPO_EAT.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    t1 = time.time()

    if verbose:
        rej_vm = ens_m.get("outliers_rejected", {}).get("Vm", [])
        rej_str = ",".join(s.replace("evaluator_", "") for s in rej_vm) if rej_vm else "none"
        print(f"[{name}] SCORE: {score:.6f} | Surr: {surr_score:.6f} | time: {t1-t0:.2f}s")
        print(f"  Vm: {ens_m['Vm_lambda_n3']:.4f} | Q_id: {ens_m['Q_ideal']:.1f} | Q0/Q1: {ens_m['Q0_over_Q1']:.3f} | Gamma: {ens_m['Gamma_GaN']:.4f} | dlam: {ens_m['delta_lambda_nm']:.3f} nm")
        print(f"  w_min: {geom['w_min_nm']:.2f} nm | 2r0: {2*geom['r0_nm']:.2f} nm | cm_drift: {surr_m['cm_drift_over_a']:.4f} | dVm: {surr_m['dVm_rel_sigma3nm']:.4f}")
        print(f"  Rej Vm: {rej_str}")
        print(f"  Raw Vm: { {k.replace('evaluator_', ''): v.get('Vm') for k, v in ens_m['raw_predictions'].items()} }")
        print(f"  Raw Q0/Q1: { {k.replace('evaluator_', ''): v.get('Q0_over_Q1') for k, v in ens_m['raw_predictions'].items()} }")

    return score, {
        "ok": True,
        "score": score,
        "surr_score": surr_score,
        "metrics": ens_m,
        "surr_metrics": surr_m,
        "geom": geom,
        "time": t1 - t0,
    }


if __name__ == "__main__":
    from candidate import cavity_design
    print("--- Evaluating current production candidate (cavity_design.py) ---")
    evaluate_candidate(cavity_design.build_cavity())

    print("\n--- Evaluating Mode_Selectivity_Specialist best_ansatz.py ---")
    sys.path.insert(0, str(REPO_EAT / "candidates" / "Mode_Selectivity_Specialist"))
    import best_ansatz as mss_cand
    evaluate_candidate(mss_cand.build_cavity())
