#!/usr/bin/env python3
"""Lander test script to benchmark best_ansatz and candidate variations."""
import sys
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
from candidates.Ansatz_Architect.best_ansatz import build_cavity as build_architect_best

if __name__ == "__main__":
    cand = build_architect_best()
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    print(f"Gates: ok={ok}, msg={msg}")
    if not ok:
        sys.exit(1)
    
    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_eat.parent)
    t1 = time.time()
    
    print(f"Time: {t1-t0:.2f}s | OFFICIAL SCORE: {score:.6f}")
    print(json.dumps(metrics, indent=2))
