#!/usr/bin/env python3
"""Self-test script for E3 Perturbation Evaluator on Baseline Unperturbed vs Current Candidate Design."""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[1]
sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(REPO_ROOT / "eat" / "candidate"))

import cavity_design
import evaluator_e3_perturbation as e3

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_unperturbed_baseline() -> dict[str, Any]:
    """Build unperturbed triangular lattice baseline: a=172 nm, r0=38.7 nm, t=150 nm."""
    a_nm = 172.0
    r0_nm = 38.7
    t_nm = 150.0
    max_radius_nm = 2000.0
    n_rings = 13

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


def run_selftest() -> None:
    d_base = build_unperturbed_baseline()
    d_cand = cavity_design.build_cavity()

    res_base = e3.predict(d_base, seed=20261030, n_mc=10)
    res_cand = e3.predict(d_cand, seed=20261030, n_mc=10)

    metrics = [
        ("gate_ok", "Gate OK"),
        ("Q_ideal", "Q_ideal"),
        ("Q_robust_sigma3", "Q_robust (sigma=3nm)"),
        ("Q_retention", "Q_retention"),
        ("Vm_over_lambda_n_cubed", "Vm / (lambda0/n)^3"),
        ("Q0_over_Q1", "Q0 / Q1"),
        ("delta_lambda_nm", "delta_lambda [nm]"),
        ("Gamma_GaN", "Gamma_GaN"),
    ]

    diag_keys = [
        ("n_holes", "N_holes"),
        ("a_eff_nm", "a_eff [nm]"),
        ("min_wall_nm", "min_wall [nm]"),
        ("dw0_over_w0_1st_order", "dw0/w0 (1st order)"),
    ]

    print("# E3 Perturbation Evaluator Self-Test Results\n")
    print(f"| Metric | Unperturbed Baseline (`a=172, r0=38.7, t=150`) | Candidate (`{d_cand.get('name', 'cavity_design')}`) |")
    print("| :--- | :---: | :---: |")
    for key, label in metrics:
        v1 = res_base.get(key)
        v2 = res_cand.get(key)
        print(f"| {label} | {v1} [E3:未検算] | {v2} [E3:未検算] |")

    for key, label in diag_keys:
        v1 = res_base.get("diagnostics", {}).get(key)
        v2 = res_cand.get("diagnostics", {}).get(key)
        print(f"| {label} | {v1} [E3:未検算] | {v2} [E3:未検算] |")


if __name__ == "__main__":
    run_selftest()
