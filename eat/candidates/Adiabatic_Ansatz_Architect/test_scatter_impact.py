#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import candidate.cavity_design as current_best

cand = current_best.build_cavity()
holes = cand["holes_nm"]
r0 = cand["hole_radius_nm"]
t_nm = cand["slab_thickness_nm"]
a_eff = 189.83458

ng = 25
half_span = 2200.0
dx = (2.0 * half_span) / (ng - 1)
xs = [-half_span + i * dx for i in range(ng)]
cell_area = dx * dx
slab_factor = 1.0 - 0.0008 * ((t_nm - 150.0) ** 2)
K0 = 2.0 * math.pi / 440.0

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
mirror_fill_vals = []
for ix in range(ng):
    for iy in range(ng):
        f_loc = min(0.65, fill_grid[ix][iy])
        rr = math.hypot(xs[ix], xs[iy])
        if mirror_inner_r <= rr <= mirror_outer_r:
            mirror_fill_vals.append(f_loc)
mean_mirror_f = sum(mirror_fill_vals) / max(1, len(mirror_fill_vals))
mirror_gap_strength = math.exp(-((mean_mirror_f - 0.285) / 0.12) ** 2) * (1.0 if mean_mirror_f > 0.10 else 0.15)

pot_grid = [[0.0] * ng for _ in range(ng)]
for ix in range(ng):
    for iy in range(ng):
        f_loc = min(0.65, fill_grid[ix][iy])
        rr = math.hypot(xs[ix], xs[iy])
        if rr <= mirror_outer_r:
            well = 32.0 * (f_loc - mean_mirror_f)
        else:
            well = 2.5 + 0.004 * (rr - mirror_outer_r)
        pot_grid[ix][iy] = well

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

k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * max(145.0, min(200.0, a_eff)))))
s3_2 = math.sqrt(3.0) / 2.0

for mode_scatter in ["with_scatter", "no_scatter"]:
    field_samples = [[0.0] * ng for _ in range(ng)]
    total_bloch_norm = 0.0
    for i in range(1, ng - 1):
        for j in range(1, ng - 1):
            grad_f = math.hypot(fill_grid[i + 1][j] - fill_grid[i - 1][j], fill_grid[i][j + 1] - fill_grid[i][j - 1]) / (2.0 * dx)
            lap_f = abs(
                fill_grid[i + 1][j] + fill_grid[i - 1][j] + fill_grid[i][j + 1] + fill_grid[i][j - 1] - 4.0 * fill_grid[i][j]
            ) / (dx * dx)
            scatter_defect = 22.0 * grad_f + 9500.0 * lap_f if mode_scatter == "with_scatter" else 0.0
            c3 = (
                math.cos(k_carrier * xs[i])
                + math.cos(k_carrier * (-0.5 * xs[i] + s3_2 * xs[j]))
                + math.cos(k_carrier * (-0.5 * xs[i] - s3_2 * xs[j]))
            ) / math.sqrt(3.0)
            val = psi0[i][j] * (c3 + scatter_defect)
            field_samples[i][j] = val
            total_bloch_norm += val * val * cell_area

    nk = 13
    dk = (2.0 * K0) / (nk - 1)
    leaky_power = 0.0
    for ikx in range(nk):
        kx = -K0 + ikx * dk
        for iky in range(nk):
            ky = -K0 + iky * dk
            k_mag = math.hypot(kx, ky)
            if k_mag >= K0:
                continue
            cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0) ** 2))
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
            leaky_power += p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi) ** 2)

    rad_fraction = leaky_power / max(1e-12, total_bloch_norm)
    q_rad = min(3.2e5, (2.2 * slab_factor * mirror_gap_strength) / max(8.0e-6, rad_fraction))
    print(f"[{mode_scatter}] rad_fraction={rad_fraction:.6f}, q_rad={q_rad:.2f}")
