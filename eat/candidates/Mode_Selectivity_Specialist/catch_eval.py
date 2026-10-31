import sys
import traceback
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))
sys.path.insert(0, str(repo_dir / "eat" / "candidates" / "Mode_Selectivity_Specialist"))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from best_ansatz import build_cavity

try:
    cand = build_cavity()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Gates ok={ok}")
    sc, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_dir)
    print(f"Success! SCORE={sc:.6f}")
except Exception as e:
    print("Caught Exception in evaluate_ensemble:")
    traceback.print_exc()
