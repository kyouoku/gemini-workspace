#!/usr/bin/env python3
import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e4_gauss_bragg as e4
from bichromatic_eval_helper import make_bichromatic_cavity

def get_e4_curve(cand):
    rad_stats = e4._extract_radial_statistics(cand["holes_nm"], 39.28)
    a_outer = rad_stats["a_outer"]
    r_max = rad_stats["r_max"]
    nn_dists = rad_stats["nn_dists"]
    radii = rad_stats["radii"]
    f_bulk = rad_stats["f_bulk"]
    coords = cand["holes_nm"]
    
    a_core_list = [nn_dists[i] for i, r in enumerate(radii) if r < 2.2 * a_outer]
    a_core = sum(a_core_list) / len(a_core_list) if a_core_list else a_outer
    max_nn = max(nn_dists) if nn_dists else a_outer
    min_nn = min(nn_dists) if nn_dists else a_outer
    chirp_span = (max_nn - min_nn) / a_outer
    p_env = min(2.6, max(1.8, 2.0 + 1.8 * chirp_span)) if chirp_span > 0.03 else 2.0
    
    site_v = []
    for i, r in enumerate(radii):
        da_rel = (nn_dists[i] - a_core) / a_outer
        v_chirp = 3.6 * abs(da_rel) + 8.5 * max(0.0, -da_rel)
        v_bound = 1.8 * ((r / (0.82 * r_max)) ** 4)
        site_v.append(v_chirp + v_bound)
        
    c_kin = (a_outer * 1.48) ** 2
    n_grid = 48
    s_min = 1.15 * a_outer
    s_max = 3.50 * a_outer
    energies = []
    for g in range(n_grid + 1):
        sig = s_min + (s_max - s_min) * (g / n_grid)
        t_kin = c_kin / (sig * sig)
        num_v = sum(math.exp(-2.0 * ((math.hypot(coords[i][0], coords[i][1]) / sig) ** p_env)) * (nn_dists[i] ** 2) * site_v[i] for i in range(len(coords)))
        den_v = sum(math.exp(-2.0 * ((math.hypot(coords[i][0], coords[i][1]) / sig) ** p_env)) * (nn_dists[i] ** 2) for i in range(len(coords)))
        e_tot = t_kin + num_v / max(den_v, 1e-12)
        energies.append((g, sig, e_tot))
    best_g, best_sig, best_e = min(energies, key=lambda x: x[2])
    return a_core, best_g, best_sig, best_e, energies

c_base = make_bichromatic_cavity(A_in=0.0)
a_c, g_b, s_b, e_b, energies_b = get_e4_curve(c_base)
print(f"Base: a_core={a_c:.3f}, best_g={g_b}, best_sig={s_b:.3f}, best_e={e_b:.6f}")
print("Energies around minimum for Base:")
for g, sig, e in energies_b[g_b-2:g_b+3]:
    print(f"  g={g:2d}, sig={sig:.3f}: E={e:.6f}")
