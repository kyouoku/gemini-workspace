#!/usr/bin/env python3
import sys
import math
from pathlib import Path

# Paths
repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval
import candidate.cavity_design as current_best

cand = current_best.build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Fab gate check: ok={ok}, msg={msg}")

# Let's inspect e4 directly
import evaluators.evaluator_e4_gauss_bragg as e4
e4_pred = e4.predict(cand)
print("E4 raw pred:", e4_pred)

# Let's inspect official surrogate
off_score, off_metrics = official_eval.evaluate_surrogate(cand, geom)
print("Official surrogate score:", off_score)
print("Official surrogate metrics:", off_metrics)
