#!/usr/bin/env python3
"""Family 1: Anisotropic/Elliptical Gaussian & Super-Gaussian Envelopes.
Decouples transverse (y) and longitudinal (x) confinement to compress mode area
while keeping gentle longitudinal transitions for light-cone suppression.
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_anisotropic_cavity(
    a_nm=197.0,
    r0_nm=38.7,
    t_nm=150.0,
    A_nm=160.0,
    sigma_x_nm=550.0,
    sigma_y_nm=300.0,
    p_power=2.2,
    aniso_disp_ratio=1.0,  # ratio of Uy / Ux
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
                # Elliptical normalized radius
                s = math.hypot(x0 / sigma_x_nm, y0 / sigma_y_nm)
                # Envelope displacement magnitude
                u_mag = A_nm * s * math.exp(-(s ** p_power))
                # Direction vector: radial or scaled by anisotropy
                # Pure radial unit vector
                ux = u_mag * (x0 / r0)
                uy = u_mag * (y0 / r0) * aniso_disp_ratio
                x = x0 + ux
                y = y0 + uy
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
            
    return {
        "name": f"aniso_sx{sigma_x_nm}_sy{sigma_y_nm}_A{A_nm}_p{p_power}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

if __name__ == "__main__":
    def cand():
        return build_anisotropic_cavity(
            a_nm=197.0,
            r0_nm=38.7,
            A_nm=160.0,
            sigma_x_nm=520.0,
            sigma_y_nm=280.0,
            p_power=2.2,
            aniso_disp_ratio=1.0
        )
    test_design(cand, "aniso_test1")
