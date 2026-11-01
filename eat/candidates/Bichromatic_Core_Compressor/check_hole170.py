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

def get_a_init(cand):
    coords = cand["holes_nm"]
    n = len(coords)
    nn_dists = []
    for i in range(n):
        xi, yi = coords[i]
        best1 = float("inf")
        for j in range(n):
            if i == j: continue
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < best1: best1 = d
        nn_dists.append(best1)
    return statistics.median(nn_dists)

c_base = make_bichromatic_cavity(A_in=0.0)
c_add1 = make_bichromatic_cavity(A_in=1.0)
a_init_base = get_a_init(c_base)
a_init_add1 = get_a_init(c_add1)

y170_base = c_base["holes_nm"][170][1]
y170_add1 = c_add1["holes_nm"][170][1]

n_flt_base = y170_base / (a_init_base * e3.SQRT3_2)
n_flt_add1 = y170_add1 / (a_init_add1 * e3.SQRT3_2)

print(f"Base: a_init={a_init_base:.6f}, y170={y170_base:.4f}, n_flt={n_flt_base:.6f}, round={round(n_flt_base)}")
print(f"Add1: a_init={a_init_add1:.6f}, y170={y170_add1:.4f}, n_flt={n_flt_add1:.6f}, round={round(n_flt_add1)}")
