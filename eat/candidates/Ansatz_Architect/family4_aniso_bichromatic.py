#!/usr/bin/env python3
"""Family 4: Combined Anisotropic Bichromatic Core Ansatz.
Combines an elliptical inner confining core (sigma_1x ~ 360 nm, sigma_1y ~ 260 nm)
with a circular outer quartic super-Gaussian barrier (sigma_2 ~ 650 nm, p2 ~ 3.5).
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_aniso_bichromatic_cavity(
    a_nm=197.0,
    r0_nm=38.7,
    t_nm=150.0,
    A1_nm=45.0,
    sigma1x_nm=360.0,
    sigma1y_nm=260.0,
    p1=2.0,
    A2_nm=140.0,
    sigma2_nm=650.0,
    p2=3.5,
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
                # Elliptical coordinate for inner core
                s1 = math.hypot(x0 / sigma1x_nm, y0 / sigma1y_nm)
                u1 = A1_nm * s1 * math.exp(-(s1 ** p1))
                # Circular coordinate for outer matching barrier
                s2 = r0 / sigma2_nm
                u2 = A2_nm * s2 * math.exp(-(s2 ** p2))
                
                ur = u1 + u2
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
                
            holes.append((round(x, 4), round(y, 4)))
            
    return {
        "name": f"aniso_bichromatic_A1_{A1_nm}_s1x_{sigma1x_nm}_s1y_{sigma1y_nm}_A2_{A2_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

if __name__ == "__main__":
    def cand():
        return build_aniso_bichromatic_cavity(
            a_nm=197.0,
            r0_nm=38.7,
            A1_nm=45.0,
            sigma1x_nm=360.0,
            sigma1y_nm=260.0,
            p1=2.0,
            A2_nm=140.0,
            sigma2_nm=650.0,
            p2=3.5,
        )
    test_design(cand, "aniso_bichromatic_test1")
