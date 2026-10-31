#!/usr/bin/env python3
"""Family 3: Bichromatic / Dual-Scale Modulated Core Ansatz.
Combines a steepened inner Gaussian well (sigma1 ~ 300 nm) to compress V_m
with a smooth outer quartic super-Gaussian barrier (sigma2 ~ 650 nm) for high Q_ideal.
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_bichromatic_cavity(
    a_nm=197.0,
    r0_nm=38.7,
    t_nm=150.0,
    A1_nm=60.0,
    sigma1_nm=300.0,
    p1=2.0,
    A2_nm=120.0,
    sigma2_nm=650.0,
    p2=4.0,
):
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
                u1 = A1_nm * (r0 / sigma1_nm) * math.exp(-((r0 / sigma1_nm) ** p1))
                u2 = A2_nm * (r0 / sigma2_nm) * math.exp(-((r0 / sigma2_nm) ** p2))
                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
                
            holes.append((round(x, 4), round(y, 4)))
            
    return {
        "name": f"bichromatic_A1_{A1_nm}_s1_{sigma1_nm}_A2_{A2_nm}_s2_{sigma2_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

if __name__ == "__main__":
    def cand():
        return build_bichromatic_cavity(
            a_nm=197.0,
            r0_nm=38.7,
            A1_nm=50.0,
            sigma1_nm=300.0,
            p1=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2=3.5,
        )
    test_design(cand, "bichromatic_test1")
