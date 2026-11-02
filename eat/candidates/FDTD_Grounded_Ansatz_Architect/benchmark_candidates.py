import sys
from pathlib import Path
sys.path.insert(0, str(Path(".").resolve()))
import importlib.util
from eat.evaluators.v3.surrogate_v3 import predict

for p in sorted(Path('eat/candidates').glob('*/best_*.py')):
    try:
        spec = importlib.util.spec_from_file_location('mod', str(p))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, 'build_cavity'):
            res = predict(mod.build_cavity(), n_mc=4)
            score = res.get('SCORE')
            vm = res.get('Vm_over_lambda_n_cubed')
            qid = res.get('Q_ideal')
            qrob = res.get('Q_robust_sigma3')
            drift = res.get('cm_drift_over_a')
            diag = res.get('diagnostics', {})
            max_ur = diag.get('max_ur_nm')
            w_min = diag.get('w_min_nm')
            print(f"{p.parent.name:32s} | SCORE: {score:.6f} | Vm: {vm} | Q_ideal: {qid} | Q_rob: {qrob} | drift: {drift} | max_ur: {max_ur} | w_min: {w_min}")
    except Exception as e:
        print(f"{p.parent.name:32s} | ERROR: {e}")
