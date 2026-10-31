import math
import sys
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))

import eval as official_eval
import evaluators.ensemble as ensemble_eval
import evaluator_e2_coupled_mode as e2
from test_a1 import make_test_cavity

print("Testing core widths and aspect ratios...")
configs = [
    # (A1, s1x, s1y, p1, A2, s2, p2)
    ("baseline (350, 240)", 48.0, 350.0, 240.0, 2.0, 140.0, 650.0, 3.60),
    ("wider y (380, 280)", 48.0, 380.0, 280.0, 2.0, 140.0, 650.0, 3.60),
    ("wider y (420, 300)", 52.0, 420.0, 300.0, 2.0, 140.0, 650.0, 3.60),
    ("wider both (450, 320)", 55.0, 450.0, 320.0, 2.0, 140.0, 650.0, 3.60),
    ("wider both (480, 340)", 60.0, 480.0, 340.0, 2.0, 140.0, 650.0, 3.60),
    ("higher aspect ratio (500, 260)", 50.0, 500.0, 260.0, 2.0, 140.0, 650.0, 3.60),
    ("higher aspect ratio (550, 280)", 52.0, 550.0, 280.0, 2.0, 140.0, 650.0, 3.60),
    ("higher aspect ratio (600, 280)", 55.0, 600.0, 280.0, 2.0, 140.0, 650.0, 3.60),
]

for label, A1, s1x, s1y, p1, A2, s2, p2 in configs:
    cand = make_test_cavity(A1=A1, sigma1x=s1x, sigma1y=s1y, p1=p1, A2=A2, sigma2=s2, p2=p2)
    gate_ok, msg, geom = official_eval.check_fabrication_gates(cand)
    if not gate_ok:
        print(f"{label}: GATE FAIL {msg}")
        continue
    sc, met = ensemble_eval.evaluate_ensemble(cand, geom, repo=repo_dir)
    q0_q1 = met['Q0_over_Q1']
    vm = met['Vm_lambda_n3']
    w_min = geom['w_min_nm']
    raw = met['raw_predictions']
    print(f"{label}: SCORE={sc:.6f}, Q0/Q1={q0_q1:.3f}, Vm={vm:.3f}, w_min={w_min:.1f}nm")
    print(f"   E1={raw['evaluator_e1_fdfd']['Q0_over_Q1']:.3f}, E2={raw['evaluator_e2_coupled_mode']['Q0_over_Q1']:.3f}, E4={raw['evaluator_e4_gauss_bragg']['Q0_over_Q1']:.3f}, E6={raw['evaluator_e6_regression']['Q0_over_Q1']:.3f}, off={raw['eat_eval_official']['Q0_over_Q1']:.3f}")
    if met.get('outliers_rejected'):
        print(f"   outliers: {met['outliers_rejected']}")
