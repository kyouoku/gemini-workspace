import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval
from candidate.cavity_design import build_cavity

cand = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"ok={ok}, msg={msg}")
holes = [(float(h[0]), float(h[1])) for h in cand["holes_nm"]]
r0 = geom["r0_nm"]
t_nm = geom["t_nm"]
a_eff = geom["a_eff_nm"]

res = official_eval.solve_envelope_and_physics(holes, [r0]*len(holes), t_nm, a_eff)
for k, v in res.items():
    print(f"  {k}: {v}")
