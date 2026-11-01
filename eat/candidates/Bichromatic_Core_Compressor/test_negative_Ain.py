#!/usr/bin/env python3
"""Test negative A_inner (inward core well / central compaction)."""
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import eval as official_eval
import evaluators.evaluator_e3_perturbation as e3
import evaluators.evaluator_e4_gauss_bragg as e4
from bichromatic_eval_helper import make_bichromatic_cavity

R_ASPECT = 538.20 / 493.40

def test_neg(Ain, sx, Aout=168.50, pin=2.0, name="test"):
    sy = sx / R_ASPECT
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx, sigmay_in=sy, p_in=pin,
        A_out_core=Aout, sigmax_out=538.20, sigmay_out=493.40, p_out_core=2.20,
        name=name
    )
    coords = c["holes_nm"]
    y170 = coords[170][1]
    
    # E3
    a_eff, ref = e3._fit_reference_lattice(coords)
    stable_e3 = abs(ref[170][1] - 336.48) < 1.0
    res_e3 = e3._evaluate_physics_single(coords, [39.28]*len(coords), a_eff, ref, 150.5, e3._build_light_cone_grid(e3.K0, 5))
    vm_e3 = res_e3["Vm_over_lambda_n_cubed"]
    q_e3 = res_e3["Q_ideal"]
    q0q1_e3 = res_e3["Q0_over_Q1"]
    
    # E4
    res_e4 = e4.predict(c)
    vm_e4 = res_e4.get("Vm_over_lambda_n_cubed", 0.0)
    q_e4 = res_e4.get("Q_ideal", 0.0)
    q0q1_e4 = res_e4.get("Q0_over_Q1", 0.0)
    
    # Fast surrogate
    holes_float = [(float(h[0]), float(h[1])) for h in coords]
    surr = official_eval.solve_envelope_and_physics(holes_float, [39.28]*len(coords), 150.5, a_eff)
    vm_surr = surr["vm_norm"]
    q_surr = surr["q_ideal"]
    q0q1_surr = surr["q0_over_q1"]
    
    cliff_margin = 413.13 - y170
    status = "STABLE" if stable_e3 else "CLIFF"
    print(f"{name:32s}: y170={y170:.2f} (margin={cliff_margin:+.2f} nm) [{status}] | Vm: surr={vm_surr:.4f}, E3={vm_e3:.4f}, E4={vm_e4:.4f} | Q: surr={q_surr:.1f}, E3={q_e3:.1f} | Q0/Q1: surr={q0q1_surr:.2f}, E3={q0q1_e3:.2f}")

print("Candidate | y170 (cliff margin) | Vm: surr, E3, E4 | Q: surr, E3 | Q0/Q1: surr, E3")
print("-" * 105)
test_neg(0.0, 300.0, 168.50, name="baseline")

# Negative Ain tests
for Ain in [-1.0, -2.0, -3.0, -5.0, -7.0, -10.0, -15.0, -20.0]:
    test_neg(Ain, 300.0, 168.50, name=f"neg_Ain{abs(Ain)}_sx300")

for Ain in [-2.0, -5.0, -10.0]:
    test_neg(Ain, 260.0, 168.50, name=f"neg_Ain{abs(Ain)}_sx260")
    test_neg(Ain, 350.0, 168.50, name=f"neg_Ain{abs(Ain)}_sx350")
