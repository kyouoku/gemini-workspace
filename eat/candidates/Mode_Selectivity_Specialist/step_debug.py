import sys
import time
import traceback
from pathlib import Path

repo_dir = Path("gemini-workspace").resolve()
sys.path.insert(0, str(repo_dir / "eat"))
sys.path.insert(0, str(repo_dir / "eat" / "evaluators"))
sys.path.insert(0, str(repo_dir / "eat" / "candidates" / "Mode_Selectivity_Specialist"))

import eval as official_eval
from best_ansatz import build_cavity

def p(msg):
    print(msg, flush=True)

cand = build_cavity()
t0 = time.time()
p(f"[{time.time()-t0:.2f}s] Checking gates...")
ok, msg, geom = official_eval.check_fabrication_gates(cand)
p(f"[{time.time()-t0:.2f}s] Gates: ok={ok}, w_min={geom.get('w_min_nm')}")

try:
    import evaluator_e2_coupled_mode as e2
    p(f"[{time.time()-t0:.2f}s] Running E2...")
    m_e2 = e2.predict(cand, n_mc_seeds=1)
    p(f"[{time.time()-t0:.2f}s] E2: Q0/Q1={m_e2.get('Q0_over_Q1')}")
except Exception:
    p(f"[{time.time()-t0:.2f}s] E2 FAILED:")
    traceback.print_exc(file=sys.stdout)

try:
    import evaluator_e1_fdfd as e1
    p(f"[{time.time()-t0:.2f}s] Running E1...")
    m_e1 = e1.predict(cand, num_mc_seeds=1)
    p(f"[{time.time()-t0:.2f}s] E1: Q0/Q1={m_e1.get('Q0_over_Q1')}")
except Exception:
    p(f"[{time.time()-t0:.2f}s] E1 FAILED:")
    traceback.print_exc(file=sys.stdout)

p(f"[{time.time()-t0:.2f}s] DONE!")
