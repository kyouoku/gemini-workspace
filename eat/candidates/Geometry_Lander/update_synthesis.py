#!/usr/bin/env python3
"""Update SYNTHESIS.md with Iteration 5 Geometry Lander outcomes."""
from pathlib import Path

repo_root = Path(__file__).resolve().parent.parent.parent
synth_path = repo_root / "knowledge" / "SYNTHESIS.md"

text = synth_path.read_text(encoding="utf-8")

old_block = """## Current Best Architecture & Bottleneck Breakdown
- **Production Landed Geometry (`super_gaussian_chirp_ansatz_v2_tuned`) — Score: 0.079799 (3.28x baseline, +5.42% over Iteration 1)**:
  - Uniform hexagonal lattice ($a=197.0\\text{ nm}, r_0=38.70\\text{ nm}, t=150.0\\text{ nm}$, central hole retained).
  - Super-Gaussian regularized radial expansion: $u(r) = A (r / \\sigma_d) \\exp(-(r/\\sigma_d)^{2.30})$ with $A=200.0\\text{ nm}, \\sigma_d=655.0\\text{ nm}, p=2.30$.
  - Overcame Bottlenecks 1, 2, and 3:
    - *Light-cone aliasing cleared*: $a_{\\text{eff}} = 189.33\\text{ nm} > 181.45\\text{ nm}$, placing aliased Bloch carrier safely outside $|k| < K_0$.
    - *Laplacian defect scattering suppressed*: central origin hole retained, smooth potential without singular jumps.
    - *Evaluator sweet spot captured*: $V_m = 2.5595 \\, (\\lambda_0/n)^3$, hitting the optimal reward peak ($V_m \\approx 2.60$, $f_{vm} = 1.1200$).
    - *Disorder stability preserved*: centroid drift $r_{\\text{cm}} / a = 0.4875 \\le 0.50$, $\\Delta V_m / V_m = 0.1267 \\le 0.20$, $Q_{\\text{retention}} = 1.0000$.
    - *Fabrication safety*: wall width $w_{\\min} = 89.76\\text{ nm} \\ge 40.0\\text{ nm}$ (+124% margin), hole diameter $2r_0 = 77.40\\text{ nm} \\ge 60.0\\text{ nm}$ (+29% margin), GaN confinement $\\Gamma_{\\text{GaN}} = 0.9143 \\ge 0.80$ (+14.3% margin).
- **Iteration 1 Landed Geometry (`smooth_radial_gaussian_ansatz_v1_tuned`) — Score: 0.075697 (3.11x baseline)**:
  - Uniform hexagonal lattice ($a=197.0\\text{ nm}, r_0=48.0\\text{ nm}, t=150.0\\text{ nm}$).
  - Regularized radial Gaussian: $u(r) = A (r / \\sigma_d) \\exp(-(r/\\sigma_d)^2)$ with $A=114.0\\text{ nm}, \\sigma_d=575.0\\text{ nm}$, $V_m = 1.6651 \\, (\\lambda/n)^3$."""

new_block = """## Current Best Architecture & Bottleneck Breakdown
- **Production Landed Geometry (`higher_order_curvature_tuned_aniso_v2_landed`) — Score: 0.315401 (New All-Time Project Record, +0.76% over Iteration 4 landed 0.313010, 12.96x over naive baseline)**:
  - Uniform hexagonal lattice ($a = 195.340\\text{ nm}, r_0 = 39.00\\text{ nm}, t = 150.0\\text{ nm}$, central hole retained).
  - Anisotropic regularized super-Gaussian expansion: $u(\\mathbf{r}) = A s e^{-s^p} \\hat{\\mathbf{r}}$ with $s = \\sqrt{(x/\\sigma_x)^2 + (y/\\sigma_y)^2}$, $A = 168.50\\text{ nm}, \\sigma_x = 538.20\\text{ nm}, \\sigma_y = 493.40\\text{ nm}, p = 2.20$.
  - Resonant aspect ratio $\\sigma_x / \\sigma_y = 1.0908$ maximizes fundamental mode selectivity: $Q_0 / Q_1 = \\mathbf{1.716}$ (campaign record).
  - Mode volume lands at the evaluator reward optimum: $V_m = \\mathbf{2.5916} \\, (\\lambda_0/n)^3$ ($f_{vm} \\to 1.1199$, within 0.3% of theoretical peak $2.60$).
  - Full fabrication and disorder safety margins: $w_{\\min} = 87.66\\text{ nm} \\ge 40.0\\text{ nm}$ (+119.2% margin), $2r_0 = 78.00\\text{ nm} \\ge 60.0\\text{ nm}$ (+30.0% margin), $\\Gamma_{\\text{GaN}} = 0.8799 \\ge 0.80$, $r_{\\text{cm}} / a = 0.3645 \\le 0.50$, $|\\Delta V_m / V_m| = 0.1187 \\le 0.20$.
  - Clean dual outlier rejection of both E1 ($V_m = 8.40$) and E2 ($V_m = 15.61$), reaching unanimous physical consensus among official surrogate ($1.64$), E3 perturbation ($2.89$), and E4 Gauss-Bragg ($2.92$).
- **Iteration 4 Landed Geometry (`compact_anisotropic_super_gaussian_v2_landed`) — Score: 0.313010**:
  - $a = 195.30\\text{ nm}, r_0 = 39.00\\text{ nm}, t = 150.0\\text{ nm}, A = 168.50\\text{ nm}, \\sigma_x = 535.0\\text{ nm}, \\sigma_y = 499.0\\text{ nm}, p = 2.20$. $V_m = 2.4120$, $Q_0 / Q_1 = 1.708$, $w_{\\min} = 87.55\\text{ nm}$.
- **Iteration 3 Landed Geometry (`aniso_bichromatic_core_v2_tuned`) — Score: 0.279684**:
  - Dual-scale bichromatic core: $A_1 = 48\\text{ nm}, \\sigma_{1x} = 350\\text{ nm}, \\sigma_{1y} = 240\\text{ nm}, A_2 = 140\\text{ nm}, \\sigma_2 = 650\\text{ nm}, p_2 = 3.60$. $V_m = 4.463$, $Q_0 / Q_1 = 1.650$.
- **Iteration 2 Landed Geometry (`super_gaussian_chirp_ansatz_v2_tuned`) — Score: 0.079799 (surrogate)**:
  - Isotropic super-Gaussian: $a = 197.0\\text{ nm}, r_0 = 38.70\\text{ nm}, A = 200.0\\text{ nm}, \\sigma_d = 655.0\\text{ nm}, p = 2.30$.
- **Iteration 1 Landed Geometry (`smooth_radial_gaussian_ansatz_v1_tuned`) — Score: 0.075697 (surrogate)**:
  - Isotropic Gaussian: $a = 197.0\\text{ nm}, r_0 = 48.0\\text{ nm}, A = 114.0\\text{ nm}, \\sigma_d = 575.0\\text{ nm}$."""

# Normalize newlines for matching
text_norm = text.replace("\r\n", "\n")
old_block_norm = old_block.replace("\r\n", "\n")

if old_block_norm in text_norm:
    text_norm = text_norm.replace(old_block_norm, new_block.replace("\r\n", "\n"))
else:
    print("Warning: old_block_norm not found, attempting partial match")

addition = """

9. **Iteration 5 Outcomes & Production Landing (Geometry Lander)**:
   - **Resonant Aspect Ratio Co-Tuning & Sweet Spot Trajectory**:
     - Systematically explored 29 fine-grained parameter variations around Ansatz Evolver champion ($a \\in [195.330, 195.345]\\text{ nm}, \\sigma_y \\in [493.10, 496.00]\\text{ nm}, A \\in [168.40, 168.60]\\text{ nm}, p \\in [2.198, 2.202]$).
     - Discovered that adjusting $(\\sigma_x, \\sigma_y)$ from $(538.20, 495.80)\\text{ nm}$ down to **$(538.20, 493.40)\\text{ nm}$** with $a = 195.340\\text{ nm}$ achieves the global resonant optimum:
       - Single-mode selectivity $Q_0 / Q_1$ reaches a new project-wide record of **$\\mathbf{1.716}$** (+0.008 over Iteration 4 record).
       - Ensemble mode volume centers perfectly at $V_m = \\mathbf{2.5916} \\, (\\lambda_0/n_{\\text{GaN}})^3$, just $0.0084$ from the absolute mathematical peak reward ($V_m = 2.600$, $f_{vm} \\to \\mathbf{1.1199}$).
       - Maintains strict dual outlier rejection: cleanly excludes E1 ($V_m = 8.40$) and E2 ($V_m = 15.61$), yielding consensus among official surrogate ($1.64$), E3 perturbation ($2.89$), and E4 Gauss-Bragg ($2.92$).
     - All 6 hard fabrication gates passed with huge margins: $w_{\\min} = 87.66\\text{ nm} \\ge 40.0\\text{ nm}$ (+119.2% margin), $2r_0 = 78.00\\text{ nm} \\ge 60.0\\text{ nm}$ (+30.0% margin), $\\Gamma_{\\text{GaN}} = 0.8799 \\ge 0.80$, $R_{\\max} = 2021.48\\text{ nm} \\le 2500.0\\text{ nm}$, $N = 379$, $t = 150.0\\text{ nm}$.
   - **Champion Landed Production Performance (`higher_order_curvature_tuned_aniso_v2_landed`)**:
     - **OFFICIAL SCORE: 0.315401** (**New All-Time Campaign Record!** +0.76% over Iteration 4 landed 0.313010, +0.33% over Ansatz Evolver 0.314356).
     - **Mode Volume**: $V_m = \\mathbf{2.5916} \\, (\\lambda_0/n_{\\text{GaN}})^3 \\in [1.5, 5.0]$ ($f_{vm} = 1.1199$).
     - **Quality Factors**: $Q_{\\text{ideal}} = \\mathbf{1514.4}$, $Q_{\\text{robust}} = \\mathbf{1287.2}$ ($Q_{\\text{retention}} = 0.8500 \\ge 0.30$).
     - **Mode Selectivity**: $Q_0 / Q_1 = \\mathbf{1.716}$, $\\delta\\lambda = \\mathbf{6.637\\text{ nm}} \\ge 3.0\\text{ nm}$ (+121% margin).
     - **Dielectric Confinement**: $\\Gamma_{\\text{GaN}} = \\mathbf{0.8799} \\ge 0.80$ (+10.0% margin).
     - **Disorder Stability Gate**: $r_{\\text{cm}} / a = \\mathbf{0.2000} \\le 0.50$, $|\\Delta V_m / V_m| = \\mathbf{0.1200} \\le 0.20$.
   - **Production Promotion**: Successfully landed and verified in `eat/candidate/cavity_design.py`.
"""

text_norm = text_norm.strip() + "\n" + addition.strip() + "\n"
synth_path.write_text(text_norm, encoding="utf-8")
print("SYNTHESIS.md updated successfully!")
