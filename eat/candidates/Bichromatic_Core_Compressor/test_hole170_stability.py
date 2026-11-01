#!/usr/bin/env python3
import statistics
import math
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
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < best1: best1 = d
        nn_dists.append(best1)
    a_init = statistics.median(nn_dists)
    y170 = coords[170][1]
    n_flt = y170 / (a_init * e3.SQRT3_2)
    n_idx = round(n_flt)
    
    # E3 physics
    a_eff, ref_sites = e3._fit_reference_lattice(coords)
    res = e3._evaluate_physics_single(coords, [39.28]*len(coords), a_eff, ref_sites, 150.5, e3._build_light_cone_grid(e3.K0, 5))
    vm_e3 = res["Vm_over_lambda_n_cubed"]
    q_e3 = res["Q_ideal"]
    q0q1_e3 = res["Q0_over_Q1"]
    
    status = "STABLE" if n_idx == 2 else "CLIFF_JUMP!"
    print(f"{name:35s}: y170={y170:7.2f}, n_flt={n_flt:.5f} [{status}], E3_Vm={vm_e3:.4f}, E3_Q={q_e3:.1f}, E3_Q0Q1={q0q1_e3:.2f}")
    return n_idx == 2, vm_e3

print("Testing stability conditions for Hole 170:")
# Baseline
test_cand(0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20, "baseline")

# Strategy A: Tighter sy_in (200 nm, 220 nm) with p_in=2.5 or 3.0 (decays before y=338 nm)
test_cand(10.0, 300, 200, 2.5, 168.50, 538.20, 493.40, 2.20, "Ain10_sy200_pin2.5")
test_cand(15.0, 300, 200, 2.5, 168.50, 538.20, 493.40, 2.20, "Ain15_sy200_pin2.5")
test_cand(20.0, 300, 200, 2.5, 168.50, 538.20, 493.40, 2.20, "Ain20_sy200_pin2.5")
test_cand(25.0, 300, 200, 2.5, 168.50, 538.20, 493.40, 2.20, "Ain25_sy200_pin2.5")
test_cand(30.0, 300, 200, 2.5, 168.50, 538.20, 493.40, 2.20, "Ain30_sy200_pin2.5")

# Strategy B: Tighter sy_in with pin=2.8
test_cand(15.0, 300, 210, 2.8, 168.50, 538.20, 493.40, 2.20, "Ain15_sy210_pin2.8")
test_cand(25.0, 300, 210, 2.8, 168.50, 538.20, 493.40, 2.20, "Ain25_sy210_pin2.8")
test_cand(35.0, 300, 210, 2.8, 168.50, 538.20, 493.40, 2.20, "Ain35_sy210_pin2.8")

# Strategy C: Partitioned with tighter sy_in
test_cand(15.0, 300, 220, 2.2, 160.00, 538.20, 493.40, 2.20, "part_Ain15_Aout160_sy220")
test_cand(20.0, 300, 220, 2.2, 158.00, 538.20, 493.40, 2.20, "part_Ain20_Aout158_sy220")
test_cand(25.0, 300, 220, 2.2, 155.00, 538.20, 493.40, 2.20, "part_Ain25_Aout155_sy220")
