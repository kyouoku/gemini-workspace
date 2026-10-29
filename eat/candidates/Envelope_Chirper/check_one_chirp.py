import math
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo_eat))
import eval as official_eval

from test_chirp import build_chirp_cavity

cand = build_chirp_cavity(
    a_core=195.0,
    a_mirror=188.0,
    r0_nm=52.0,
    r_chirp=600.0,
    A_gauss=40.0,
    sig_gauss=550.0,
)
ok, msg, geom = official_eval.check_fabrication_gates(cand)
print(f"Gates ok: {ok}, msg: {msg}")
if ok:
    score, met = official_eval.evaluate_surrogate(cand, geom)
    print(f"Score: {score:.6f}")
    for k, v in met.items():
        print(f"  {k}: {v}")
