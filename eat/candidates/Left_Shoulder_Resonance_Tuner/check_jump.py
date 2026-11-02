import math
import sys
from pathlib import Path
import numpy as np

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.evaluators.v3.surrogate_v3 import check_gates, _fit_reference_lattice_vec
from sweep import make_cavity

def check_jump():
    cand1 = make_cavity(A=182.03, p=1.521, sigma_d=502.0)
    cand2 = make_cavity(A=182.04, p=1.521, sigma_d=502.0)
    
    _, _, meta1 = check_gates(cand1)
    _, _, meta2 = check_gates(cand2)
    
    rng = np.random.default_rng(20261102)
    for s_idx in range(5):
        p1 = meta1["coords"] + rng.normal(0.0, 3.0, size=meta1["coords"].shape)
        p2 = meta2["coords"] + rng.normal(0.0, 3.0, size=meta2["coords"].shape)
        if s_idx == 4:
            # Check reference lattice fitting
            diff1 = p1[:, None, :] - p1[None, :, :]
            dist1 = np.hypot(diff1[:, :, 0], diff1[:, :, 1])
            np.fill_diagonal(dist1, np.inf)
            nn1 = np.min(dist1, axis=1)

            diff2 = p2[:, None, :] - p2[None, :, :]
            dist2 = np.hypot(diff2[:, :, 0], diff2[:, :, 1])
            np.fill_diagonal(dist2, np.inf)
            nn2 = np.min(dist2, axis=1)

            a_ref1, sites1 = _fit_reference_lattice_vec(p1, nn1)
            a_ref2, sites2 = _fit_reference_lattice_vec(p2, nn2)
            
            site_diff = np.hypot(sites1[:, 0] - sites2[:, 0], sites1[:, 1] - sites2[:, 1])
            jump_idx = np.where(site_diff > 10.0)[0]
            print(f"Jump indices in Seed 4 between A=182.03 and A=182.04: {jump_idx}")
            for idx in jump_idx:
                print(f"Hole {idx}: site1={sites1[idx]}, site2={sites2[idx]}, diff={site_diff[idx]:.2f}")
                r_all1 = np.hypot(p1[:, 0], p1[:, 1])
                outer_mask1 = r_all1 > 0.68 * np.max(r_all1)
                a_init1 = float(np.median(nn1[outer_mask1]))
                n_flt1 = p1[idx, 1] / (a_init1 * math.sqrt(3)/2)
                m_flt1 = (p1[idx, 0] / a_init1) - 0.5 * np.round(n_flt1)
                
                r_all2 = np.hypot(p2[:, 0], p2[:, 1])
                outer_mask2 = r_all2 > 0.68 * np.max(r_all2)
                a_init2 = float(np.median(nn2[outer_mask2]))
                n_flt2 = p2[idx, 1] / (a_init2 * math.sqrt(3)/2)
                m_flt2 = (p2[idx, 0] / a_init2) - 0.5 * np.round(n_flt2)
                print(f"  A=182.03: n_flt={n_flt1:.6f}, round(n)={np.round(n_flt1)}, m_flt={m_flt1:.6f}, round(m)={np.round(m_flt1)}")
                print(f"  A=182.04: n_flt={n_flt2:.6f}, round(n)={np.round(n_flt2)}, m_flt={m_flt2:.6f}, round(m)={np.round(m_flt2)}")

check_jump()
