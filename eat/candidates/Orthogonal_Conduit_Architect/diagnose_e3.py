#!/usr/bin/env python3
"""Diagnostic script for E3 reference lattice fitting and du0 values."""
import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.evaluator_e3_perturbation as e3
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

cand0 = build_orthogonal_cavity(A_out_y=0.0)
cand1 = build_orthogonal_cavity(A_out_y=-10.0)

holes0 = [(h[0], h[1]) for h in cand0["holes_nm"]]
holes1 = [(h[0], h[1]) for h in cand1["holes_nm"]]

a_eff0, ref0 = e3._fit_reference_lattice(holes0)
a_eff1, ref1 = e3._fit_reference_lattice(holes1)

print(f"A_y = 0.0:   a_eff = {a_eff0:.4f}")
print(f"A_y = -10.0: a_eff = {a_eff1:.4f}")

# Check which holes have large (x - x0) or (y - y0)
max_dr0 = 0.0
max_dr1 = 0.0
bad_holes1 = []
for i in range(len(holes1)):
    x1, y1 = holes1[i]
    rx1, ry1 = ref1[i]
    dr1 = math.hypot(x1 - rx1, y1 - ry1)
    
    x0, y0 = holes0[i]
    rx0, ry0 = ref0[i]
    dr0 = math.hypot(x0 - rx0, y0 - ry0)
    
    if dr1 > 100.0:
        bad_holes1.append((i, x1, y1, rx1, ry1, dr1, dr0))

print(f"Number of holes with dr > 100 nm for A_y=-10: {len(bad_holes1)}")
for b in bad_holes1[:10]:
    print(f"Hole {b[0]}: pos=({b[1]:.1f}, {b[2]:.1f}), ref=({b[3]:.1f}, {b[4]:.1f}), dr1={b[5]:.1f}, dr0={b[6]:.1f}")
