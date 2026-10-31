#!/usr/bin/env python3
"""Detailed Fourier decomposition of Bloch and defect fields in eat/eval.py."""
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

def analyze():
    cand = current_design.build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
    t_nm = geom["t_nm"]
    a_eff = geom["a_eff_nm"]

    from whitebox_profiler import instrumented_solve_physics
    res = instrumented_solve_physics(holes, radii, t_nm, a_eff)

    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx
    k_carrier = res["k_carrier"]

    print(f"a_eff: {a_eff:.3f} nm")
    print(f"k_carrier: {k_carrier:.6f} nm^-1")
    print(f"dx: {dx:.4f} nm")
    k_s = 2.0 * math.pi / dx
    k_nyq = k_s / 2.0
    print(f"k_s: {k_s:.6f} nm^-1")
    print(f"k_nyq: {k_nyq:.6f} nm^-1")
    print(f"k_carrier vs k_nyq: k_carrier > k_nyq? {k_carrier > k_nyq}")
    k_alias = k_s - k_carrier
    print(f"k_alias: {k_alias:.6f} nm^-1")
    print(f"K0 (light cone radius): {K0:.6f} nm^-1")
    print(f"k_alias - K0: {k_alias - K0:.6f} nm^-1")

    # Let's inspect each of the 3 cos terms in c3 separately!
    # c3 = (term1 + term2 + term3) / sqrt(3)
    s3_2 = math.sqrt(3.0) / 2.0

    # Let's see the leaky power of:
    # 1. psi0 alone (DC envelope)
    # 2. psi0 * term1
    # 3. psi0 * term2
    # 4. psi0 * term3
    # 5. psi0 * (term1 + term2 + term3)/sqrt(3)
    # 6. psi0 * scatter_defect
    # across k-grid:
    nk = 13
    dk = (2.0 * K0) / (nk - 1)

    # Let's get psi0 and scatter_defect from instrumented_solve_physics
    # We can reconstruct them easily
    # Let's do a sweep over different lattice constants a_eff and different envelopes!
    print("\n--- Sweeping a_eff in [170, 210] to see how k_carrier and k_alias behave ---")
    for test_a in [175.0, 180.0, 181.45, 185.0, 190.0, 195.34, 197.0, 200.0]:
        kc = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, test_a)))))
        ka = k_s - kc
        print(f"a={test_a:6.2f} nm: kc={kc:.6f}, ka={ka:.6f}, ka-K0={ka-K0:+.6f}")

analyze()
