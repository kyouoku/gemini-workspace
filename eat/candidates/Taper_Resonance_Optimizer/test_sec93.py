#!/usr/bin/env python3
import math
import sys
from pathlib import Path
import json

repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))

from eat.candidates.Taper_Resonance_Optimizer.sweep_taper import make_cavity
from eat.evaluators.v3.surrogate_v3 import predict

cand = make_cavity(a_nm=197.0, r0_nm=39.0, t_nm=150.0, p=1.50, sigma_d=500.0, A=186.8, R_max_nm=1650.0)
print(f"Number of holes: {len(cand['holes_nm'])}")
res = predict(cand, n_mc=8)
print(json.dumps(res, indent=2))
