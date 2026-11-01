#!/usr/bin/env python3
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e4_gauss_bragg as e4
from bichromatic_eval_helper import make_bichromatic_cavity

c_base = make_bichromatic_cavity(A_in=0.0)
c_ain5 = make_bichromatic_cavity(A_in=5.0, sigmax_in=260.0, sigmay_in=260.0/1.0908, A_out_core=166.50)

r_base = e4.predict(c_base)
r_ain5 = e4.predict(c_ain5)

print("Base E4:", r_base)
print("Ain5 E4:", r_ain5)
