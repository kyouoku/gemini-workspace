#!/usr/bin/env python3
"""Seed Candidate Geometry for GaN 440nm Uniform-Hole Micro-Oscillator (`eat/candidate/cavity_design.py`).

Naive starting point: unoptimized uniform hexagonal lattice with a crude central missing-hole defect (L1-like).
Suffers from abrupt termination at the cavity core (strong k-space light-cone scattering -> low Q_ideal).
EAT Agent Teams should evolve the hole-position envelope (e.g., smooth Moire / bichromatic / Gaussian / topological
phase-space confinement & noise-aware spacing optimization) while strictly respecting uniform r0 >= 30 nm and w_min >= 40 nm!
"""
from __future__ import annotations

import math
from typing import Any


def build_cavity() -> dict[str, Any]:
    a_nm = 175.0           # Nominal lattice constant [nm]
    r0_nm = 42.0           # Uniform hole radius [nm] (2*r0 = 84 nm >= 60 nm; wall = 175 - 84 = 91 nm >= 40 nm)
    t_nm = 150.0           # GaN slab thickness [nm] (within [140, 160] nm)
    max_radius_nm = 2000.0 # Outer hole-center cutoff [nm] (outer edge = 2042 nm <= 2500 nm)

    holes: list[tuple[float, float]] = []
    n_rings = 12
    sqrt3_2 = math.sqrt(3.0) / 2.0

    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            # Omit central origin hole (naive abrupt point defect!)
            if m == 0 and n == 0:
                continue
            x = a_nm * (m + 0.5 * n)
            y = a_nm * (sqrt3_2 * n)
            r = math.hypot(x, y)
            if r <= max_radius_nm:
                holes.append((round(x, 4), round(y, 4)))

    return {
        "name": "naive_hexagonal_L1_seed",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }
