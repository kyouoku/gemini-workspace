#!/usr/bin/env python3
"""Family 2: Multi-zone Heterostructure Pitch & Radial Chirping.
Zone 1: Confining core (r <= R1): uniform expansion delta_a
Zone 2: Matching barrier (R1 < r <= R2): adiabatic cosine impedance taper
Zone 3: Outer Bragg mirror (R2 < r <= R3): gentle taper to 0
"""
import sys
import math
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from candidates.Ansatz_Architect.bench import test_design

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_multizone_cavity(
    a_nm=197.0,
    r0_nm=38.7,
    t_nm=150.0,
    delta_a_nm=8.0,      # Core pitch expansion: a_core = a_nm + delta_a_nm
    R1_nm=250.0,         # Core boundary
    R2_nm=650.0,         # Barrier matching boundary
    R3_nm=1600.0,        # Outer return boundary
):
    holes = []
    n_rings = 12
    max_radius_nm = 2000.0
    
    delta = delta_a_nm / a_nm
    u_R1 = delta * R1_nm
    u_R2 = u_R1 + 0.5 * delta * (R2_nm - R1_nm)
    
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            
            if r0 < 1e-4:
                x, y = x0, y0
            else:
                if r0 <= R1_nm:
                    ur = delta * r0
                elif r0 <= R2_nm:
                    theta = math.pi * (r0 - R1_nm) / (R2_nm - R1_nm)
                    ur = u_R1 + 0.5 * delta * ((r0 - R1_nm) + (R2_nm - R1_nm) / math.pi * math.sin(theta))
                elif r0 <= R3_nm:
                    # Gentle return to 0 across the outer Bragg mirror
                    theta_out = math.pi * (r0 - R2_nm) / (R3_nm - R2_nm)
                    ur = u_R2 * 0.5 * (1.0 + math.cos(theta_out))
                else:
                    ur = 0.0
                    
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
                
            holes.append((round(x, 4), round(y, 4)))
            
    return {
        "name": f"multizone_da{delta_a_nm}_R1_{R1_nm}_R2_{R2_nm}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

if __name__ == "__main__":
    def cand():
        return build_multizone_cavity(
            a_nm=197.0,
            r0_nm=38.7,
            delta_a_nm=9.0,
            R1_nm=260.0,
            R2_nm=650.0,
            R3_nm=1600.0,
        )
    test_design(cand, "multizone_test1")
