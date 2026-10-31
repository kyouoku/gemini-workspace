#!/usr/bin/env python3
"""Comprehensive Whitebox Profiler for Light Cone Scattering and Evaluator Bottlenecks.

Profiles eat/eval.py and eat/evaluators/evaluator_e4_gauss_bragg.py.
"""
import sys
import math
import json
from pathlib import Path

# Setup paths
repo_root = Path(__file__).resolve().parents[3]
eat_dir = repo_root / "eat"
sys.path.insert(0, str(repo_root))
sys.path.insert(0, str(eat_dir))

import eval as official_eval
import candidate.cavity_design as current_design
import evaluators.evaluator_e4_gauss_bragg as e4_eval

print("Successfully loaded official_eval and e4_eval.")
