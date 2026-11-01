#!/usr/bin/env python3
import statistics
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import evaluators.evaluator_e3_perturbation as e3
from bichromatic_eval_helper import make_bichromatic_cavity

def get_mn(cand):
    coords = cand["holes_nm"]
    n = len(coords)
    nn_dists = []
    for i in range(n):
        xi, yi = coords[i]
        best1 = float("inf")
        for j in range(n):
            if i == j: continue
            d = (xi - coords[j][0])**2 + (yi - coords[j][1])**2
            if d < best1: best1 = d
        nn_dists.append(d**0.5)
    a_init = statistics.median(nn_dists)
    mn_pairs = []
    flt_pairs = []
    for x, y in coords:
        n_flt = y / (a_init * e3.SQRT3_2)
        n_idx = round(n_flt)
        m_flt = (x / a_init) - 0.5 * n_idx
        m_idx = round(m_flt)
        mn_pairs.append((m_idx, n_idx))
        flt_pairs.append((m_flt, n_flt))
    return a_init, mn_pairs, flt_pairs

c_base = make_bichromatic_cavity(A_in=0.0)
c_add1 = make_bichromatic_cavity(A_in=1.0)
a_base, mn_base, flt_base = get_mn(c_base)
a_add1, mn_add1, flt_add1 = get_mn(c_add1)

print(f"a_init base={a_base:.5f}, add1={a_add1:.5f}")
diffs = []
for i in range(len(mn_base)):
    if mn_base[i] != mn_add1[i]:
        diffs.append((i, mn_base[i], mn_add1[i], flt_base[i], flt_add1[i], c_base["holes_nm"][i]))

print(f"Found {len(diffs)} holes with jumped (m, n) indices:")
for i, mb, ma, fb, fa, (x, y) in diffs:
    print(f"  hole {i:3d}: (x={x:7.1f}, y={y:7.1f}): base={mb} (flt={fb[0]:.4f}, {fb[1]:.4f}) -> add1={ma} (flt={fa[0]:.4f}, {fa[1]:.4f})")
