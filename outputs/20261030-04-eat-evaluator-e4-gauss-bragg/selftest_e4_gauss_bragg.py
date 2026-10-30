#!/usr/bin/env python3
"""Self-test script for E4 (Gaussian Variational + Bragg Reflection) surrogate evaluator.

Evaluates two baseline designs:
1. Unperturbed triangular lattice (a = 172.0 nm, r0 = 38.7 nm, t = 150.0 nm)
2. Current candidate design in `eat/candidate/cavity_design.py`
Outputs a formatted Markdown comparison table and JSON details.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR))

import evaluator_e4_gauss_bragg as e4

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_unperturbed_baseline() -> dict[str, Any]:
    """Build unperturbed triangular lattice baseline (a=172 nm, r0=38.7 nm, t=150 nm)."""
    a_nm = 172.0
    r0_nm = 38.70
    t_nm = 150.0
    max_radius_nm = 2000.0
    n_rings = 12

    holes: list[tuple[float, float]] = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x = a_nm * (m + 0.5 * n)
            y = a_nm * (SQRT3_2 * n)
            if math.hypot(x, y) <= max_radius_nm:
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "unperturbed_triangular_a172_r38p7_t150",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def load_candidate_design() -> dict[str, Any]:
    """Load current candidate design from eat/candidate/cavity_design.py."""
    repo_root = THIS_DIR.parents[1]
    cand_dir = repo_root / "eat" / "candidate"
    sys.path.insert(0, str(cand_dir))
    import cavity_design

    return cavity_design.build_cavity()


def run_selftest() -> None:
    designs = [
        ("Baseline 1: Unperturbed Lattice (a=172, r0=38.7, t=150)", build_unperturbed_baseline()),
        ("Baseline 2: Candidate Design (cavity_design.py)", load_candidate_design()),
    ]

    results: list[tuple[str, dict[str, Any], float]] = []
    for label, d in designs:
        t0 = time.perf_counter()
        res = e4.predict(d, mc_seeds=8, sigma_nm=3.0)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        results.append((label, res, elapsed_ms))

    print("# E4 (Gaussian Variational + Bragg) Self-Test Results\n")
    headers = [
        "Metric",
        "Baseline 1 (Unperturbed a=172)",
        "Baseline 2 (cavity_design.py)",
    ]
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join(["---"] * len(headers)) + " |")

    keys = [
        ("gate_ok", "gate_ok"),
        ("N_holes", "diagnostics.n_holes"),
        ("w_min (nm)", "diagnostics.w_min_nm"),
        ("Q_ideal", "Q_ideal"),
        ("Q_robust_sigma3", "Q_robust_sigma3"),
        ("Q_retention", "Q_retention"),
        ("Vm / (lambda0/n)^3", "Vm_over_lambda_n_cubed"),
        ("Q0 / Q1", "Q0_over_Q1"),
        ("delta_lambda (nm)", "delta_lambda_nm"),
        ("Gamma_GaN", "Gamma_GaN"),
        ("sigma_env (nm)", "diagnostics.sigma_env_nm"),
        ("p_env", "diagnostics.p_env"),
        ("Q_in_bragg", "diagnostics.Q_in_bragg"),
        ("Q_out_rad", "diagnostics.Q_out_rad"),
        ("Runtime (ms)", "_runtime_ms"),
    ]

    for row_label, kpath in keys:
        vals: list[str] = []
        for _, res, elapsed_ms in results:
            if kpath == "_runtime_ms":
                vals.append(f"{elapsed_ms:.1f}")
            elif "." in kpath:
                p1, p2 = kpath.split(".", 1)
                v = res.get(p1, {}).get(p2)
                vals.append(str(v))
            else:
                vals.append(str(res.get(kpath)))
        print(f"| {row_label} | {vals[0]} | {vals[1]} |")

    print("\n## Raw JSON Outputs\n")
    for label, res, _ in results:
        print(f"### {label}")
        print(json.dumps(res, indent=2, ensure_ascii=False))
        print()


if __name__ == "__main__":
    run_selftest()
