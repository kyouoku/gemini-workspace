#!/usr/bin/env python3
import math
import sys
from pathlib import Path
repo_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo_root))
from eat.evaluators.v3.surrogate_v3 import predict

SQRT3_2 = math.sqrt(3.0) / 2.0

def build_cubic(t=150.0, r0=39.0):
    a = 193.8
    A = 120.0
    Rc = 1100.0
    el = 1.12
    holes = []
    for m in range(-14, 15):
        for n in range(-14, 15):
            x0 = a * (m + 0.5 * n)
            y0 = a * (SQRT3_2 * n)
            r = math.hypot(x0, y0)
            if r + r0 > 2450.0: continue
            rs = math.hypot(x0/el, y0)
            xi = rs / Rc
            if xi < 1.0 and r > 1e-4:
                u = A * xi * ((1.0 - xi**2)**2)
                x = x0 + u * (x0 / r)
                y = y0 + u * (y0 / r)
            else:
                x, y = x0, y0
            holes.append((x, y))
    return {
        'name': 'cubic_taper_test',
        'slab_thickness_nm': t,
        'hole_radius_nm': r0,
        'holes_nm': holes
    }

for t in [150.0, 151.0, 152.0]:
    c = build_cubic(t=t)
    res = predict(c, n_mc=4)
    print(f"Cubic t={t}: SCORE={res['SCORE']:.6f}, Vm={res['Vm_over_lambda_n_cubed']:.3f}, Gamma={res['Gamma_GaN']:.4f}, Q_id={res['Q_ideal']:.1f}, Q_rob={res['Q_robust_sigma3']:.1f}, Q_ret={res['Q_retention']:.4f}")
