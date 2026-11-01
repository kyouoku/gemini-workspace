#!/usr/bin/env python3
"""Test resonant aspect ratio bichromatic core configurations."""
import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
import evaluators.evaluator_e1_fdfd as e1
import evaluators.evaluator_e4_gauss_bragg as e4
from bichromatic_eval_helper import make_bichromatic_cavity

R_ASPECT = 538.20 / 493.40  # 1.09080

def test_fast(Ain, sx_in, Aout, pout=2.2, pin=2.0, name="test"):
    sy_in = sx_in / R_ASPECT
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=538.20, sigmay_out=493.40, p_out_core=pout,
        name=name
    )
    # Check E3
    a_eff, ref = e3._fit_reference_lattice(c["holes_nm"])
    y170 = c["holes_nm"][170][1]
    ref170_y = ref[170][1]
    stable_e3 = abs(ref170_y - 336.48) < 1.0
    
    res_e3 = e3._evaluate_physics_single(c["holes_nm"], [39.28]*len(c["holes_nm"]), a_eff, ref, 150.5, e3._build_light_cone_grid(e3.K0, 5))
    vm_e3 = res_e3["Vm_over_lambda_n_cubed"]
    q_e3 = res_e3["Q_ideal"]
    q0q1_e3 = res_e3["Q0_over_Q1"]
    
    # Check E4
    res_e4 = e4.predict(c)
    vm_e4 = res_e4.get("Vm_lambda_n3") or res_e4.get("Vm") or res_e4.get("vm_norm", 0.0)
    q_e4 = res_e4.get("Q_ideal", 0.0)
    q0q1_e4 = res_e4.get("Q0_over_Q1", 0.0)
    
    status = "STABLE" if stable_e3 else "CLIFF_JUMP"
    print(f"{name:32s}: y170={y170:.2f} [{status}], E3_Vm={vm_e3:.4f}, E4_Vm={vm_e4:.4f}, E3_Q={q_e3:.1f}, E3_Q0Q1={q0q1_e3:.2f}")
    return stable_e3, vm_e3, vm_e4, q_e3, q0q1_e3

print(f"Resonant Aspect Ratio R = {R_ASPECT:.5f}")
configs = [
    # Baseline
    (0.0, 300.0, 168.50, 2.2, 2.0, "baseline"),
    # Small Ain with slightly adjusted Aout
    (2.0, 300.0, 167.50, 2.2, 2.0, "Ain2_Aout167.5"),
    (3.0, 300.0, 167.00, 2.2, 2.0, "Ain3_Aout167.0"),
    (4.0, 300.0, 166.50, 2.2, 2.0, "Ain4_Aout166.5"),
    (5.0, 300.0, 166.00, 2.2, 2.0, "Ain5_Aout166.0"),
    (6.0, 300.0, 165.50, 2.2, 2.0, "Ain6_Aout165.5"),
    (8.0, 300.0, 164.50, 2.2, 2.0, "Ain8_Aout164.5"),
    (10.0, 300.0, 163.50, 2.2, 2.0, "Ain10_Aout163.5"),
    # Testing different inner scale sx_in = 260, 280, 320, 350
    (5.0, 260.0, 166.00, 2.2, 2.0, "Ain5_sx260_Aout166"),
    (5.0, 280.0, 166.00, 2.2, 2.0, "Ain5_sx280_Aout166"),
    (5.0, 320.0, 166.00, 2.2, 2.0, "Ain5_sx320_Aout166"),
    (5.0, 350.0, 166.00, 2.2, 2.0, "Ain5_sx350_Aout166"),
    # Testing p_in = 1.8, 2.0, 2.2
    (5.0, 300.0, 166.00, 2.2, 1.8, "Ain5_pin1.8_Aout166"),
    (5.0, 300.0, 166.00, 2.2, 2.2, "Ain5_pin2.2_Aout166"),
]

for Ain, sx, Aout, pout, pin, name in configs:
    test_fast(Ain, sx, Aout, pout, pin, name)
