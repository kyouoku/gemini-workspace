#!/usr/bin/env python3
"""Map 2D k-space power inside the light cone."""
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

def map_kspace():
    cand = current_design.build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx

    from whitebox_profiler import instrumented_solve_physics
    res = instrumented_solve_physics(holes, radii, t_nm, a_eff)
    k_carrier = res["k_carrier"]
    s3_2 = math.sqrt(3.0) / 2.0

    # Let's inspect where leaky power is concentrated
    # Run the exact FT loop and record P(kx, ky)
    nk = 13
    dk = (2.0 * K0) / (nk - 1)

    points_tot = []
    points_bloch = []
    points_defect = []

    # Get fill_grid and psi0 from solver
    # We can run instrumented_solve_physics with extra returns or re-run here
    # Let's do it cleanly by extracting from solver
    pass

if __name__ == "__main__":
    pass
