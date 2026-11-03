# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 3 Active (`surrogate_v3.1`, strict mode-degeneracy checks, FDTD rank correlation `ρ_S = 0.90`)**:
> Prior legacy-ensemble synthesis (`Iterations 1–13`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md). Structured hypotheses with epoch tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Current Champion & Score Decomposition (Iteration 15 — `SCORE = 0.416487`)

| Metric | Champion Value (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :--- |
| **`SCORE` (Epoch 3)** | **`0.416487`** | Maximize | **`+7.37%` breakthrough** over Iteration 14 champion (`0.387891`) |
| **`V_m / (λ_0 / n)^3`** | **`4.9983`** | **`[1.5, 5.0]`** | **SOLVED**: Pinned inside target window ($f_{vm} = 1.000$, unpenalized) |
| **`Q_ideal` / `Q_robust` (`σ = 3 nm`)** | `469.49` / `329.13` | Maximize | **`+12.65%` and `+10.91%` gains** via multi-scale halo impedance matching |
| **`Q_retention`** | **`0.7011`** | `≥ 0.30` | **`+133.7%` safety margin**; highly robust across 8-seed MC perturbations |
| **`r_cm / a` (centroid drift)** | **`0.0145`** | `≤ 0.50` | **`+97.1%` safety margin**; deep multi-ring core pinning eliminates transverse drift |
| **`Q_0 / Q_1` & `Δλ`** | **`6.240`** & **`15.30 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **SOLVED**: Elliptical core ($\eta = 1.12$) lifts spatial degeneracy ($+25\%$ and $+410\%$ margins) |
| **Light-Cone Leakage (`fft_lc_frac`)** | **`0.088669`** | Minimize | **`-3.90%` reduction** over Iteration 14 baseline (`0.092265`) |
| **`Γ_GaN`** | `0.7633` | `≥ 0.80` | High dielectric confinement; bounded near $\sim 0.76\text{--}0.78$ under thin-slab physics |
| **Fabrication Gates** | `w_min = 86.83 nm`, `2r_0 = 78.56 nm`, `N = 661` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm`, `D ≤ 5 μm` | **100% Passing** with $+117.1\%$ wall margin and uniform $r_0 = 39.28\text{ nm}$ |

---

## 2. Strategic Breakthroughs & Key Architectural Insights

1. **Escaping the Delocalized Super-Gaussian Plateau (Iteration 14)**:
   - Escaping the $V_m \approx 23$ delocalized basin to $V_m = 4.9869 \in [1.5, 5.0]$ eliminated the $-78\%$ inverse volume penalty, multiplying volume reward by $4.6\times$ and boosting score from $0.174 \to 0.388$.

2. **$C^2$-Smooth Apodization Eliminates Gibbs Light-Cone Coupling (Iteration 14)**:
   - Enforcing $u(R_c) = u'(R_c) = u''(R_c) = 0$ via a $C^2$ polynomial $(1 - \xi^2)^3$ eliminated Gibbs boundary step discontinuities in the second derivative, suppressing spatial Fourier leakage into radiation modes.

3. **Anisotropic Symmetry-Breaking is Mandatory for Single-Mode Operation (Iterations 14–15)**:
   - Triangular $C_{6v}$ symmetry pins orthogonal dipoles at equal frequencies ($Q_0 / Q_1 = 1.0$).
   - Elliptical coordinate scaling ($\eta = 1.12$) consistently splits spatial dipoles ($Q_0 / Q_1 = 6.240 \ge 5.0$, $\Delta\lambda = 15.30\text{ nm} \ge 3.0\text{ nm}$).

4. **Multi-Scale Transition Apodization & Halo Impedance Matching (Iteration 15 Breakthrough)**:
   - The primary loss channel limiting $Q$ in compact cavities ($V_m \le 5.0$) is out-of-plane radiation leakage into the continuum light cone ($|\mathbf{k_\parallel}| < k_0$).
   - Introducing an exterior $C^2$-continuous impedance-matching halo ($u_{\text{halo}}(\tau) = A_{\text{halo}} \sin^3(\pi\tau)$ in $r_{\text{sc}} \in [1050, 1350]\text{ nm}$) bridges the localized core mode to the surrounding unperturbed Bragg reflector.
   - Suppresses `fft_lc_frac` from $0.092265 \to 0.088669$, lifting $Q_{\text{ideal}}$ to $469.49$ (+12.65%) and advancing `SCORE` to $0.416487$ (+7.37%).

---

## 3. High-Leverage Strategic Directions for Iteration 16+

1. **High-Leverage Direction A — 3D FDTD Maxwell Ground-Truth Validation**:
   - Benchmark `multiscale_transition_apodized_halo_v1` (`cavity_design.py`) in full-wave 3D FDTD via Meep (`sim_runs/20261030-07-eat-fdtd-validation-harness/`) to verify $Q_{\text{ideal}}$, mode splitting $\Delta\lambda$, and radiation loss channels under full vectorial Maxwell equations.

2. **High-Leverage Direction B — Multi-Zone Destructive Fourier Phase Inversion**:
   - Investigate a segmented exterior transition profile: an inner positive halo ($r_{\text{sc}} \in [1050, 1250]\text{ nm}$) paired with an isolated negative phase-inversion ring at $r_{\text{sc}} \in [1250, 1400]\text{ nm}$. This targets destructive interference of radiation modes to push `fft_lc_frac` below $0.05$ while avoiding core dilution.

3. **High-Leverage Direction C — Cladding Hole-Radius Apodization**:
   - Test adiabatic modulation of hole diameters in the outer mirror rings (e.g. $r_{\text{mirror}} = 39.0 \to 41.5\text{ nm}$) to expand the photonic bandgap stopband and reduce lateral penetration depth, while preserving lithographic wall thickness $w_{\min} \ge 40.0\text{ nm}$.
