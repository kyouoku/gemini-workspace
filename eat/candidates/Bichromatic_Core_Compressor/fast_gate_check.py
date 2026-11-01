#!/usr/bin/env python3
"""Fast gate check across bichromatic core parameters."""
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parents[2]
repo_dir = eat_dir.parent
sys.path.insert(0, str(eat_dir))
sys.path.insert(0, str(repo_dir))

import eval as official_eval
from bichromatic_eval_helper import make_bichromatic_cavity

print("Testing bichromatic parameter space for fabrication gates:")
configs = [
    # Baseline
    ("baseline", 0.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    # Additive tests
    ("add_A10", 10.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_A20", 20.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_A30", 30.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    ("add_A40", 40.0, 300, 275, 2.0, 168.50, 538.20, 493.40, 2.20),
    # Partitioned tests (conserving total core A ~ 168.50)
    ("part_A15_out153.5", 15.0, 300, 275, 2.0, 153.50, 538.20, 493.40, 2.20),
    ("part_A25_out143.5", 25.0, 300, 275, 2.0, 143.50, 538.20, 493.40, 2.20),
    ("part_A35_out133.5", 35.0, 300, 275, 2.0, 133.50, 538.20, 493.40, 2.20),
    ("part_A45_out123.5", 45.0, 300, 275, 2.0, 123.50, 538.20, 493.40, 2.20),
    ("part_A55_out113.5", 55.0, 300, 275, 2.0, 113.50, 538.20, 493.40, 2.20),
    # Varying sigmax_in, sigmay_in
    ("part_A30_sig280_250", 30.0, 280, 250, 2.0, 138.50, 538.20, 493.40, 2.20),
    ("part_A30_sig320_290", 30.0, 320, 290, 2.0, 138.50, 538.20, 493.40, 2.20),
    ("part_A30_sig350_320", 30.0, 350, 320, 2.0, 138.50, 538.20, 493.40, 2.20),
    ("part_A30_pin18", 30.0, 300, 275, 1.8, 138.50, 538.20, 493.40, 2.20),
    ("part_A30_pin22", 30.0, 300, 275, 2.2, 138.50, 538.20, 493.40, 2.20),
]

for name, Ain, sx_in, sy_in, pin, Aout, sx_out, sy_out, pout in configs:
    c = make_bichromatic_cavity(
        A_in=Ain, sigmax_in=sx_in, sigmay_in=sy_in, p_in=pin,
        A_out_core=Aout, sigmax_out=sx_out, sigmay_out=sy_out, p_out_core=pout,
        name=name
    )
    ok, msg, geom = official_eval.check_fabrication_gates(c)
    w_min = geom.get("w_min_nm", 0.0)
    charter_ok = "PASS" if w_min >= 50.0 else "WARN"
    print(f"{name:22s}: ok={ok:1d}, w_min={w_min:.2f} nm [{charter_ok}], msg={msg}")
