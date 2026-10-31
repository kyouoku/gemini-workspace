#!/usr/bin/env python3
"""Inspect the potential V and solved psi0 in eat/eval.py."""
import sys
import math
from pathlib import Path

repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import candidate.cavity_design as current_design

def inspect_pot():
    cand = current_design.build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
    radii = [geom["r0_nm"]] * len(holes)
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
    for h_idx, (hx, hy) in enumerate(holes):
        hr = radii[h_idx]
        h_area = math.pi * hr * hr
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

    core_fill_vals = []
    mirror_fill_vals = []
    for ix in range(ng):
        for iy in range(ng):
            f_loc = min(0.65, fill_grid[ix][iy])
            rr = math.hypot(xs[ix], xs[iy])
            if rr <= 450.0:
                core_fill_vals.append(f_loc)
            elif mirror_inner_r <= rr <= mirror_outer_r:
                mirror_fill_vals.append(f_loc)

    mean_mirror_f = sum(mirror_fill_vals) / max(1, len(mirror_fill_vals))
    mean_core_f = sum(core_fill_vals) / max(1, len(core_fill_vals))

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

    print(f"Center (ix=12, iy=12, x=0, y=0):")
    print(f"  fill_grid: {fill_grid[12][12]:.4f}")
    print(f"  mean_core_f: {mean_core_f:.4f}")
    print(f"  mean_mirror_f: {mean_mirror_f:.4f}")
    print(f"  pot_grid[12][12]: {pot_grid[12][12]:.4f}")
    print(f"  pot_grid[11][12]: {pot_grid[11][12]:.4f}")
    print(f"  pot_grid[10][12]: {pot_grid[10][12]:.4f}")
    print(f"  pot_grid[8][12]: {pot_grid[8][12]:.4f}")

    # Effective width of psi0
    r_sq_weighted = sum(
        (xs[i]**2 + xs[j]**2) * psi0[i][j]**2
        for i in range(ng) for j in range(ng)
    ) / sum(psi0[i][j]**2 for i in range(ng) for j in range(ng))
    sigma_eff = math.sqrt(0.5 * r_sq_weighted)
    print(f"\nSolved psi0 effective Gaussian width sigma_eff: {sigma_eff:.2f} nm")

    # Let's print psi0 values along x-axis from center outward
    print("\npsi0 along x-axis (y=0):")
    for i in range(12, ng):
        print(f"  x={xs[i]:7.1f} nm: psi0={psi0[i][12]:.4f}, fill={fill_grid[i][12]:.4f}, pot={pot_grid[i][12]:.4f}")

inspect_pot()
