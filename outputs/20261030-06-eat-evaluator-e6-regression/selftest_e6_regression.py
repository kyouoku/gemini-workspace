#!/usr/bin/env python3
"""Self-test script for E6 Ridge Regression Surrogate Evaluator.

Evaluates two baseline geometries:
1. Unperturbed triangular lattice (a=172 nm, r0=38.7 nm, t=150 nm)
2. Current candidate design in `eat/candidate/cavity_design.py`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(THIS_DIR))

import evaluator_e6_regression as e6  # type: ignore

SQRT3_2 = math.sqrt(3.0) / 2.0


def build_unperturbed_triangular_baseline() -> dict[str, Any]:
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
            r = math.hypot(x, y)
            if r <= max_radius_nm:
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "unperturbed_triangular_a172_r38p7_t150",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }


def load_current_candidate() -> dict[str, Any]:
    repo_root = THIS_DIR.parents[1]
    cand_dir = repo_root / "eat" / "candidate"
    if not cand_dir.is_dir():
        cand_dir = Path.cwd() / "eat" / "candidate"
    sys.path.insert(0, str(cand_dir))
    import cavity_design  # type: ignore

    return cavity_design.build_cavity()


def run_selftest() -> dict[str, Any]:
    designs = {
        "baseline_1_unperturbed_triangular": build_unperturbed_triangular_baseline(),
        "baseline_2_current_candidate": load_current_candidate(),
    }

    report: dict[str, Any] = {}
    for label, d in designs.items():
        features = e6.extract_features(d)
        prediction = e6.predict(d)
        report[label] = {
            "design_name": d.get("name", label),
            "features": features,
            "prediction": prediction,
        }
    return report


if __name__ == "__main__":
    results = run_selftest()
    print(json.dumps(results, indent=2, ensure_ascii=False))
