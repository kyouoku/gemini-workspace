#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_super_gaussian(a_nm=197.0, r0_nm=38.7, t_nm=150.0, A_nm=200.0, sigma_d_nm=655.0, p_power=2.30):
    def builder():
        holes = []
        n_rings = 12
        max_radius_nm = 2000.0
        for m in range(-n_rings, n_rings + 1):
            for n in range(-n_rings, n_rings + 1):
                x0 = a_nm * (m + 0.5 * n)
                y0 = a_nm * (SQRT3_2 * n)
                r0 = math.hypot(x0, y0)
                if r0 > max_radius_nm:
                    continue
                if r0 > 1e-4:
                    ur = A_nm * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                    x = x0 + ur * (x0 / r0)
                    y = y0 + ur * (y0 / r0)
                else:
                    x, y = x0, y0
                holes.append((round(x, 4), round(y, 4)))
        return {
            "name": f"sg_A{A_nm}_sig{sigma_d_nm}_p{p_power}",
            "slab_thickness_nm": t_nm,
            "hole_radius_nm": r0_nm,
            "holes_nm": holes,
        }
    return builder

if __name__ == "__main__":
    sig = 380.0
    A_val = 45.0
    print(f"\n--- Testing sigma_d = {sig}, A = {A_val} ---")
    fn = make_super_gaussian(sigma_d_nm=sig, A_nm=A_val, p_power=2.0)
    test_design(fn, f"sg_sig{sig}_A{A_val}")
