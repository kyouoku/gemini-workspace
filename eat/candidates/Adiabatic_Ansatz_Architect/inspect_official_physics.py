#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import candidate.cavity_design as current_best

cand = current_best.build_cavity()
holes = cand["holes_nm"]
r0 = cand["hole_radius_nm"]
t_nm = cand["slab_thickness_nm"]
a_eff = 189.83458

# Let's inspect solve_envelope_and_physics step by step
ng = 25
half_span = 2200.0
dx = (2.0 * half_span) / (ng - 1)
xs = [-half_span + i * dx for i in range(ng)]
cell_area = dx * dx
slab_factor = 1.0 - 0.0008 * ((t_nm - 150.0) ** 2)

sigma_p = max(120.0, 0.85 * a_eff)
inv_2sig2 = 1.0 / (2.0 * sigma_p * sigma_p)
norm_gauss = 1.0 / (2.0 * math.pi * sigma_p * sigma_p)

fill_grid = [[0.0] * ng for _ in range(ng)]
for hx, hy in holes:
    h_area = math.pi * r0 * r0
    cutoff = 3.0 * sigma_p
    ix_min = max(0, int((hx - cutoff + half_span) / dx))
    ix_max = min(ng - 1, int((hx + cutoff + half_span) / dx) + 1)
    iy_min = max(0, int((hy - cutoff + half_span) / dx))
    iy_max = min(ng - 1, int((hy + cutoff + half_span) / dx) + 1)
    for ix in range(ix_min, ix_max + 1):
        ddx = xs[ix] - hx
        for iy in range(iy_min, iy_max + 1):
            ddy = xs[iy] - hy
            r2 = ddx * ddx + ddy * ddy
            if r2 <= cutoff * cutoff:
                w = math.exp(-r2 * inv_2sig2) * norm_gauss
                fill_grid[ix][iy] += h_area * w

max_grad_f = 0.0
max_lap_f = 0.0
max_scatter = 0.0

for i in range(1, ng - 1):
    for j in range(1, ng - 1):
        grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
        lap_f = abs(
            fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]
        ) / (dx * dx)
        scatter_defect = 22.0 * grad_f + 9500.0 * lap_f
        max_grad_f = max(max_grad_f, grad_f)
        max_lap_f = max(max_lap_f, lap_f)
        max_scatter = max(max_scatter, scatter_defect)

print(f"dx = {dx:.2f} nm")
print(f"max_grad_f = {max_grad_f:.6e}")
print(f"max_lap_f = {max_lap_f:.6e}")
print(f"max_scatter_defect = {max_scatter:.6f}")

# Let's inspect the light cone power breakdown
res = official_eval.solve_envelope_and_physics(holes, [r0] * len(holes), t_nm, a_eff)
print("solve_envelope_and_physics result:")
for k, v in res.items():
    print(f"  {k}: {v}")
