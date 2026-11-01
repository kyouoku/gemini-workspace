#!/usr/bin/env python3
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

c_base = make_bichromatic_cavity(A_in=0.0)
c_add1 = make_bichromatic_cavity(A_in=1.0)

a_base, ref_base = e3._fit_reference_lattice(c_base["holes_nm"])
a_add1, ref_add1 = e3._fit_reference_lattice(c_add1["holes_nm"])

print(f"a_eff base={a_base:.5f}, add1={a_add1:.5f}")
diffs = []
for i in range(len(ref_base)):
    dx = abs(ref_base[i][0] - ref_add1[i][0])
    dy = abs(ref_base[i][1] - ref_add1[i][1])
    if dx > 10.0 or dy > 10.0:
        diffs.append((i, ref_base[i], ref_add1[i], c_base["holes_nm"][i], c_add1["holes_nm"][i]))

print(f"Found {len(diffs)} holes with jumped reference sites:")
for i, rb, ra, cb, ca in diffs:
    print(f"  hole {i:3d}: ref_base={rb} -> ref_add1={ra}, pos_base={cb} -> pos_add1={ca}")
