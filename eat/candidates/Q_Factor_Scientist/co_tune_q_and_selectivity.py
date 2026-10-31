#!/usr/bin/env python3
"""Co-tuning of lattice constant a, uniform hole radius r0, and aspect ratio (sigmax, sigmay)
to simultaneously maximize Q_ideal and preserve/lift Q0/Q1 >= 1.708.
"""
import sys
import math
import json
import time
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))
import eval as official_eval
import evaluators.ensemble as ensemble_eval

SQRT3_2 = math.sqrt(3.0) / 2.0

def make_cavity(a_nm: float, r0_nm: float, A_nm=168.50, sigmax_nm=535.0, sigmay_nm=499.0, p_power=2.20, t_nm=150.0, max_radius_nm=2000.0, n_rings=12):
    holes = []
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r0 = math.hypot(x0, y0)
            if r0 > max_radius_nm:
                continue
            if r0 > 1e-4:
                s = math.hypot(x0 / sigmax_nm, y0 / sigmay_nm)
                u = A_nm * s * math.exp(-(s ** p_power))
                x = x0 + u * (x0 / r0)
                y = y0 + u * (y0 / r0)
            else:
                x, y = x0, y0
            holes.append((round(x, 4), round(y, 4)))
    return {
        "name": f"cotune_a{a_nm:.2f}_r{r0_nm:.2f}_sx{sigmax_nm:.1f}_sy{sigmay_nm:.1f}",
        "slab_thickness_nm": t_nm,
        "hole_radius_nm": r0_nm,
        "holes_nm": holes,
    }

candidates = [
    # Baseline champion
    {"a": 195.30, "r0": 39.00, "A": 168.50, "sx": 535.0, "sy": 499.0, "desc": "Baseline Iter4 champion"},
    
    # a = 194.8 nm, r0 = 39.5 nm (Light-cone clearance + deeper bandgap)
    {"a": 194.80, "r0": 39.50, "A": 168.50, "sx": 535.0, "sy": 495.0, "desc": "a=194.8, r0=39.5, sy=495"},
    {"a": 194.80, "r0": 39.50, "A": 168.50, "sx": 538.0, "sy": 492.0, "desc": "a=194.8, r0=39.5, sx=538, sy=492 (higher aspect ratio 1.093)"},
    {"a": 194.80, "r0": 39.50, "A": 170.00, "sx": 535.0, "sy": 495.0, "desc": "a=194.8, r0=39.5, A=170"},
    
    # a = 195.0 nm, r0 = 39.5 nm
    {"a": 195.00, "r0": 39.50, "A": 168.50, "sx": 538.0, "sy": 494.0, "desc": "a=195.0, r0=39.5, sx=538, sy=494"},
    {"a": 195.00, "r0": 39.50, "A": 170.00, "sx": 536.0, "sy": 492.0, "desc": "a=195.0, r0=39.5, A=170, sx=536, sy=492"},
    
    # a = 195.3 nm, r0 = 39.2 nm (Fine pitch around 39.0)
    {"a": 195.30, "r0": 39.20, "A": 168.50, "sx": 536.0, "sy": 496.0, "desc": "a=195.3, r0=39.2, sx=536, sy=496"},
    {"a": 195.30, "r0": 39.20, "A": 169.00, "sx": 535.0, "sy": 497.0, "desc": "a=195.3, r0=39.2, A=169, sx=535, sy=497"},
    
    # a = 194.8 nm, r0 = 40.0 nm (Higher bandgap depth)
    {"a": 194.80, "r0": 40.00, "A": 168.50, "sx": 540.0, "sy": 490.0, "desc": "a=194.8, r0=40.0, sx=540, sy=490"},
    {"a": 194.80, "r0": 40.00, "A": 170.00, "sx": 542.0, "sy": 488.0, "desc": "a=194.8, r0=40.0, A=170, sx=542, sy=488"},
]

print(f"=== Running Co-Tuning Benchmark on {len(candidates)} candidates ===", flush=True)

results = []
for c in candidates:
    cand = make_cavity(c["a"], c["r0"], A_nm=c["A"], sigmax_nm=c["sx"], sigmay_nm=c["sy"])
    ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not ok:
        print(f"FAILED GATES {c['desc']}: {msg}", flush=True)
        continue
    t0 = time.time()
    score, metrics = ensemble_eval.evaluate_ensemble(
        cand, geom, repo=repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate
    )
    dt = time.time() - t0
    
    q_ideal = metrics["Q_ideal"]
    vm = metrics["Vm_lambda_n3"]
    q0_q1 = metrics["Q0_over_Q1"]
    gamma = metrics["Gamma_GaN"]
    dlam = metrics["delta_lambda_nm"]
    w_min = metrics["w_min_nm"]
    rejs = metrics.get("outliers_rejected", {})
    
    entry = {
        **c,
        "score": score,
        "Q_ideal": q_ideal,
        "Vm": vm,
        "Q0_over_Q1": q0_q1,
        "Gamma_GaN": gamma,
        "delta_lambda_nm": dlam,
        "w_min_nm": w_min,
        "dt_s": dt,
        "rejected": rejs,
    }
    results.append(entry)
    print(
        f"[{c['desc']}] SCORE={score:.6f} | Q_ideal={q_ideal:.1f} | Vm={vm:.4f} | Q0/Q1={q0_q1:.3f} | Gamma={gamma:.4f} | w_min={w_min:.2f} | ({dt:.1f}s)",
        flush=True
    )

with open(repo_eat / "candidates" / "Q_Factor_Scientist" / "cotune_results.json", "w") as f:
    json.dump(results, f, indent=2)

# Sort by score
results.sort(key=lambda x: x["score"], reverse=True)
print("\n=== TOP CANDIDATES ===", flush=True)
for r in results[:5]:
    print(f"SCORE={r['score']:.6f} | Q_ideal={r['Q_ideal']:.1f} | Q0/Q1={r['Q0_over_Q1']:.3f} | Vm={r['Vm']:.4f} | {r['desc']}", flush=True)
