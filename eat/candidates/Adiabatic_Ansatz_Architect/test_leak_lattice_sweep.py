import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
sys.path.insert(0, str(repo_eat / "candidates" / "Adiabatic_Ansatz_Architect"))
import fast_ansatz_screener as screener

sx = 538.20
sy = 493.40
p_base = 2.20
A = 168.50
rs = 720.0
ss = 120.0

print("Fine-tuning lattice constant a and hole radius r0 with winning leak channel (rs=720, al=-0.25):", flush=True)

for a_cand in [195.20, 195.34, 195.45]:
    for r0_cand in [38.90, 39.00, 39.10]:
        for al in [-0.28, -0.25, -0.22]:
            def disp_cand(x0, y0, r0, al_v=al):
                s = math.hypot(x0 / sx, y0 / sy)
                u_core = A * s * math.exp(-(s ** p_base))
                w_leak = math.exp(-(((r0 - rs) / ss) ** 2))
                cos2_theta = (x0 * x0) / (r0 * r0)
                u = u_core * (1.0 + al_v * cos2_theta * w_leak)
                return u * (x0 / r0), u * (y0 / r0)

            cand = screener.build_cand_from_disp(disp_cand, f"a{a_cand:.2f}_r{r0_cand:.2f}_al{al:+.2f}", a_nm=a_cand, r0_nm=r0_cand)
            res = screener.fast_eval_design(cand)
            print(f"a={a_cand:6.2f}, r0={r0_cand:5.2f}, al={al:+5.2f} | Q01={res['Q0_over_Q1']:.4f} | E1_Q01={res['E1_Q01']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)
