import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval
from candidate.cavity_design import build_cavity

d = build_cavity()
ok, msg, geom = official_eval.check_fabrication_gates(d)
holes = [(float(h[0]), float(h[1])) for h in d['holes_nm']]
r0 = geom['r0_nm']; t_nm = geom['t_nm']; a_eff = geom['a_eff_nm']

# Run solve
res = official_eval.solve_envelope_and_physics(holes, [r0]*len(holes), t_nm, a_eff)
print("Baseline res:", res)
