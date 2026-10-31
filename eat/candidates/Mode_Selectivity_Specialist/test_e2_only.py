import sys
from pathlib import Path
repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))
sys.path.insert(0, str(repo_dir / "eat" / "candidates" / "Mode_Selectivity_Specialist"))

from best_ansatz import build_cavity
import evaluator_e2_coupled_mode as e2

cand = build_cavity()
coords = [(float(x), float(y)) for x, y in cand["holes_nm"]]
r0 = float(cand["hole_radius_nm"])
t = float(cand["slab_thickness_nm"])

print("Running E2 single realization...")
res = e2._evaluate_single_realization(coords, [r0]*len(coords), t)
print("Single realization success!")
for k, v in res.items():
    print(f"  {k}: {v}")
