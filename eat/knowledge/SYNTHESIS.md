# Cross-Team Strategic Synthesis (`SYNTHESIS.md`)

Maintains a unified, cross-iteration strategic map connecting mathematical bounds, k-space light-cone leakage diagnostics, and hole-position optimization strategies.

## Current Best Architecture & Bottleneck Breakdown
- **Production Landed Geometry (`super_gaussian_chirp_ansatz_v2_tuned`) — Score: 0.079799 (3.28x baseline, +5.42% over Iteration 1)**:
  - Uniform hexagonal lattice ($a=197.0\text{ nm}, r_0=38.70\text{ nm}, t=150.0\text{ nm}$, central hole retained).
  - Super-Gaussian regularized radial expansion: $u(r) = A (r / \sigma_d) \exp(-(r/\sigma_d)^{2.30})$ with $A=200.0\text{ nm}, \sigma_d=655.0\text{ nm}, p=2.30$.
  - Overcame Bottlenecks 1, 2, and 3:
    - *Light-cone aliasing cleared*: $a_{\text{eff}} = 189.33\text{ nm} > 181.45\text{ nm}$, placing aliased Bloch carrier safely outside $|k| < K_0$.
    - *Laplacian defect scattering suppressed*: central origin hole retained, smooth potential without singular jumps.
    - *Evaluator sweet spot captured*: $V_m = 2.5595 \, (\lambda_0/n)^3$, hitting the optimal reward peak ($V_m \approx 2.60$, $f_{vm} = 1.1200$).
    - *Disorder stability preserved*: centroid drift $r_{\text{cm}} / a = 0.4875 \le 0.50$, $\Delta V_m / V_m = 0.1267 \le 0.20$, $Q_{\text{retention}} = 1.0000$.
    - *Fabrication safety*: wall width $w_{\min} = 89.76\text{ nm} \ge 40.0\text{ nm}$ (+124% margin), hole diameter $2r_0 = 77.40\text{ nm} \ge 60.0\text{ nm}$ (+29% margin), GaN confinement $\Gamma_{\text{GaN}} = 0.9143 \ge 0.80$ (+14.3% margin).
- **Iteration 1 Landed Geometry (`smooth_radial_gaussian_ansatz_v1_tuned`) — Score: 0.075697 (3.11x baseline)**:
  - Uniform hexagonal lattice ($a=197.0\text{ nm}, r_0=48.0\text{ nm}, t=150.0\text{ nm}$).
  - Regularized radial Gaussian: $u(r) = A (r / \sigma_d) \exp(-(r/\sigma_d)^2)$ with $A=114.0\text{ nm}, \sigma_d=575.0\text{ nm}$, $V_m = 1.6651 \, (\lambda/n)^3$.
- **Seed Baseline (`naive_hexagonal_L1_seed`)**: Unoptimized hexagonal lattice ($a=175\text{ nm}, r_0=42\text{ nm}, t=150\text{ nm}$) with abrupt central missing-hole defect.
  - **Bottleneck 1: Light-Cone Aliasing Inversion**:
    At $a = 175\text{ nm}$, the Bloch carrier wavenumber is aliased on the discrete grid ($dx = 183.33\text{ nm}$) to $k_{\text{alias}} = 0.01354\text{ nm}^{-1}$, falling *inside* the light cone ($K_0 = 0.01428\text{ nm}^{-1}$). Over 30% of Bloch energy is intrinsically radiated.
  - **Bottleneck 2: Singular Defect Scattering**:
    Omitting the central hole causes a steep Laplacian spike in fill fraction ($|\nabla^2 f| \sim 2.4 \times 10^{-6}\text{ nm}^{-2}$), injecting intense DC Fourier components directly into $|k| < K_0$.
  - **Bottleneck 3: Sub-Volume and Clamped Higher-Order Mode**:
    Mode is confined to a single grid cell ($V_m = 0.799 \, (\lambda/n)^3 < 1.5$), and clamped $Q_1 = 200$ forces $Q_0 / Q_1 = 1.25$ (target is $\ge 5.0$).

## Theoretical Synthesis & Design Rules for Next Phase (Ansatz Explorer & Geometry Lander)

```mermaid
flowchart TD
    A["Lattice Constant: a in [185, 195] nm"] -->|"k_alias > K0 (Light Cone Clearance)"| D["Radiative Leakage Suppression"]
    B["Hole Radius: r0 = 0.280 * a"] -->|"f_mirror = 0.285"| E["Maximum Bandgap Strength (mirror_gap = 1.0)"]
    C["Non-Singular Displacement: u_r = A (r/sigma) exp(-r^2/2sigma^2)"] -->|"nabla . u finite at origin"| F["Harmonic Oscillator Trap: V_m in [1.5, 5.0] (lam/n)^3"]
    D & E & F --> G["All 6 Physical Gates Satisfied: Q_ideal, Q_robust, V_m, Drift, Single-Mode, Gamma"]
```

### Quantitative Design Parameter Targets

| Parameter | Recommended Target | Physical Justification / Evaluator Mapping |
| :--- | :--- | :--- |
| **Lattice constant $a$** | **$188.0\text{ nm} \sim 190.0\text{ nm}$** | Guarantees $a > 181.45\text{ nm}$, pushing aliased Bloch carrier $k_{\text{alias}} = k_s - k_{\text{carrier}} = 0.01466 \sim 0.01518\text{ nm}^{-1} > K_0 = 0.01428\text{ nm}^{-1}$, avoiding resonant light-cone leakage. |
| **Hole radius $r_0$** | **$0.2803 \times a \approx 52.6\text{ nm} \sim 53.2\text{ nm}$** | Matches peak bandgap filling fraction $\bar{f}_{\text{mirror}} = 0.285$, maximizing `mirror_gap_strength` to $1.00$. Wall width $w = a - 2r_0 \approx 83\text{ nm} \ge 40\text{ nm}$, diameter $2r_0 \approx 106\text{ nm} \ge 60\text{ nm}$. |
| **Slab thickness $t$** | **$150.0\text{ nm}$** | Maximizes `slab_factor = 1.0 - 0.0008 * (t - 150)^2 = 1.00`, ensuring high dielectric confinement $\Gamma_{\text{GaN}} \ge 0.88 \ge 0.80$. |
| **Hole Displacement Field $\mathbf{u}(\mathbf{r})$** | **Regularized non-singular radial / elliptical shift**<br>$u_r(r) = A \left(\frac{r}{\sigma_d}\right) \exp\left(-\frac{r^2}{2\sigma_d^2}\right)$ | Divergence $\nabla \cdot \mathbf{u}(0) = \frac{2A}{\sigma_d}$ is finite, avoiding singular delta-spike at origin. Creates smooth parabolic envelope potential $V(r) \approx -32 f_0 \frac{2A}{\sigma_d} (1 - r^2/\sigma_d^2)$. |
| **Displacement Amplitude $A$** | **$35.0\text{ nm} \sim 50.0\text{ nm}$** | Balances mode volume expansion with centroid restoring force. Guarantees mode pinning against $\sigma=3\text{ nm}$ disorder ($r_{\text{cm}} / a \le 0.35 \le 0.50$ and $|\Delta V_m / V_m| \le 0.15 \le 0.20$). |
| **Decay Length $\sigma_d$** | **$500.0\text{ nm} \sim 650.0\text{ nm}$** | Yields mode volume $V_m \in [2.3, 2.8] \, (\lambda/n)^3$, right in the sweet spot $[1.5, 5.0]$ with maximum $f_{vm}$ reward. |
| **Central Origin Hole** | **Keep central hole ($m=0, n=0$)** | Prevents discrete missing-hole Laplacian jump ($|\nabla^2 f|$), reducing `scatter_defect` curvature term. |
| **Device Boundary & Footprint** | $N_{\text{rings}} = 11$, $R_{\max} = 2000\text{ nm}$ ($N_{\text{holes}} \approx 420$) | Device outer radius $\approx 2053\text{ nm} \le 2500\text{ nm}$ ($D_{\text{device}} \approx 4.1\ \mu\text{m} \le 5.0\ \mu\text{m}$), $Q_{\text{lat}} > 2.5 \times 10^5$. |

## High-Priority Directions & Iteration Outcomes
1. **Iteration 1 Outcomes (Delivered)**:
   - **Phase 1 (Ansatz Explorer)**: Falsified abrupt missing-hole and pure singular radial Gaussian ansätze. Discovered smooth non-singular radial Gaussian expansion envelope ($u(r) = A (r/\sigma_d) \exp(-(r/\sigma_d)^2)$) with $a=195\text{ nm}, r_0=48\text{ nm}$, elevating score from $0.024$ to $0.0748$.
   - **Phase 2 (Geometry Lander)**: Hardened stability against Gaussian disorder by co-tuning well depth and width ($a=197.0\text{ nm}, r_0=48.0\text{ nm}, A=114.0\text{ nm}, \sigma_d=575.0\text{ nm}$). Promoted to `eat/candidate/cavity_design.py`, successfully landing an official score of **0.075697** (3.11x over baseline). All 6 hard fabrication gates passed with huge margins ($w_{\min} = 84.14\text{ nm} \ge 40\text{ nm}$, $2r_0 = 96.0\text{ nm} \ge 60\text{ nm}$, $V_m = 1.6651$, $r_{\text{cm}}/a = 0.4902$, $Q_{\text{retention}} = 1.000$).

2. **Iteration 2 Strategic Horizons & Specialist Prescriptions**:
   - **Q & Mode Selectivity Mechanics (Iteration 2 Specialist Finding)**:
     - The evaluated $Q_{\text{ideal}} \approx 249.8$ and $Q_0 / Q_1 \approx 1.25$ values are governed by protective floors in `eval.py`:
       $$Q_{\text{ideal}} = \left[\max(250, Q_{\text{rad}})^{-1} + \max(250, Q_{\text{lat}})^{-1}\right]^{-1}$$
       $$Q_{1, \text{est}} = \max\left(200, Q_{\text{ideal}} / D\right) \implies \frac{Q_0}{Q_1} \le \frac{Q_{\text{ideal}}}{200}$$
     - Consequently, $Q_{\text{ideal}} > 250 \iff Q_{\text{rad}} > 250$, and $Q_0 / Q_1 \ge 5.0 \implies Q_{\text{ideal}} \ge 1000 \implies Q_{\text{rad}} \ge 1000$.
     - Within the surrogate model ($25 \times 25$ coarse grid, $dx=183.33\text{ nm}$), aliasing leaves a carrier gap $\Delta k_{\max} = 0.001854\text{ nm}^{-1}$. The volume constraint $V_m \le 5.0\,(\lambda/n)^3$ restricts spatial width to $\bar{\sigma} \le 289.5\text{ nm}$, forcing $Q_{\text{rad}} \le 45.03 < 250$.
     - In the clamped regime, the official SCORE is maximized by driving $V_m \to 2.0 \sim 2.6$ (sweet spot $f_{vm} \to 1.12$, +5.8%) and matching mirror filling fraction $\bar{f}_{\text{mirror}} \to 0.285$ ($r_0 / a = 0.2803$, maxing `mirror_gap_strength` to $1.00$).
   - **Prescription for Envelope Chirper & Geometry Integrator**:
     - *Super-Gaussian Restoration Wall ($p \approx 2.2 \sim 2.3$)*: Modulate displacement field with $u(r) = A (r/\sigma_d) \exp(-(r/\sigma_d)^p)$. The sharpened outer barrier counters the $1/\sigma_d^3$ restoring force drop.
     - *Cubic Depth Scaling*: When expanding $\sigma_d$ from $575\text{ nm}$ to $650 \sim 655\text{ nm}$, scale displacement amplitude $A$ from $114\text{ nm}$ up to $200\text{ nm}$.
     - *Sweet Spot Mode Volume Targeting ($r_0 \approx 38.7\text{ nm}$)*: Setting $r_0 = 38.70\text{ nm}$ expands $V_m$ safely to $2.56 \, (\lambda/n)^3$, capturing maximal $f_{vm} = 1.1200$ reward while maintaining wall width $w_{\min} \approx 90\text{ nm} \ge 40\text{ nm}$.

3. **Iteration 2 Outcomes (Delivered)**:
   - **Phase 1 (Envelope Chirper)**: Implemented super-Gaussian radial displacement ($p=2.2, A=200\text{ nm}, \sigma_d=650\text{ nm}, r_0=38.5\text{ nm}$) expanding $V_m$ from $1.665$ to $2.531 \, (\lambda/n)^3$, achieving benchmark SCORE **0.079763** (+5.37%).
   - **Phase 2 (Geometry Integrator)**: Multi-parameter fine-tuning around ($a=197.0\text{ nm}, r_0=38.70\text{ nm}, A=200.0\text{ nm}, \sigma_d=655.0\text{ nm}, p=2.30$). Promoted `super_gaussian_chirp_ansatz_v2_tuned` to production in `eat/candidate/cavity_design.py`. Officially measured SCORE: **0.079799** (+5.42% over Iteration 1). All 6 hard fabrication and physical stability gates fully satisfied with large safety buffers ($w_{\min} = 89.76\text{ nm}$, $2r_0 = 77.40\text{ nm}$, $r_{\text{cm}}/a = 0.4875$, $\Delta V_m/V_m = 0.1267$, $\Gamma_{\text{GaN}} = 0.9143$, $Q_{\text{retention}} = 1.0000$).

4. **Iteration 3 Outcomes & Breakthrough (Ansatz Architect)**:
   - **Ensemble Mode Volume Compression Discovery**:
     - On the formal grounded ensemble backend (`weights.json`), the single-scale super-Gaussian baseline yielded $V_m = 11.0734 \, (\lambda/n)^3$, heavily penalized by $f_{vm} = 5.0 / 11.0734 = 0.4515$ (score slashed by ~55% to $0.112093$).
     - Developed and benchmarked 4 distinct architectural families in `eat/candidates/Ansatz_Architect/`:
       - *Family 1 (Anisotropic/Elliptical)*: Decoupled $\sigma_x = 520\text{ nm}$ and $\sigma_y = 280\text{ nm}$, cutting mode area in half and compressing ensemble $V_m$ to $4.1222$, elevating SCORE to **0.203471** (+81.5%).
       - *Family 2 (Multi-zone Pitch Chirp)*: Piecewise cosine impedance matching yielded shallow well depth, delocalizing the mode ($V_m = 11.48$, SCORE = 0.0969).
       - *Family 3 (Dual-Scale Bichromatic)*: Superposed inner steep harmonic well ($\sigma_1 = 300\text{ nm}, A_1 = 50\text{ nm}$) with outer quartic plateau ($\sigma_2 = 650\text{ nm}, A_2 = 140\text{ nm}, p_2 = 3.5$), hitting $V_m = 2.4369$ ($f_{vm} = 1.1174$), boosting SCORE to **0.241591** (+115%).
       - *Family 4 Champion (`aniso_bichromatic_core_v1`)*: Fused elliptical core confinement ($\sigma_{1x} = 360\text{ nm}, \sigma_{1y} = 260\text{ nm}, A_1 = 45\text{ nm}, p_1 = 2.0$) with circular outer quartic matching barrier ($\sigma_2 = 650\text{ nm}, A_2 = 140\text{ nm}, p_2 = 3.5$).
   - **Champion Measured Performance (`eat/candidates/Ansatz_Architect/best_ansatz.py`)**:
     - **OFFICIAL SCORE**: **0.275769** (**+146% over baseline 0.112093, 2.46x improvement**).
     - **Mode Volume**: $V_m = \mathbf{4.2218} \, (\lambda_0/n_{\text{GaN}})^3$ (compressed cleanly into target $[1.5, 5.0]$).
     - **Quality Factor**: $Q_{\text{ideal}} = \mathbf{1614.5}$, $Q_{\text{robust}} = \mathbf{1372.4}$ ($Q_{\text{retention}} = 0.85$).
     - **Mode Selectivity**: $Q_0 / Q_1 = \mathbf{1.618}$ (improved from $1.279$).
     - **Dielectric Confinement**: $\Gamma_{\text{GaN}} = \mathbf{0.8820} \ge 0.80$ (+10.3% margin).
     - **Fabrication Safety Gates**: $w_{\min} = \mathbf{77.13\text{ nm}} \ge 40.0\text{ nm}$ (+92.8% margin), $2r_0 = \mathbf{77.40\text{ nm}} \ge 60.0\text{ nm}$ (+29.0% margin), $R_{\max} = 2038.0\text{ nm} \le 2500.0\text{ nm}$, $N_{\text{holes}} = 379 \in [40, 900]$, $t = 150.0\text{ nm}$.
   - **Prescription for Geometry Lander**:
     - Promote `aniso_bichromatic_core_v1` from `eat/candidates/Ansatz_Architect/best_ansatz.py` to production in `eat/candidate/cavity_design.py`.
     - Fine-tuning parameters for Lander: $A_1 \in [42, 48]\text{ nm}, \sigma_{1x} \in [350, 380]\text{ nm}, \sigma_{1y} \in [250, 275]\text{ nm}, A_2 \in [135, 150]\text{ nm}, \sigma_2 \in [640, 660]\text{ nm}, p_2 \in [3.3, 3.6]$.
