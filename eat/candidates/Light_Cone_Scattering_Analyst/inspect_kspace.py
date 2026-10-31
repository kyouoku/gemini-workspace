#!/usr/bin/env python3
"""Inspect k-space Fourier power distribution of eat/eval.py."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import candidate.cavity_design as current_design

K0 = 2.0 * math.pi / 440.0

def inspect_kspace():
    cand = current_design.build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    # Let's inspect k-space distribution
    from whitebox_profiler import instrumented_solve_physics
    # We can inspect at each (kx, ky) inside |k| < K0
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    # Run solver to get field_samples, field_bloch, field_defect
    # Let's see:
    res = instrumented_solve_physics(holes, radii, t_nm, a_eff)
    print("k_carrier:", res["k_carrier"])
    print("K0:", K0)

inspect_kspace()
