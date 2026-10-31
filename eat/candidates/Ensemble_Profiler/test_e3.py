#!/usr/bin/env python3
"""E3 Mechanism Verification Script."""
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent.parent
EAT_DIR = REPO_ROOT / "gemini-workspace" / "eat" if (REPO_ROOT / "gemini-workspace" / "eat").is_dir() else REPO_ROOT / "eat"
sys.path.insert(0, str(EAT_DIR))

from evaluators import evaluator_e3_perturbation as e3

SQRT3_2 = math.sqrt(3.0) / 2.0

def test_a(A_val):
    a_nm = 197.0
    r0_nm = 38.70
    t_nm = 150.0
    sigma_d_nm = 655.0
    p_power = 2.30
    holes = []
    for m in range(-12, 13):
        for n in range(-12, 13):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > 2000.0:
                continue
            if r0 > 1e-4:
                ur = A_val * (r0 / sigma_d_nm) * math.exp(-((r0 / sigma_d_nm) ** p_power))
                x = x0 + ur * (x0 / r0)
                y = y0 + ur * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((x, y))
    cand = {"slab_thickness_nm": t_nm, "hole_radius_nm": r0_nm, "holes_nm": holes}
    res = e3.predict(cand, n_mc=1)
    print(f"A={A_val:5.1f} | E3 Vm={res.get('Vm_over_lambda_n_cubed', 0.0):7.4f} | Q_ideal={res.get('Q_ideal', 0.0):7.1f}")

for A in [100.0, 120.0, 140.0, 150.0, 160.0, 165.0, 170.0, 175.0, 180.0, 190.0, 200.0]:
    test_a(A)
