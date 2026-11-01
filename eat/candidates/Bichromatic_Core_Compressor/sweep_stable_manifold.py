#!/usr/bin/env python3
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

R_ASPECT = 538.20 / 493.40  # 1.09080

def test_cand(Ain, sx_in, Aout, pout=2.2, pin=2.0, name="test"):
    sy_in = sx_in / R_ASPECT
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=538.20, sigmay_out=493.40, p_out_core=pout,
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
    
    # Fast surrogate (ideal only, 0 MC)
    holes_float = [(float(h[0]), float(h[1])) for h in coords]
    surr = official_eval.solve_envelope_and_physics(holes_float, [39.28]*len(coords), 150.5, a_eff)
    vm_surr = surr["vm_norm"]
    q_surr = surr["q_ideal"]
    q0q1_surr = surr["q0_over_q1"]
    
    status = "STABLE" if stable_e3 else "CLIFF_JUMP"
    cliff_margin = 413.13 - y170
    print(f"{name:30s}: y170={y170:.2f} (margin={cliff_margin:+.2f} nm) [{status}] | Vm: surr={vm_surr:.4f}, E3={vm_e3:.4f}, E4={vm_e4:.4f} | Q: surr={q_surr:.1f}, E3={q_e3:.1f} | Q0/Q1: surr={q0q1_surr:.2f}, E3={q0q1_e3:.2f}")

print("Candidate | y170 (cliff margin) | Vm: surr, E3, E4 | Q: surr, E3 | Q0/Q1: surr, E3")
print("-" * 105)
# Baseline
test_cand(0.0, 300.0, 168.50, name="baseline")

# Systematic exploration of the stable balanced manifold:
# Balancing u_in(338 nm) with slight reduction of Aout
configs = [
    (3.0, 260.0, 167.50, 2.2, 2.0, "Ain3_sx260_Aout167.5"),
    (5.0, 260.0, 166.50, 2.2, 2.0, "Ain5_sx260_Aout166.5"),
    (7.0, 260.0, 165.50, 2.2, 2.0, "Ain7_sx260_Aout165.5"),
    (10.0, 260.0, 164.00, 2.2, 2.0, "Ain10_sx260_Aout164.0"),
    (12.0, 260.0, 163.00, 2.2, 2.0, "Ain12_sx260_Aout163.0"),
    (15.0, 260.0, 161.50, 2.2, 2.0, "Ain15_sx260_Aout161.5"),
    
    (3.0, 280.0, 167.00, 2.2, 2.0, "Ain3_sx280_Aout167.0"),
    (5.0, 280.0, 165.50, 2.2, 2.0, "Ain5_sx280_Aout165.5"),
    (7.0, 280.0, 164.00, 2.2, 2.0, "Ain7_sx280_Aout164.0"),
    (10.0, 280.0, 162.00, 2.2, 2.0, "Ain10_sx280_Aout162.0"),
    
    (3.0, 300.0, 166.50, 2.2, 2.0, "Ain3_sx300_Aout166.5"),
    (5.0, 300.0, 165.00, 2.2, 2.0, "Ain5_sx300_Aout165.0"),
    (7.0, 300.0, 163.50, 2.2, 2.0, "Ain7_sx300_Aout163.5"),
]

for Ain, sx, Aout, pout, pin, name in configs:
    test_cand(Ain, sx, Aout, pout, pin, name)
