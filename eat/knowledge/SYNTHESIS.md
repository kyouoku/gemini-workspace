# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 3 Active (`surrogate_v3.1`, strict mode-degeneracy checks, FDTD rank correlation `ρ_S = 0.90`)**:
> Prior legacy-ensemble synthesis (`Iterations 1–13`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md). Structured hypotheses with epoch tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Current Champion & Score Decomposition (Iteration 14 — `SCORE = 0.387891`)

| Metric | Champion Value (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :--- |
| **`SCORE` (Epoch 3)** | **`0.387891`** | Maximize | **`+123.4%` breakthrough** over Iteration 13 champion (`0.173643`) |
| **`V_m / (λ_0 / n)^3`** | **`4.9869`** | **`[1.5, 5.0]`** | **SOLVED**: Fully unlocks $f_{vm} = 1.000$ (escapes the $-78\%$ penalty of $V_m \approx 23$) |
| **`Q_ideal` / `Q_robust` (`σ = 3 nm`)** | `416.76` / `296.75` | Maximize | Solid baseline in compact localized regime; headroom exists via cladding halo matching |
| **`Q_retention`** | **`0.7120`** | `≥ 0.30` | **`+137.3%` safety margin**; immune to order-statistics cliff |
| **`r_cm / a` (centroid drift)** | **`0.0140`** | `≤ 0.50` | **`+97.2%` safety margin**; deep multi-ring core pinning eliminates transverse drift |
| **`Q_0 / Q_1` & `Δλ`** | **`7.716`** & **`14.35 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **SOLVED**: Elliptical core ($\eta = 1.12$) lifts spatial degeneracy ($+54\%$ and $+378\%$ margins) |
| **`Γ_GaN`** | `0.7689` | `≥ 0.80` | High dielectric confinement; bounded near $\sim 0.77\text{--}0.79$ under thin-slab physics |
| **Fabrication Gates** | `w_min = 86.13 nm`, `2r_0 = 78.56 nm`, `N = 661` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm`, `D ≤ 5 μm` | **100% Passing** with $+115\%$ wall margin and uniform $r_0 = 39.28\text{ nm}$ |

---

## 2. Strategic Breakthroughs & Key Architectural Insights

1. **Escaping the Delocalized Super-Gaussian Plateau**:
   - The primary bottleneck of Iterations 12–13 was the trade-off of high $Q$ ($~2000$) against an inflated mode volume ($V_m \approx 23$), which incurred an inverse penalty $f_{vm} = 5.0 / 22.96 = 0.218$ (forfeiting $78\%$ of the score).
   - Confining the mode envelope into $V_m = 4.9869 \in [1.5, 5.0]$ multiplies the effective volume reward by **`~4.6×`**, delivering a massive net score leap.

2. **$C^2$-Smooth Apodization Eliminates Gibbs Light-Cone Coupling**:
   - Discontinuous higher-order derivatives at the core boundary $R_c$ scatter spatial frequencies into the light cone ($|\mathbf{k_\parallel}| < k_0$).
   - Enforcing $u(R_c) = u'(R_c) = u''(R_c) = 0$ via a $C^2$ polynomial $(1 - \xi^2)^3$ reduces the light-cone overlap (`fft_lc_frac = 0.092265`), lifting $Q_{\text{ideal}}$ to $416.76$ with high disorder retention ($0.7120$).

3. **Anisotropic Symmetry-Breaking is Mandatory for Single-Mode Operation**:
   - A triangular lattice has intrinsic $C_{6v}$ symmetry, forcing degenerate $p_x, p_y$ fundamental modes ($Q_0 / Q_1 = 1.0$) in isotropic cavities.
   - Elliptical core scaling ($\eta = 1.12$) breaks spatial degeneracy, yielding $Q_0 / Q_1 = 7.716 \ge 5.0$ and $\Delta\lambda = 14.35\text{ nm} \ge 3.0\text{ nm}$.

---

## 3. High-Leverage Strategic Directions for Iteration 15+

1. **High-Leverage Direction A — 3D FDTD Maxwell Ground-Truth Validation**:
   - Before trusting surrogate gains further, benchmark `adiabatic_c2_compact_taper_opt_v1` (`cavity_design.py`) in full-wave 3D FDTD via Meep (`sim_runs/20261030-07-eat-fdtd-validation-harness/`) to verify $Q_{\text{ideal}}$, mode splitting $\Delta\lambda$, and radiation loss channels under full vectorial Maxwell equations.

2. **High-Leverage Direction B — Apodized Cladding & Halo Impedance Matching**:
   - With $V_m \approx 4.98$ firmly locked, the next primary frontier is increasing $Q_{\text{ideal}}$ from $416 \to >1000$.
   - Investigate multi-scale halo phase-matching rings outside $R_c = 1050\text{ nm}$ to suppress the remaining $9.2\%$ light-cone fraction (`fft_lc_frac`) down to $< 4.0\%$.

3. **High-Leverage Direction C — Dielectric Confinement ($\Gamma_{\text{GaN}}$) Co-Optimization**:
   - Explore fine-grained vertical slab profile adjustments and hole radius modulation to nudge $\Gamma_{\text{GaN}}$ from $0.7689$ toward the $0.80$ milestone target while maintaining $w_{\min} \ge 40.0\text{ nm}$.
