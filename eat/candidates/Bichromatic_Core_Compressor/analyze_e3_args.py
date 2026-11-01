#!/usr/bin/env python3
"""Check which hole exceeds saturation threshold in E3 for baseline and add_Ain1."""
import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

def analyze_holes(cand, name):
    ok, violations, meta = e3.check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff, ref_sites = e3._fit_reference_lattice(coords)
    
    # Run E3 internal step up to hole_du0
    r0_mean = sum(radii) / len(radii)
    cell_area = (e3.SQRT3 / 2.0) * (a_eff ** 2)
    f_fill = min(0.75, math.pi * (r0_mean ** 2) / cell_area)
    xi_pol = 2.0 * e3.EPS_AIR / (e3.EPS_GAN + e3.EPS_AIR)
    
    # compute mean_rad_disp
    disp_r_weighted = 0.0
    r_weight_sum = 0.0
    for (x, y), (x0, y0) in zip(coords, ref_sites):
        r0 = math.hypot(x0, y0)
        if r0 > 0.5 * a_eff:
            dx = x - x0
            dy = y - y0
            dr_rad = (dx * x0 + dy * y0) / r0
            w = math.exp(-((r0 / (3.0 * a_eff)) ** 2))
            disp_r_weighted += abs(dr_rad) * w
            r_weight_sum += w
    mean_rad_disp = disp_r_weighted / r_weight_sum if r_weight_sum > 0 else 0.0
    confine_ratio = min(0.35, mean_rad_disp / a_eff)
    w0 = a_eff * (2.60 - 3.20 * confine_ratio)
    w0 = max(1.35 * a_eff, min(3.20 * a_eff, w0))
    
    # check each hole's arg
    args = []
    for i, ((x, y), (x0, y0), r_i) in enumerate(zip(coords, ref_sites, radii)):
        dx = x - x0
        dy = y - y0
        dr_size = r_i - r0_mean
        r2 = x0 * x0 + y0 * y0
        u2 = r2 / (w0 * w0)
        i0 = math.exp(-u2)
        grad_i0_x = -(2.0 * x0 / (w0 * w0)) * i0
        grad_i0_y = -(2.0 * y0 / (w0 * w0)) * i0
        du0_shift = -math.pi * (r_i ** 2) * (dx * grad_i0_x + dy * grad_i0_y)
        du0_rad = -2.0 * math.pi * r_i * dr_size * i0
        du0 = e3.DELTA_EPS * xi_pol * (du0_shift + du0_rad)
        e_cell0 = cell_area * ((1.0 - f_fill) * e3.EPS_GAN + f_fill * e3.EPS_AIR * xi_pol) * i0
        arg = (0.65 * du0 * cell_area) / max(e_cell0, 1e-12)
        args.append((arg, i, (x0, y0), math.hypot(x0, y0), du0))
    
    args_sorted = sorted(args, key=lambda item: item[0], reverse=True)
    print(f"\n--- {name} (w0={w0:.2f}, mean_disp={mean_rad_disp:.2f}) ---")
    print("Top 5 max arg (positive):")
    for arg, i, (x0, y0), r0, du0 in args_sorted[:5]:
        print(f"  hole {i:3d}: r0={r0:6.1f} nm, arg={arg:8.4f}, du0={du0:10.2f}")
    print("Top 5 min arg (most negative):")
    for arg, i, (x0, y0), r0, du0 in args_sorted[-5:]:
        print(f"  hole {i:3d}: r0={r0:6.1f} nm, arg={arg:8.4f}, du0={du0:10.2f}")

c_base = make_bichromatic_cavity(A_in=0.0, name="baseline")
c_add1 = make_bichromatic_cavity(A_in=1.0, name="add1")
analyze_holes(c_base, "Baseline (Ain=0, Aout=168.50)")
analyze_holes(c_add1, "Add Ain=1.0 (Aout=168.50)")
