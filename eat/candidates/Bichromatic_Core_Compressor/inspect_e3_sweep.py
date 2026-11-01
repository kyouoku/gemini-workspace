#!/usr/bin/env python3
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

def test_cand(Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout, name="test"):
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=sx_out, sigmay_out=sy_out, p_out_core=pout,
        name=name
    )
    coords = c["holes_nm"]
    nn_dists = []
    for i in range(len(coords)):
        xi, yi = coords[i]
        best1 = float("inf")
        for j in range(len(coords)):
            if i == j: continue
            d = (xi - coords[j][0])**2 + (yi - coords[j][1])**2
            if d < best1: best1 = d
        nn_dists.append(d**0.5)
    import statistics
    a_init = statistics.median(nn_dists)
    y170 = coords[170][1]
    n_flt = y170 / (a_init * e3.SQRT3_2)
    n_idx = round(n_flt)
    
    a_eff, ref_sites = e3._fit_reference_lattice(coords)
    res = e3._evaluate_physics_single(coords, [39.28]*len(coords), a_eff, ref_sites, 150.5, e3._build_light_cone_grid(e3.K0, 5))
    vm_e3 = res["Vm_over_lambda_n_cubed"]
    q_e3 = res["Q_ideal"]
    q0q1_e3 = res["Q0_over_Q1"]
    
    status = "PASS" if n_idx == 2 else "FAIL"
    print(f"{name:32s}: y170={y170:7.2f}, n_flt={n_flt:.5f} [{status}], E3_Vm={vm_e3:.4f}, E3_Q={q_e3:.1f}, E3_Q0Q1={q0q1_e3:.2f}")
    return n_idx == 2, vm_e3, q_e3, q0q1_e3

configs = [
    # Baseline
    (0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20, "baseline"),
    # Aout in [162, 166] with Ain in [5, 15]
    (5.0, 300, 240, 2.0, 165.00, 538.20, 493.40, 2.20, "Ain5_Aout165_sy240"),
    (8.0, 300, 240, 2.0, 164.00, 538.20, 493.40, 2.20, "Ain8_Aout164_sy240"),
    (10.0, 300, 240, 2.0, 163.50, 538.20, 493.40, 2.20, "Ain10_Aout163.5_sy240"),
    (12.0, 300, 240, 2.0, 163.00, 538.20, 493.40, 2.20, "Ain12_Aout163_sy240"),
    (15.0, 300, 240, 2.0, 162.00, 538.20, 493.40, 2.20, "Ain15_Aout162_sy240"),
    # Testing sx_in in [280, 320, 350]
    (10.0, 280, 240, 2.0, 163.50, 538.20, 493.40, 2.20, "Ain10_sx280_sy240"),
    (10.0, 320, 240, 2.0, 163.50, 538.20, 493.40, 2.20, "Ain10_sx320_sy240"),
    (10.0, 350, 240, 2.0, 163.50, 538.20, 493.40, 2.20, "Ain10_sx350_sy240"),
    # Testing pin in [1.9, 2.0, 2.2]
    (10.0, 300, 240, 1.9, 163.50, 538.20, 493.40, 2.20, "Ain10_pin1.9"),
    (10.0, 300, 240, 2.2, 163.50, 538.20, 493.40, 2.20, "Ain10_pin2.2"),
]

for Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout, name in configs:
    test_cand(Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout, name)
