import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
from candidate.cavity_design import build_cavity

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
r0 = geom["r0_nm"]
t_nm = geom["t_nm"]
a_eff = geom["a_eff_nm"]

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

max_grad = 0.0
max_lap = 0.0
for i in range(1, ng - 1):
    for j in range(1, ng - 1):
        grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
        lap_f = abs(fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]) / (dx * dx)
        max_grad = max(max_grad, grad_f)
        max_lap = max(max_lap, lap_f)

print(f"max grad_f: {max_grad:.6e}, 22*grad_f: {22.0*max_grad:.6f}")
print(f"max lap_f: {max_lap:.6e}, 9500*lap_f: {9500.0*max_lap:.6f}")
