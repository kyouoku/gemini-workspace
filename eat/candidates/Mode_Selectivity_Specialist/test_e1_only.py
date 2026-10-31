import sys
from pathlib import Path
repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))
sys.path.insert(0, str(repo_dir / "eat" / "candidates" / "Mode_Selectivity_Specialist"))

from best_ansatz import build_cavity
import evaluator_e1_fdfd as e1

cand = build_cavity()
coords = [(float(x), float(y)) for x, y in cand["holes_nm"]]
r0 = float(cand["hole_radius_nm"])
t = float(cand["slab_thickness_nm"])

print("Running E1 single realization...")
n_eff_slab, t_eff_nm = e1.solve_te0_effective_index(t)
nominal_holes = [(x, y, r0) for x, y in coords]
res = e1.compute_mode_metrics(nominal_holes, t, n_eff_slab, t_eff_nm)
print("E1 single realization success!")
for k, v in res.items():
    print(f"  {k}: {v}")
