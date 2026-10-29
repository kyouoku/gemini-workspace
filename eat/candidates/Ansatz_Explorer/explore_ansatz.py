#!/usr/bin/env python3
"""Ansatz Explorer for GaN Uniform-Hole Micro-Oscillator.
Tests different geometric modulation families and evaluates them with official surrogate.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Callable

# Add eat directory to sys.path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))

import eval as official_eval

def test_ansatz(name: str, builder: Callable[[], dict[str, Any]], verbose: bool = True) -> tuple[float, dict[str, Any]]:
    design = builder()
    ok, msg, geom_meta = official_eval.check_fabrication_gates(design)
    if not ok:
        if verbose:
            print(f"[{name}] FAB GATE FAIL: {msg}")
        return 0.0, {"gate_error": msg}
    score, metrics = official_eval.evaluate_surrogate(design, geom_meta)
    if verbose:
        print(f"[{name}] SCORE: {score:.6f} | Q_ideal: {metrics['Q_ideal']:.1f} | Q_rob: {metrics['Q_robust_sigma3nm']:.1f} | Vm: {metrics['Vm_lambda_n3']:.3f} | w_min: {metrics['w_min_nm']:.1f} | Q0/Q1: {metrics['Q0_over_Q1']:.2f} | targets_met: {metrics['all_6_targets_met']}")
    return score, metrics

if __name__ == "__main__":
    from candidate.cavity_design import build_cavity
    test_ansatz("Baseline", build_cavity)
