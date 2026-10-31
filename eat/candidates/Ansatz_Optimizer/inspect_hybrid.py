#!/usr/bin/env python3
import sys
from pathlib import Path

repo_eat = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo_eat))

from evaluators import ensemble as ens_mod
import eval as official_eval
from bench_optimizer import make_hybrid_cavity

def inspect(cfg):
    d = make_hybrid_cavity(**cfg)
    ok, msg, geom = official_eval.check_fabrication_gates(d)
    sc, m = ens_mod.evaluate_ensemble(d, geom, repo_eat.parent, official_eval_fn=official_eval.evaluate_surrogate)
    print(f"=== {cfg['name']} (SCORE: {sc:.6f}) ===")
    print("Ensemble Vm:", m["Vm_lambda_n3"], "Rej:", m.get("outliers_rejected", {}).get("Vm"))
    for ev, raw in m["raw_predictions"].items():
        print(f"  {ev:28s}: Vm={raw.get('Vm')} | Q_id={raw.get('Q_ideal')} | Q01={raw.get('Q0_over_Q1')}")

print("Running inspection...")
inspect({
    "name": "Profiler_Ref",
    "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
    "A1_nm": 0.0, "sigma1x_nm": 350.0, "sigma1y_nm": 240.0, "p1_power": 2.0,
    "A2_nm": 170.0, "sigma2_nm": 520.0, "p2_power": 2.20,
})

inspect({
    "name": "HybridA_40_135",
    "a_nm": 195.0, "r0_nm": 39.0, "t_nm": 150.0,
    "A1_nm": 40.0, "sigma1x_nm": 340.0, "sigma1y_nm": 235.0, "p1_power": 2.0,
    "A2_nm": 135.0, "sigma2_nm": 520.0, "p2_power": 2.30,
})
