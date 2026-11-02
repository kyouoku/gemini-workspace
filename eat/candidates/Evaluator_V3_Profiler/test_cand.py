import sys
from pathlib import Path

repo_root = Path("gemini-workspace")
sys.path.insert(0, str(repo_root / "eat" / "evaluators" / "v3"))
sys.path.insert(0, str(repo_root / "eat" / "candidate"))

import surrogate_v3
import cavity_design

cand = cavity_design.build_cavity()
res = surrogate_v3.predict(cand, n_mc=8)
print("Iteration 11 Candidate prediction:")
for k, v in res.items():
    if k != "diagnostics":
        print(f"  {k}: {v}")
print("Diagnostics:")
for k, v in res["diagnostics"].items():
    print(f"  {k}: {v}")
