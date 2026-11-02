import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import eat.evaluators.v3.surrogate_v3 as s3
from eat.candidates.FDTD_Grounded_Ansatz_Architect.best_ansatz import (
    build_adiabatic_cubic_taper,
    build_windowed_super_gaussian,
    build_harmonic_multi_envelope,
    build_peak_q_regime,
)

for name, fn in [
    ("Family 2: Cubic Taper", build_adiabatic_cubic_taper),
    ("Family 1: Super Gaussian", build_windowed_super_gaussian),
    ("Family 3: Harmonic Multi", build_harmonic_multi_envelope),
    ("Dual-Regime Peak-Q", build_peak_q_regime),
]:
    c = fn()
    ok, viols, meta = s3.check_gates(c)
    res = s3.predict(c, n_mc=2)
    n_h = len(c['holes_nm'])
    w_min = meta.get('w_min_nm', 0.0)
    vm = res.get('Vm_over_lambda_n_cubed', 0.0)
    qid = res.get('Q_ideal', 0.0)
    sc = res.get('SCORE', 0.0)
    print(f"{name:26s} | Gate: {ok} (N={n_h:3d}, w_min={w_min:5.2f} nm) | Vm={vm:6.3f} | Q_id={qid:6.1f} | SCORE={sc:.6f}")
