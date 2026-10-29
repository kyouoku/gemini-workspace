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
for _ in range(45):
    h0 = apply_h(psi0)
    nxt = [[c_shift * psi0[i][j] - h0[i][j] for j in range(ng)] for i in range(ng)]
    for k in range(ng):
        nxt[0][k] = nxt[ng - 1][k] = nxt[k][0] = nxt[k][ng - 1] = 0.0
    psi0 = normalize(nxt)

K0 = 2.0 * math.pi / 440.0
k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff)))))
s3_2 = math.sqrt(3.0) / 2.0

field_samples = [[0.0] * ng for _ in range(ng)]
total_bloch_norm = 0.0
for i in range(1, ng - 1):
    for j in range(1, ng - 1):
        grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
        lap_f = abs(fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]) / (dx * dx)
        scatter_defect = 22.0 * grad_f + 9500.0 * lap_f
        c3 = (math.cos(k_carrier * xs[i]) + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j])) + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))) / math.sqrt(3.0)
        val = psi0[i][j] * (c3 + scatter_defect)
        field_samples[i][j] = val
        total_bloch_norm += val * val * cell_area

nk = 13
dk = (2.0 * K0) / (nk - 1)
leaky_list = []
for ikx in range(nk):
    kx = -K0 + ikx * dk
    for iky in range(nk):
        ky = -K0 + iky * dk
        k_mag = math.hypot(kx, ky)
        if k_mag >= K0:
            continue
        re_ft = 0.0
        im_ft = 0.0
        for i in range(1, ng - 1):
            xi = xs[i]
            for j in range(1, ng - 1):
                fval = field_samples[i][j]
                if abs(fval) < 1e-7:
                    continue
                phase = kx * xi + ky * xs[j]
                re_ft += fval * math.cos(phase)
                im_ft += fval * math.sin(phase)
        p_k = (re_ft * re_ft + im_ft * im_ft) * (cell_area * cell_area)
        leaky_list.append((p_k, k_mag, kx, ky))

leaky_list.sort(key=lambda x: x[0], reverse=True)
print(f"Top 10 leaky points (K0 = {K0:.5f}):")
for p, km, kx, ky in leaky_list[:10]:
    print(f"  p_k={p:.4e} | k_mag={km:.5f} ({km/K0*100:.1f}% K0) | kx={kx:.5f}, ky={ky:.5f}")
