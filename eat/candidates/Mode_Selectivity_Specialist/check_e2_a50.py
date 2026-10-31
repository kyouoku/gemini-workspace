import math
import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

from test_a1 import make_test_cavity
import evaluator_e2_coupled_mode as e2

cand = make_test_cavity(A1=50.0)
coords = [(float(x), float(y)) for x, y in cand["holes_nm"]]
r0 = float(cand["hole_radius_nm"])
t = float(cand["slab_thickness_nm"])

res = e2._evaluate_single_realization(coords, [r0] * len(coords), t)
print("E2 results at A1=50.0:")
for k, v in res.items():
    print(f"  {k}: {v}")

tb = e2._build_tb_and_solve(coords, [r0] * len(coords), t)
psi0 = tb["psi0"]
psi1 = tb["psi1"]
top0 = sorted(range(len(coords)), key=lambda i: abs(psi0[i]), reverse=True)[:5]
top1 = sorted(range(len(coords)), key=lambda i: abs(psi1[i]), reverse=True)[:5]
print("Top sites psi0:", [(i, coords[i], round(psi0[i], 3)) for i in top0])
print("Top sites psi1:", [(i, coords[i], round(psi1[i], 3)) for i in top1])

eta0 = e2._compute_lightcone_leakage(coords, psi0, tb["a_avg"], tb["k_m_vecs"])
eta1 = e2._compute_lightcone_leakage(coords, psi1, tb["a_avg"], tb["k_m_vecs"])
print(f"eta0={eta0:.6e}, eta1={eta1:.6e}, ratio={eta1/eta0:.4f}")
print(f"dw_rel={abs(tb['w1']-tb['w0'])/tb['w0']:.6e}")
