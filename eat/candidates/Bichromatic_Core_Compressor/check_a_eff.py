#!/usr/bin/env python3
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

c_base = make_bichromatic_cavity(A_in=0.0, name="baseline")
c_add1 = make_bichromatic_cavity(A_in=1.0, name="add1")
c_add01 = make_bichromatic_cavity(A_in=0.1, name="add01")
c_sub1 = make_bichromatic_cavity(A_in=-1.0, name="sub1")

for c, name in [(c_base, "base"), (c_add01, "add01"), (c_add1, "add1"), (c_sub1, "sub1")]:
    _, _, meta = e3.check_gates(c)
    a_eff, ref_sites = e3._fit_reference_lattice(meta["coords"])
    res = e3._evaluate_physics_single(meta["coords"], meta["radii"], a_eff, ref_sites, meta["t_nm"], e3._build_light_cone_grid(e3.K0, 5))
    print(f"{name:8s}: a_eff={a_eff:.5f}, w0={res.get('w0', 0):.2f}, Vm={res['Vm_over_lambda_n_cubed']:.4f}")
