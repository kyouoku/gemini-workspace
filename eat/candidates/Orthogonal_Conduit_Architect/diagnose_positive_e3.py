#!/usr/bin/env python3
import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.evaluator_e3_perturbation as e3
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

cand5 = build_orthogonal_cavity(A_out_y=5.0)
cand10 = build_orthogonal_cavity(A_out_y=10.0)

holes5 = [(h[0], h[1]) for h in cand5["holes_nm"]]
holes10 = [(h[0], h[1]) for h in cand10["holes_nm"]]

a_eff5, ref5 = e3._fit_reference_lattice(holes5)
a_eff10, ref10 = e3._fit_reference_lattice(holes10)

print(f"A_y = +5.0:  a_eff = {a_eff5:.4f}")
print(f"A_y = +10.0: a_eff = {a_eff10:.4f}")

for i in range(len(holes10)):
    x1, y1 = holes10[i]
    rx1, ry1 = ref10[i]
    dr1 = math.hypot(x1 - rx1, y1 - ry1)
    if dr1 > 100.0:
        print(f"Hole {i}: pos=({x1:.1f}, {y1:.1f}), ref=({rx1:.1f}, {ry1:.1f}), dr={dr1:.1f}")
