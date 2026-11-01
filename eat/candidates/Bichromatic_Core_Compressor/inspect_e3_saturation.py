#!/usr/bin/env python3
"""Diagnostic script to inspect E3 arg values and determine exact saturation threshold."""
import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

def inspect_e3(cand):
    ok, violations, meta = e3.check_gates(cand)
    coords = meta["coords"]
    radii = meta["radii"]
    t_nm = meta["t_nm"]
    a_eff, ref_sites = e3._fit_reference_lattice(coords)
    lc_grid = e3._build_light_cone_grid(e3.K0, n_rings=5)
    
    # Calculate physics
    res = e3._evaluate_physics_single(coords, radii, a_eff, ref_sites, t_nm, lc_grid)
    return res

test_cases = [
    ("baseline (Ain=0, Aout=168.5)", 0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_Ain1 (Ain=1, Aout=168.5)", 1.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_Ain3 (Ain=3, Aout=168.5)", 3.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_Ain5 (Ain=5, Aout=168.5)", 5.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_Ain7 (Ain=7, Aout=168.5)", 7.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_Ain10 (Ain=10, Aout=168.5)", 10.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("part_Ain5_Aout163.5", 5.0, 300, 275, 2.0, 163.50, 538.20, 493.40, 2.20),
    ("part_Ain8_Aout160.5", 8.0, 300, 275, 2.0, 160.50, 538.20, 493.40, 2.20),
    ("part_Ain10_Aout158.5", 10.0, 300, 275, 2.0, 158.50, 538.20, 493.40, 2.20),
    ("part_Ain12_Aout156.5", 12.0, 300, 275, 2.0, 156.50, 538.20, 493.40, 2.20),
    ("part_Ain15_Aout153.5", 15.0, 300, 275, 2.0, 153.50, 538.20, 493.40, 2.20),
]

print("Case Name | E3 Vm | E3 Q_ideal | E3 Q0/Q1")
print("-" * 50)
for name, Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout in test_cases:
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=sx_out, sigmay_out=sy_out, p_out_core=pout,
        name=name
    )
    res = inspect_e3(c)
    print(f"{name:32s} | Vm={res['Vm_over_lambda_n_cubed']:.4f} | Q={res['Q_ideal']:.1f} | Q0/Q1={res['Q0_over_Q1']:.3f}")
