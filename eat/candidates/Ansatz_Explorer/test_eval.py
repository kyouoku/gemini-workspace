import sys
from pathlib import Path

# Add eat directory to sys.path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))

import eval as official_eval
from candidate.cavity_design import build_cavity

design = build_cavity()
ok, msg, geom_meta = official_eval.check_fabrication_gates(design)
print(f"Gate check: ok={ok}, msg={msg}")
if ok:
    score, metrics = official_eval.evaluate_surrogate(design, geom_meta)
    print(f"Score: {score:.6f}")
    for k, v in metrics.items():
        print(f"  {k}: {v}")
