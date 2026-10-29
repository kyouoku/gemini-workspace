import sys, math
from pathlib import Path
eat_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(eat_dir))
import eval as official_eval

def k_space_spectrum():
    ng = 25
    half_span = 2200.0
    dx = (2.0 * half_span) / (ng - 1)
    xs = [-half_span + i * dx for i in range(ng)]
    cell_area = dx * dx
    K0 = official_eval.K0
    s3_2 = math.sqrt(3.0) / 2.0
    
    # Test for different a_eff and different w
    for a_eff in [175.0, 193.4, 200.0]:
        k_carrier = min(0.026, max(0.017, 2.0 * math.pi / (math.sqrt(3.0) * a_eff)))
        print(f"\n=== a_eff = {a_eff}, k_c = {k_carrier:.5f}, K0 = {K0:.5f} ===")
        w = 220.0
        psi0 = [[math.exp(-(xs[i]**2 + xs[j]**2) / (2.0 * w * w)) for j in range(ng)] for i in range(ng)]
        s = math.sqrt(sum(psi0[i][j]**2 for i in range(ng) for j in range(ng)))
        psi0 = [[psi0[i][j] / s for j in range(ng)] for i in range(ng)]
        
        # Calculate field
        field = [[0.0]*ng for _ in range(ng)]
        total_norm = 0.0
        for i in range(1, ng - 1):
            for j in range(1, ng - 1):
                c3 = (math.cos(k_carrier * xs[i]) + math.cos(k_carrier * (-0.5*xs[i] + s3_2*xs[j])) + math.cos(k_carrier * (-0.5*xs[i] - s3_2*xs[j]))) / math.sqrt(3.0)
                val = psi0[i][j] * c3
                field[i][j] = val
                total_norm += val * val * cell_area
                
        nk = 13
        dk = (2.0 * K0) / (nk - 1)
        # Find which (kx, ky) has the largest power inside light cone
        max_p = 0.0
        max_k = (0.0, 0.0)
        tot_leaky = 0.0
        for ikx in range(nk):
            kx = -K0 + ikx * dk
            for iky in range(nk):
                ky = -K0 + iky * dk
                k_mag = math.hypot(kx, ky)
                if k_mag >= K0:
                    continue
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
                leaky = p_k * (0.5 + 0.5 * cos_theta) * (dk * dk) / ((2.0 * math.pi)**2)
                tot_leaky += leaky
                if p_k > max_p:
                    max_p = p_k
                    max_k = (kx, ky)
        print(f"Total leaky power: {tot_leaky:.2e}, rad_frac: {tot_leaky / total_norm:.4e}")
        print(f"Max power at kx={max_k[0]:.5f}, ky={max_k[1]:.5f} (|k|={math.hypot(max_k[0], max_k[1]):.5f}): P={max_p:.2e}")

k_space_spectrum()
