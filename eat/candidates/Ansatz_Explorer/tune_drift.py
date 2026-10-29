import sys
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval
from candidates.Ansatz_Explorer.fine_sweep import make_cavity

for A in [58.0, 60.0, 62.0, 65.0, 68.0, 70.0]:
    for sig in [430.0, 440.0, 450.0, 460.0, 470.0]:
        d = make_cavity(195.0, 48.0, A, sig, 2.0)
        ok, msg, geom = official_eval.check_fabrication_gates(d)
        if not ok:
            continue
        score, m = official_eval.evaluate_surrogate(d, geom)
        print(f"A={A:.1f}, sig={sig:.1f} -> SCORE={score:.6f}, Vm={m['Vm_lambda_n3']:.3f}, dVm={m['dVm_rel_sigma3nm']:.3f}, drift={m['cm_drift_over_a']:.3f}, w_min={m['w_min_nm']:.1f}")
