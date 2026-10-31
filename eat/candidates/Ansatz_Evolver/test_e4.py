import sys
from pathlib import Path
repo = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(repo))

import evaluators.evaluator_e4_gauss_bragg as e4
from candidate import cavity_design

cand = cavity_design.build_cavity()
res1 = e4.predict(cand)
print('Without p_meta:', res1['Q_ideal'], res1['Vm_over_lambda_n_cubed'], res1['Q0_over_Q1'])

cand['p_power'] = 2.20
res2 = e4.predict(cand)
print('With p_power=2.20:', res2['Q_ideal'], res2['Vm_over_lambda_n_cubed'], res2['Q0_over_Q1'])

cand['p_power'] = 2.30
res3 = e4.predict(cand)
print('With p_power=2.30:', res3['Q_ideal'], res3['Vm_over_lambda_n_cubed'], res3['Q0_over_Q1'])
