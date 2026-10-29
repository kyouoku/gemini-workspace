import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

s3_2 = math.sqrt(3.0)/2.0
for a in [170.0, 175.0, 180.0, 190.0, 200.0]:
    for r0 in [42.0, 46.0, 49.0, 52.0]:
        holes = []
        for m in range(-12, 13):
            for n in range(-12, 13):
                x = a * (m + 0.5 * n)
                y = a * (s3_2 * n)
                if math.hypot(x, y) <= 2000.0:
                    holes.append((x, y))
        d = {'name': 'test', 'slab_thickness_nm': 150.0, 'hole_radius_nm': r0, 'holes_nm': holes}
        ok, msg, g = official_eval.check_fabrication_gates(d)
        if not ok:
            continue
        res = official_eval.solve_envelope_and_physics([(float(h[0]),float(h[1])) for h in d['holes_nm']], [g['r0_nm']]*len(d['holes_nm']), g['t_nm'], g['a_eff_nm'])
        gap = math.exp(-((res['mean_mirror_fill'] - 0.285) / 0.12)**2)
        print(f"a={a:.0f}, r0={r0:.0f}: mean_mirror_f={res['mean_mirror_fill']:.4f}, gap={gap:.4f}, q_rad={res['q_rad']:.1f}, q_lat={res['q_lat']:.1f}")
