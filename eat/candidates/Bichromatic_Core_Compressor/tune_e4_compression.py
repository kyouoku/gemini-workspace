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

def test_e4_profile(Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout, name):
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=sx_out, sigmay_out=sy_out, p_out_core=pout,
        name=name
    )
    res = e4.predict(c)
    diag = res["diagnostics"]
    print(f"{name:32s}: g_best={diag.get('sigma_env_nm'):.2f} nm, Vm_e4={res['Vm_over_lambda_n_cubed']:.4f}, Q_e4={res['Q_ideal']:.1f}")
    return res

print("Base:")
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20, "baseline")

# Test varying pout (outer super-gaussian exponent)
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.22, "pout=2.22")
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.24, "pout=2.24")
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.18, "pout=2.18")

# Test varying outer core waists sx_out, sy_out
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 530.00, 485.90, 2.20, "sx530_sy486")
test_e4_profile(0.0, 300, 275, 2.0, 168.50, 545.00, 499.60, 2.20, "sx545_sy500")

# Test combinations of inner Ain with varying pout
test_e4_profile(5.0, 280, 256.7, 2.0, 166.50, 538.20, 493.40, 2.22, "Ain5_sx280_pout2.22")
test_e4_profile(5.0, 280, 256.7, 2.0, 166.50, 538.20, 493.40, 2.24, "Ain5_sx280_pout2.24")
test_e4_profile(5.0, 280, 256.7, 2.2, 166.50, 538.20, 493.40, 2.22, "Ain5_pin2.2_pout2.22")
test_e4_profile(8.0, 280, 256.7, 2.2, 165.00, 538.20, 493.40, 2.22, "Ain8_pin2.2_pout2.22")
test_e4_profile(10.0, 280, 256.7, 2.2, 164.00, 538.20, 493.40, 2.22, "Ain10_pin2.2_pout2.22")
