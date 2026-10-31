#!/usr/bin/env python3
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import candidate.cavity_design as current_best
import evaluators.evaluator_e1_fdfd as e1

cand = current_best.build_cavity()
holes = cand["holes_nm"]
r0 = cand["hole_radius_nm"]
t_nm = cand["slab_thickness_nm"]

parsed_holes = [(float(x), float(y), r0) for x, y in holes]
neff_slab, teff = e1.solve_te0_effective_index(t_nm, e1.N_GAN, e1.N_AIR)

eps_grid, gan_frac_grid, n_grid, coords_1d = e1.build_2d_eps_grid(
    holes=parsed_holes,
    n_eff_slab=neff_slab,
    n_eff_hole=1.0,
    delta_nm=e1.GRID_DELTA_NM,
    half_extent_nm=e1.GRID_HALF_EXTENT_NM,
)

eig0, e0, eig1, e1_field, n_iters = e1.solve_fdfd_eigenmodes(
    eps_grid=eps_grid,
    n_grid=n_grid,
    coords_1d=coords_1d,
    delta_nm=e1.GRID_DELTA_NM,
)

odd_x = sum(abs(e1_field[iy * n_grid + ix] + e1_field[iy * n_grid + (n_grid - 1 - ix)]) for iy in range(n_grid) for ix in range(n_grid))
even_x = sum(abs(e1_field[iy * n_grid + ix] - e1_field[iy * n_grid + (n_grid - 1 - ix)]) for iy in range(n_grid) for ix in range(n_grid))
odd_y = sum(abs(e1_field[iy * n_grid + ix] + e1_field[(n_grid - 1 - iy) * n_grid + ix]) for iy in range(n_grid) for ix in range(n_grid))
even_y = sum(abs(e1_field[iy * n_grid + ix] - e1_field[(n_grid - 1 - iy) * n_grid + ix]) for iy in range(n_grid) for ix in range(n_grid))

norm_total = sum(abs(x) for x in e1_field)
print(f"e1 symmetry: odd_x_err/norm={odd_x/norm_total:.4f}, even_x_err/norm={even_x/norm_total:.4f}")
print(f"e1 symmetry: odd_y_err/norm={odd_y/norm_total:.4f}, even_y_err/norm={even_y/norm_total:.4f}")
