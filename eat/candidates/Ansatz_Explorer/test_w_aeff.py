import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

def test_w_and_aeff():
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx
    K0 = official_eval.K0
    s3_2 = math.sqrt(3.0) / 2.0
    
    for a_eff in [185.0, 190.0, 195.0, 200.0]:
        k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * a_eff)))
        for w in [200.0, 250.0, 300.0, 350.0, 400.0, 500.0, 600.0, 800.0]:
            psi0 = [[math.exp(-(xs[i]**2 + xs[j]**2) / (2.0 * w * w)) for j in range(ng)] for i in range(ng)]
            s = math.sqrt(sum(psi0[i][j]**2 for i in range(ng) for j in range(ng)))
            psi0 = [[psi0[i][j] / s for j in range(ng)] for i in range(ng)]
            
            field = [[0.0]*ng for _ in range(ng)]
            total_norm = 0.0
            for i in range(1, ng - 1):
                for j in range(1, ng - 1):
                    c3 = (math.cos(k_carrier * xs[i]) + math.cos(k_carrier * (-0.5*xs[i] + s3_2*xs[j])) + math.cos(k_carrier * (-0.5*xs[i] - s3_2*xs[j]))) / math.sqrt(3.0)
                    val = psi0[i][j] * c3
                    field[i][j] = val
                    total_norm += val * val * cell_area
                    
            # Mode volume
            max_dens = max(psi0[i][j]**2 for i in range(ng) for j in range(ng)) * 5.76 # approx eps
            tot_e = total_norm * 5.76
            vm = (tot_e * 0.78 * 150.0) / (max_dens * official_eval.CUBIC_LAMBDA_OVER_N_NM3)
            
            nk = 13
            dk = (2.0 * K0) / (nk - 1)
            tot_leaky = 0.0
            for ikx in range(nk):
                kx = -K0 + ikx * dk
                for iky in range(nk):
                    ky = -K0 + iky * dk
                    k_mag = math.hypot(kx, ky)
                    if k_mag >= K0: continue
                    cos_theta = math.sqrt(max(0.0, 1.0 - (k_mag / K0)**2))
                    re_ft = 0.0; im_ft = 0.0
                    for i in range(1, ng - 1):
                        xi = xs[i]
                        for j in range(1, ng - 1):
                            fval = field[i][j]
                            if abs(fval) < 1e-7: continue
                            phase = kx * xi + ky * xs[j]
                            re_ft += fval * math.cos(phase)
                            im_ft += fval * math.sin(phase)
                    p_k = (re_ft*re_ft + im_ft*im_ft) * (cell_area * cell_area)
                    tot_leaky += p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi)**2)
                    
            rad_frac = tot_leaky / max(1e-12, total_norm)
            q_rad = 2.2 / max(8.0e-6, rad_frac)
            if q_rad > 500:
                print(f"a_eff={a_eff:.0f}, w={w:.0f} nm: Vm={vm:.2f}, rad_frac={rad_frac:.3e}, Q_rad={q_rad:.1f}")

test_w_and_aeff()
