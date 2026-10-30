#!/usr/bin/env python3
"""Self-test script for E5 Multi-Scattering Surrogate Evaluator.

Evaluates two baseline designs:
1. Unperturbed triangular lattice (a=172.0 nm, r0=38.7 nm, t=150.0 nm).
2. Current candidate design in eat/candidate/cavity_design.py.
Outputs a Markdown comparison table and JSON diagnostics.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT = THIS_DIR.parents[1]
CAND_DIR = REPO_ROOT / "eat" / "candidate"

for p in (THIS_DIR, CAND_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import cavity_design
import evaluator_e5_multiscattering as e5_eval

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_unperturbed_triangular_baseline() -> dict[str, Any]:
    """Build unperturbed triangular lattice baseline (a=172 nm, r0=38.7 nm, t=150 nm)."""
    a_nm = 172.0
    r0_nm = 38.7
    t_nm = 150.0
    max_radius_nm = 2000.0
    n_rings = 14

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


def main() -> None:
    designs = [
        ("Baseline 1: Unperturbed Triangular (a=172, r0=38.7, t=150)", build_unperturbed_triangular_baseline()),
        ("Baseline 2: Current Candidate (cavity_design.py)", cavity_design.build_cavity()),
    ]

    rows: list[tuple[str, dict[str, Any]]] = []
    for label, d_dict in designs:
        pred = e5_eval.predict(d_dict, seed=20261030, n_mc_seeds=8, sigma_nm=3.0)
        rows.append((label, pred))

    headers = [
        "Design",
        "gate_ok",
        "N_holes",
        "w_min (nm)",
        "Q_ideal",
        "Q_robust_sigma3",
        "Q_retention",
        "Vm ((l0/n)^3)",
        "Q0/Q1",
        "d_lambda (nm)",
        "Gamma_GaN",
        "time (s)",
    ]
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join(["---"] * len(headers)) + " |")

    for label, res in rows:
        diag = res.get("diagnostics", {})
        vals = [
            label,
            str(res["gate_ok"]),
            str(diag.get("n_holes_total", "-")),
            f"{diag.get('w_min_nm', 0.0):.2f}",
            f"{res['Q_ideal']:.1f}" if res["Q_ideal"] is not None else "None",
            f"{res['Q_robust_sigma3']:.1f}" if res["Q_robust_sigma3"] is not None else "None",
            f"{res['Q_retention']:.4f}" if res["Q_retention"] is not None else "None",
            f"{res['Vm_over_lambda_n_cubed']:.4f}" if res["Vm_over_lambda_n_cubed"] is not None else "None",
            f"{res['Q0_over_Q1']:.4f}" if res["Q0_over_Q1"] is not None else "None",
            f"{res['delta_lambda_nm']:.4f}" if res["delta_lambda_nm"] is not None else "None",
            f"{res['Gamma_GaN']:.4f}" if res["Gamma_GaN"] is not None else "None",
            f"{diag.get('elapsed_sec', 0.0):.3f}",
        ]
        print("| " + " | ".join(vals) + " |")

    print("\n--- Detailed JSON Output ---")
    print(json.dumps({label: res for label, res in rows}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
