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

max_hole_center_r = max((math.hypot(hx, hy) for hx, hy in holes), default=1800.0)
mirror_inner_r = min(800.0, 0.42 * max_hole_center_r)
mirror_outer_r = max(mirror_inner_r + 250.0, max_hole_center_r - 1.15 * a_eff)
mirror_fill_vals = [fill_grid[ix][iy] for ix in range(ng) for iy in range(ng) if mirror_inner_r <= math.hypot(xs[ix], xs[iy]) <= mirror_outer_r]
mean_mirror_f = sum(mirror_fill_vals) / len(mirror_fill_vals)

pot_grid = [[32.0 * (min(0.65, fill_grid[ix][iy]) - mean_mirror_f) if math.hypot(xs[ix], xs[iy]) <= mirror_outer_r else 2.5 + 0.004 * (math.hypot(xs[ix], xs[iy]) - mirror_outer_r) for iy in range(ng)] for ix in range(ng)]
alpha_kin = 0.16 * (dx / 180.0) ** 2

def apply_h(vec):
    out = [[0.0] * ng for _ in range(ng)]
    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            lap = vec[i + 1][j] + vec[i - 1][j] + vec[i][j + 1] + vec[i][j - 1] - 4.0 * vec[i][j]
            out[i][j] = -alpha_kin * lap + pot_grid[i][j] * vec[i][j]
    return out

def normalize(vec):
    s = math.sqrt(sum(vec[i][j] ** 2 for i in range(ng) for j in range(ng))) or 1.0
    return [[vec[i][j] / s for j in range(ng)] for i in range(ng)]

c_shift = 8.0
psi0 = normalize([[math.exp(-(xs[i] ** 2 + xs[j] ** 2) / (2.0 * 520.0**2)) for j in range(ng)] for i in range(ng)])
for it in range(45):
    h0 = apply_h(psi0)
    nxt = [[c_shift * psi0[i][j] - h0[i][j] for j in range(ng)] for i in range(ng)]
    for k in range(ng):
        nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
    psi0 = normalize(nxt)

# Print a cross section along y=0 (j=12)
center_j = ng // 2
print("Radial profile of psi0 along x (y=0):")
for i in range(ng):
    print(f"x={xs[i]:6.1f} | psi0={psi0[i][center_j]:.5f} | pot={pot_grid[i][center_j]:.3f} | fill={fill_grid[i][center_j]:.4f}")
