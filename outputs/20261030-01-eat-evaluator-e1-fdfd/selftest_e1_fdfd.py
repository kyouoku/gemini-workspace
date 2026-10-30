#!/usr/bin/env python3
"""Self-test script for E1 2D FDFD Surrogate Evaluator.

Evaluates two baseline geometries:
1. Unperturbed uniform triangular lattice (a=172 nm, r0=38.7 nm, t=150 nm)
2. Current candidate design from `eat/candidate/cavity_design.py`
Outputs a formatted Markdown comparison table.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[1]
sys.path.insert(0, str(THIS_DIR))
sys.path.insert(0, str(REPO_ROOT / "eat" / "candidate"))

import evaluator_e1_fdfd as e1_eval  # type: ignore


def build_unperturbed_triangular_baseline() -> dict[str, Any]:
    """Build unperturbed triangular lattice baseline (a=172 nm, r0=38.7 nm, t=150 nm)."""
    a_nm = 172.0
    r0_nm = 38.7
    t_nm = 150.0
    max_radius_nm = 2000.0
    sqrt3_2 = math.sqrt(3.0) / 2.0

    holes: list[tuple[float, float]] = []
    n_rings = 14
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x = a_nm * (m + 0.5 * n)
            y = a_nm * (sqrt3_2 * n)
            if math.hypot(x, y) <= max_radius_nm:
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "unperturbed_triangular_a172_r38.7_t150",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def load_candidate_design() -> dict[str, Any]:
    """Load current design from eat/candidate/cavity_design.py."""
    import cavity_design  # type: ignore

    return cavity_design.build_cavity()


def fmt_val(val: Any, fmt_str: str = ".4f") -> str:
    if val is None:
        return "None"
    if isinstance(val, bool):
        return str(val)
    if isinstance(val, (int, float)):
        return format(val, fmt_str)
    return str(val)


def main() -> None:
    baseline_design = build_unperturbed_triangular_baseline()
    cand_design = load_candidate_design()

    res_base = e1_eval.predict(baseline_design)
    res_cand = e1_eval.predict(cand_design)

    rows = [
        ("design_name", baseline_design.get("name"), cand_design.get("name"), "s"),
        ("gate_ok", res_base["gate_ok"], res_cand["gate_ok"], "s"),
        ("num_holes", res_base["diagnostics"].get("num_holes"), res_cand["diagnostics"].get("num_holes"), "d"),
        ("min_wall_nm", res_base["diagnostics"].get("min_wall_nm"), res_cand["diagnostics"].get("min_wall_nm"), ".2f"),
        ("Q_ideal", res_base["Q_ideal"], res_cand["Q_ideal"], ".1f"),
        ("Q_robust_sigma3", res_base["Q_robust_sigma3"], res_cand["Q_robust_sigma3"], ".1f"),
        ("Q_retention", res_base["Q_retention"], res_cand["Q_retention"], ".4f"),
        ("Vm_over_lambda_n_cubed", res_base["Vm_over_lambda_n_cubed"], res_cand["Vm_over_lambda_n_cubed"], ".4f"),
        ("Q0_over_Q1", res_base["Q0_over_Q1"], res_cand["Q0_over_Q1"], ".3f"),
        ("delta_lambda_nm", res_base["delta_lambda_nm"], res_cand["delta_lambda_nm"], ".4f"),
        ("Gamma_GaN", res_base["Gamma_GaN"], res_cand["Gamma_GaN"], ".4f"),
        ("elapsed_sec", res_base["diagnostics"].get("elapsed_sec"), res_cand["diagnostics"].get("elapsed_sec"), ".3f"),
    ]

    print("| Metric | Unperturbed Triangular (a=172, r0=38.7, t=150) | Current Candidate (`cavity_design.py`) |")
    print("| :--- | :---: | :---: |")
    for label, v_base, v_cand, f_spec in rows:
        s_base = fmt_val(v_base, f_spec) if f_spec != "s" else str(v_base)
        s_cand = fmt_val(v_cand, f_spec) if f_spec != "s" else str(v_cand)
        print(f"| `{label}` | {s_base} | {s_cand} |")


if __name__ == "__main__":
    main()
