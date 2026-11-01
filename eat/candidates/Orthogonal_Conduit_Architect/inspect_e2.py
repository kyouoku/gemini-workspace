#!/usr/bin/env python3
import math
import sys
from pathlib import Path
repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import evaluators.evaluator_e2_coupled_mode as e2
from candidates.Orthogonal_Conduit_Architect.sweep_a_out_y import build_orthogonal_cavity

cand = build_orthogonal_cavity(A_out_y=0.0)
coords = [(h[0], h[1]) for h in cand["holes_nm"]]
radii = [cand["hole_radius_nm"]] * len(coords)
t_nm = cand["slab_thickness_nm"]

tb = e2._build_tb_and_solve(coords, radii, t_nm)
w0 = tb["w0"]
w1 = tb["w1"]
psi0 = tb["psi0"]
psi1 = tb["psi1"]
print(f"w0 = {w0:.6e}, w1 = {w1:.6e}, dw_rel = {abs(w1 - w0)/abs(w0):.6e}")

# What is the symmetry of psi0 and psi1?
# Let's compute x-parity and y-parity of psi0 and psi1
p0_x = sum(psi0[i] * coords[i][0] for i in range(len(coords))) / math.sqrt(sum(p**2 for p in psi0))
p0_y = sum(psi0[i] * coords[i][1] for i in range(len(coords))) / math.sqrt(sum(p**2 for p in psi0))
p1_x = sum(psi1[i] * coords[i][0] for i in range(len(coords))) / math.sqrt(sum(p**2 for p in psi1))
p1_y = sum(psi1[i] * coords[i][1] for i in range(len(coords))) / math.sqrt(sum(p**2 for p in psi1))

print(f"psi0 dipole moment: x={p0_x:.4f}, y={p0_y:.4f}")
print(f"psi1 dipole moment: x={p1_x:.4f}, y={p1_y:.4f}")

# And let's check light-cone leakage:
eta0 = e2._compute_lightcone_leakage(coords, psi0, tb["a_avg"], tb["k_m_vecs"])
eta1 = e2._compute_lightcone_leakage(coords, psi1, tb["a_avg"], tb["k_m_vecs"])
print(f"eta0 = {eta0:.6e}, eta1 = {eta1:.6e}")
q0_rad = e2.Q_SCALE_RAD / eta0
q1_rad = e2.Q_SCALE_RAD / eta1
print(f"q0_rad = {q0_rad:.2f}, q1_rad = {q1_rad:.2f}")
print(f"q0/q1 raw = {q0_rad / q1_rad:.4f}")
