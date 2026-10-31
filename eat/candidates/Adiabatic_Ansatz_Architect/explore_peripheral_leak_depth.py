#!/usr/bin/env python3
"""Explore deeper and wider peripheral mode-selective leak channels along x-axis.

Mathematical Form:
u(x, y) = u_base(s) * [1 + alpha * (x^2 / r^2) * exp(-((r - r_sink)/sigma_sink)^2)]
where:
- x^2 / r^2 = cos^2(theta) focuses the modulation strictly on the x-axis lobes of mode 1.
- alpha < 0 reduces displacement along x, opening a lateral leak channel for mode 1.
- r_sink in [650, 750, 850] nm (r > 3a) leaves the core mode 0 unaffected.
- sigma_sink controls how wide the leak channel is.
"""
import sys
import math
from pathlib import Path

repo_eat = Path("gemini-workspace/eat")
sys.path.insert(0, str(repo_eat))
import fast_ansatz_screener as screener

sx_nom = 538.20
sy_nom = 493.40
p_nom = 2.20
A_nom = 168.50

print("=== Fine Grid: Peripheral Dipole Leak Channel along x-axis ===", flush=True)

for r_sink in [650.0, 750.0, 850.0]:
    for sig_sink in [120.0, 180.0, 240.0]:
        for alpha in [-0.50, -0.40, -0.30, -0.20, -0.10]:
            def disp_leak(x0, y0, r0, rs=r_sink, ss=sig_sink, al=alpha):
                s = math.hypot(x0 / sx_nom, y0 / sy_nom)
                u_base = A_nom * s * math.exp(-(s ** p_nom))
                w = math.exp(-(((r0 - rs) / ss) ** 2))
                cos2_theta = (x0 * x0) / (r0 * r0)
                u = u_base * (1.0 + al * cos2_theta * w)
                return u * (x0 / r0), u * (y0 / r0)

            cand = screener.build_cand_from_disp(disp_leak, f"leak_rs{r_sink:.0f}_ss{sig_sink:.0f}_al{alpha:+.2f}")
            res = screener.fast_eval_design(cand)
            if res.get("gate_ok") and res["Q0_over_Q1"] >= 1.715:
                print(f"rs={r_sink:4.0f}, ss={sig_sink:4.0f}, al={alpha:+5.2f} | Q01={res['Q0_over_Q1']:.4f} | E1_Q01={res['E1_Q01']:.3f} | Vm={res['Vm']:.4f} (E3={res['E3_Vm']:.2f}) | w_min={res['w_min_nm']:.2f}", flush=True)
