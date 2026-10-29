#!/usr/bin/env python3
import math
import sys
from pathlib import Path

eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def eval_cand(a, r0, A, sig, p=2.0):
    holes = []
    n_rings = 12
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a * (m + 0.5 * n)
            y0 = a * (SQRT3_2 * n)
            r = math.hypot(x0, y0)
            if r > 2000.0:
                continue
            if r > 1e-4:
                ur = A * (r / sig) * math.exp(-((r / sig) ** p))
                x = x0 + ur * (x0 / r)
                y = y0 + ur * (y0 / r)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    d = {
        "name": f"rad_a{a}_r0{r0}_A{A}_sig{sig}_p{p}",
        "slab_thickness_nm": 150.0,
        "hole_radius_nm": r0,
        "holes_nm": holes,
    }
    ok, msg, geom = official_eval.check_fabrication_gates(d)
    if not ok:
        return None, msg, None
    score, m = official_eval.evaluate_surrogate(d, geom)
    return score, "OK", m

if __name__ == "__main__":
    best_score = 0.074836
    best_info = None
    for a in [195.5, 196.0, 196.5]:
        for r0 in [48.0, 48.5]:
            for A in [80.0, 82.0, 85.0]:
                for sig in [495.0, 500.0, 505.0]:
                    sc, msg, m = eval_cand(a, r0, A, sig, 2.0)
                    if sc is not None:
                        is_best = sc > best_score
                        if is_best:
                            best_score = sc
                            best_info = (a, r0, A, sig, sc, m)
                        print(f"{'*** ' if is_best else ''}a={a}, r0={r0}, A={A}, sig={sig} -> SCORE={sc:.6f}, Vm={m['Vm_lambda_n3']:.3f}, drift={m['cm_drift_over_a']:.3f}, dVm={m['dVm_rel_sigma3nm']:.3f}, w_min={m['w_min_nm']:.1f}", flush=True)

    print("\n--- FINAL BEST ---")
    if best_info:
        a, r0, A, sig, sc, m = best_info
        print(f"a={a}, r0={r0}, A={A}, sig={sig} -> SCORE={sc:.6f}")
        for k, v in m.items():
            print(f"  {k}: {v}")
    else:
        print("No design beat 0.074836")
