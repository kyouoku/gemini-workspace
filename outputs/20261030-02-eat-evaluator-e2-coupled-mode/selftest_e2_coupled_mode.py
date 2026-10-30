#!/usr/bin/env python3
"""Self-test script for System E2 Coupled-Mode / Tight-Binding Evaluator.

Evaluates two baseline designs:
1. Unperturbed triangular lattice (a=172 nm, r0=38.7 nm, t=150 nm)
2. Current candidate design in `eat/candidate/cavity_design.py`
Outputs a formatted Markdown comparison table.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path
from typing import Any

# Ensure local directory and eat/candidate are importable
THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[1]
sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(REPO_ROOT / "eat" / "candidate"))

import evaluator_e2_coupled_mode as e2


def build_unperturbed_triangular_baseline() -> dict[str, Any]:
    """Builds an unperturbed triangular lattice baseline (a=172 nm, r0=38.7 nm, t=150 nm)."""
    a_nm = 172.0
    r0_nm = 38.7
    t_nm = 150.0
    max_radius_nm = 2000.0
    sqrt3_2 = math.sqrt(3.0) / 2.0

    holes: list[tuple[float, float]] = []
    n_rings = 13
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x = a_nm * (m + 0.5 * n)
            y = a_nm * (sqrt3_2 * n)
            if math.hypot(x, y) <= max_radius_nm:
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "unperturbed_triangular_a172_r38p7_t150",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def load_current_candidate() -> dict[str, Any]:
    import cavity_design

    return cavity_design.build_cavity()


def format_val(val: Any, fmt: str = ".4f") -> str:
    if val is None:
        return "None"
    if isinstance(val, bool):
        return str(val)
    if isinstance(val, (int, float)):
        return format(val, fmt)
    return str(val)


def main() -> None:
    designs = [
        ("Baseline 1: Unperturbed Lattice (a=172, r0=38.7, t=150)", build_unperturbed_triangular_baseline()),
        ("Baseline 2: Current Candidate (cavity_design.py)", load_current_candidate()),
    ]

    results: list[tuple[str, dict[str, Any], float]] = []
    for label, d_dict in designs:
        t0 = time.perf_counter()
        res = e2.predict(d_dict, seed=1042, n_mc_seeds=8, sigma_nm=3.0)
        elapsed = time.perf_counter() - t0
        results.append((label, res, elapsed))

    print("# Self-Test Results: E2 Coupled-Mode / Tight-Binding Evaluator\n")
    print("| Metric | Baseline 1: Unperturbed (a=172nm) | Baseline 2: Current (`cavity_design.py`) |")
    print("| :--- | :---: | :---: |")

    r1, t1 = results[0][1], results[0][2]
    r2, t2 = results[1][1], results[1][2]

    rows = [
        ("gate_ok", format_val(r1["gate_ok"]), format_val(r2["gate_ok"])),
        ("N_holes", str(r1["diagnostics"].get("n_holes")), str(r2["diagnostics"].get("n_holes"))),
        ("min_wall_nm", format_val(r1["diagnostics"].get("min_wall_nm"), ".2f"), format_val(r2["diagnostics"].get("min_wall_nm"), ".2f")),
        ("Q_ideal", format_val(r1["Q_ideal"], ".1f"), format_val(r2["Q_ideal"], ".1f")),
        ("Q_robust_sigma3", format_val(r1["Q_robust_sigma3"], ".1f"), format_val(r2["Q_robust_sigma3"], ".1f")),
        ("Q_retention", format_val(r1["Q_retention"], ".4f"), format_val(r2["Q_retention"], ".4f")),
        ("Vm_over_lambda_n_cubed", format_val(r1["Vm_over_lambda_n_cubed"], ".4f"), format_val(r2["Vm_over_lambda_n_cubed"], ".4f")),
        ("Q0_over_Q1", format_val(r1["Q0_over_Q1"], ".2f"), format_val(r2["Q0_over_Q1"], ".2f")),
        ("delta_lambda_nm", format_val(r1["delta_lambda_nm"], ".4f"), format_val(r2["delta_lambda_nm"], ".4f")),
        ("Gamma_GaN", format_val(r1["Gamma_GaN"], ".4f"), format_val(r2["Gamma_GaN"], ".4f")),
        ("lambda0_est_nm (diag)", format_val(r1["diagnostics"].get("lambda0_est_nm"), ".2f"), format_val(r2["diagnostics"].get("lambda0_est_nm"), ".2f")),
        ("participation_ratio (diag)", format_val(r1["diagnostics"].get("participation_ratio"), ".2f"), format_val(r2["diagnostics"].get("participation_ratio"), ".2f")),
        ("localization_length_nm (diag)", format_val(r1["diagnostics"].get("localization_length_nm"), ".1f"), format_val(r2["diagnostics"].get("localization_length_nm"), ".1f")),
        ("eval_time_sec", f"{t1:.3f}", f"{t2:.3f}"),
    ]

    for name, v1, v2 in rows:
        print(f"| `{name}` | {v1} | {v2} |")


if __name__ == "__main__":
    main()
