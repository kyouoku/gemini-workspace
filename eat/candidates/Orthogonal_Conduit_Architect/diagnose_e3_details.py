#!/usr/bin/env python3
import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.evaluator_e3_perturbation as e3
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

cand0 = build_orthogonal_cavity(A_out_y=0.0)
holes0 = [(h[0], h[1]) for h in cand0["holes_nm"]]

# How does _fit_reference_lattice compute a_init?
n = len(holes0)
nn_dists0 = []
for i in range(n):
    xi, yi = holes0[i]
    best1 = float("inf")
    for j in range(n):
        if i == j: continue
        d = math.hypot(xi - holes0[j][0], yi - holes0[j][1])
        if d < best1: best1 = d
    nn_dists0.append(best1)

import statistics
a_init0 = statistics.median(nn_dists0)
print(f"a_init0 = {a_init0:.4f}")

# For hole 170:
x, y = holes0[170]
n_flt = y / (a_init0 * math.sqrt(3)/2)
n_idx = round(n_flt)
m_flt = (x / a_init0) - 0.5 * n_idx
m_idx = round(m_flt)
print(f"Hole 170 (A_y=0): pos=({x:.2f}, {y:.2f}), n_flt={n_flt:.5f}, n_idx={n_idx}, m_flt={m_flt:.5f}, m_idx={m_idx}")

# For A_y = -10:
cand1 = build_orthogonal_cavity(A_out_y=-10.0)
holes1 = [(h[0], h[1]) for h in cand1["holes_nm"]]
nn_dists1 = []
for i in range(n):
    xi, yi = holes1[i]
    best1 = float("inf")
    for j in range(n):
        if i == j: continue
        d = math.hypot(xi - holes1[j][0], yi - holes1[j][1])
        if d < best1: best1 = d
    nn_dists1.append(best1)
a_init1 = statistics.median(nn_dists1)
print(f"a_init1 = {a_init1:.4f}")

x1, y1 = holes1[170]
n_flt1 = y1 / (a_init1 * math.sqrt(3)/2)
n_idx1 = round(n_flt1)
m_flt1 = (x1 / a_init1) - 0.5 * n_idx1
m_idx1 = round(m_flt1)
print(f"Hole 170 (A_y=-10): pos=({x1:.2f}, {y1:.2f}), n_flt={n_flt1:.5f}, n_idx={n_idx1}, m_flt={m_flt1:.5f}, m_idx={m_idx1}")
