#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import check_gates, _fit_reference_lattice_vec

cand = make_cavity(A=189.0, p=1.55)
_, _, meta = check_gates(cand)
coords = meta["coords"]
nn_dists = meta["nn_dists"]
a_ref, ref_sites = _fit_reference_lattice_vec(coords, nn_dists)

disp_vec = coords - ref_sites
r_ref = np.hypot(ref_sites[:, 0], ref_sites[:, 1])
valid_r = r_ref > 1.0
dr_rad = np.zeros(len(coords), dtype=np.float64)
dr_rad[valid_r] = (disp_vec[valid_r, 0] * ref_sites[valid_r, 0] + disp_vec[valid_r, 1] * ref_sites[valid_r, 1]) / r_ref[valid_r]

sorted_idx = np.argsort(dr_rad)[::-1]
print(f"Top 15 holes with highest dr_rad (nominal max={np.max(dr_rad):.2f} nm):")
for idx in sorted_idx[:15]:
    print(f"Hole {idx:3d}: r_ref={r_ref[idx]:6.1f} nm, x={coords[idx,0]:7.2f}, y={coords[idx,1]:7.2f}, dr_rad={dr_rad[idx]:6.2f} nm")
