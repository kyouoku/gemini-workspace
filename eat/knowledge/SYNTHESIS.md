# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Current Champion & Score Decomposition (Iteration 21 — `SCORE = 1.627787`)

| Metric | Iter 20 Champion | Iter 21 Ph1 Best (`c2_outer_apodized`) | Iter 21 Champion (`synthesized_c2_outer_apod_c2v_n7_l3_v1`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `1.622585` | `1.625159` | **`1.627787`** | Maximize | **`+0.321%` over Iter 20** (`+0.002628` over Phase 1) |
| **`Q_ideal`** | `10,053.36` | `10,299.15` | **`10,418.84`** | `5e4–2e5` | **`Q_rad = 32,641.6`**, **`Q_lat = 15,303.6` (`+5.66%` vs Iter 20)** |
| **`Q_robust` (`σ = 3 nm`)** | `4,400.50` | `4,444.86` | **`4,468.88`** | `≥ 1.5e4` | **Implied `Q_dis = 7,825.4`** (preserved alongside `+365.5 Q_ideal`) |
| **`Q_retention`** | `0.4377` | `0.4316` | **`0.4289`** | `≥ 0.30` | **PASS** (`[0.3479, 0.4409]` across all 48 checks) |
| **`V_m / (λ_0 / n)^3`** | `2.0726` | `2.0698` | **`2.0819`** | `[1.5, 5.0]` | **SOLVED**: Centered inside `[1.5, 5.0]` |
| **`dVm_rel` / `cm_drift/a`** | `0.0931` / `0.2001` | `0.0941` / `0.2000` | **`0.1055` / `0.1930`** | `≤ 0.20` / `≤ 0.50` | **PASS**: `dVm <= 0.1921`, `cm/a <= 0.4347` across all 48 checks |
| **`Q_0 / Q_1` & `Δλ`** | `16.840` & `12.400 nm` | `17.162` & `12.625 nm` | **`16.925` & `12.732 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **48/48 CLIFF-FREE**: `Δλ ∈ [12.669, 12.790]`, `Q_0/Q_1 ∈ [16.398, 17.311]` |
| **`λ_0` (`detuning`)** | `442.741` (`2.741 nm`) | `442.690` (`2.690 nm`) | **`442.534` (`2.534 nm`)** | `440.0 nm` | Cleared `±0.05 nm` & `±0.06 nm` 5-axis corners (`[442.179, 442.896] nm`) |
| **`Γ_GaN`** | `0.8072` | `0.8072` | **`0.8068`** | `≥ 0.80` | **PASS**: `[0.8063, 0.8072]` across all 48 checks |
| **Fabrication & Trust Region** | `w_min = 48.634 nm` | `w_min = 49.258 nm` | **`w_min = 49.880 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 67.06 nm`, `t = 160 nm`, `R_max = 2119.4987 nm` `±4.7844 nm`, `in_domain`) |

---

## 2. Verified Evaluator v4 Frontier & Iteration 21 Paradigm Shift

1. **Compact $C^2$ Outer Apodization + Unlocked Core/Barrier Synthesis + Inward `dy_2_10` Buffering (`synthesized_c2_outer_apod_c2v_n7_l3_v1`, `SCORE = 1.627787`)**:
   - **Three-Stream Synthesis**: Combined `Outer_Cladding_And_Qdis_Explorer`'s compactly supported $C^2$ `(1 - u^2)_+^3` outer-transition apodization across `|n|=5..7` (`g_amp = -7.28`, `g_nc = 4.8`, `g_sn = 3.20545`, `g_sx = 4.07133`, `g_axcut = 4.6`), `Joint_Core_Barrier_Q_Optimizer`'s unlocked core/barrier Q-recovery orbits (`dx_0_3 = 19.38`, `dx_1_25 = -1.0703`, `dx_2_10 = 3.70044`, `dy_1_15 = 6.7965`, `dy_2_20 = 3.44912`, `dy_3_05 = -5.96604`, `dy_3_25 = -0.45074`, `dy_4_10 = -10.24298`), and Challenger Rank #1/#3 smooth refinements (`dy_1_25 = 9.74079`, `dy_2_30 = 3.0989`, `dy_4_20 = -3.36426`, `dy_4_30 = -0.40`).
   - **Corridor Cliff Resolution**: `OCQ`'s `dy_2_10 = 1.36 nm` sat on the `cc06` `M2` boundary (`r1_combo_v1 = 1.627194 nom` failed `cc06` at `dl = 1.14 nm`). Pulling `dy_2_10` inward (`1.36 -> 0.54 -> 0.04 nm`) inside 5-corner-guarded (`nom + cc06 + co06 + cc05 + co05`) Nelder-Mead unlocked **`48/48` audit passes** (`non_half SCORE in [1.624448, 1.630428]`, `cc06 = 1.630428`, `co06 = 1.624448`, `w_min = 49.880 nm`).
2. **Co-Scaled Low-Detuning Transfer (`d_dafc_c2_synth`, `SCORE = 1.626158`, `lam0 = 442.184 nm`)**:
   - Transferring compact $C^2$ outer apodization and unlocked core/barrier orbits onto `Detuning_And_Fill_Coscaler`'s `(a_nm = 141.02, r0_nm = 33.37, r0/a = 0.23663)` scaffold lifted `DAFC` from `1.622970` to **`1.626158`** (`cc06 = 1.627623`, `co06 = 1.623631`, `Q_rad = 35,487.2`, `detuning = 2.184 nm`).
3. **Retained Orthogonal Pareto Benchmarks & Closed Branches**:
   - **Pareto Set**: `synthesized_c2_outer_apod_c2v_n7_l3_v1` (`1.627787`, `48/48 PASS`), `d_dafc_c2_synth` (`1.626158`, `Q_rad = 35,487`, `detuning = 2.184 nm`), `c2_outer_apodized_c2v_n7_l3_v1` (`1.625159`), `joint_core_barrier_shell_c2v_n7_l3_v1` (`1.624951`), `coscaled_c2v_n7_l3_v1` (`1.622970`), and `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`, `Q_ideal = 11,009.6`, `Q_robust = 4,510.3`).
   - **Closed in Iter 21**: Non-compact Gaussian/super-Gaussian/`cos(2*theta)` outer apodization (`cc05` `M2` cliffs), `wide_core` flank tightening (`dy_1_25 <= 8.0`, `dx_1_05 <= -1.6`: `Q_dis` drop `-186 to -332`), `|n|=8` outer tails & nonzero tangential `dx` on `|n|=1..5` (even at `±0.6–1.2 nm` finite steps: `Q_dis = 5,578–6,487`), and un-buffered upward `r0_nm` expansion (`33.54–33.62`) / `a <= 140.88 nm` (`lam0 <= 441.55 nm` `M2` wall).

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 22

1. **Bottleneck 1 — Full-Wave 3D FDTD (Meep) & Out-of-Sample $\sigma = 3\text{–}5\text{ nm}$ Verification (Highest Priority)**:
   - Benchmark `synthesized_c2_outer_apod_c2v_n7_l3_v1` (`1.627787`, `w_min = 49.88 nm`), `d_dafc_c2_synth` (`1.626158`, `Q_rad = 35,487`, `lam0 = 442.184 nm`), and `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`, `Q_robust = 4,510.3`) in full 3D FDTD + multi-seed $\sigma = 3\text{–}5\text{ nm}$ Monte Carlo to verify whether Evaluator v4's zero-`dx` `Q_dis` penalty and harmonic `Q_retention` weighting match physical 3D FDTD robustness.
2. **Bottleneck 2 — Residual 5-Corner Polish (`1.627787 -> 1.6285+`)**:
   - Positive clean gradients remain in the 48-point audit (`aud_dy210+0.2 = 1.628305`, `aud_dx02+0.2 = 1.628214`, `aud_dx210+0.2 = 1.628218`, `aud_dy315-0.3 = 1.628121`, `aud_gamp-0.2 = 1.628074`, `aud_dy125+0.2 = 1.628042`) with `~0.15 nm` `dy_2_10` corner headroom (`0.04 -> -0.10 nm`) at `cc06 = 1.630428`.
3. **Bottleneck 3 — Physical `Q_ideal >= 5e4` Regime Gap**:
   - Within the `N=790` `n=7` L3 Evaluator v4 trust region, `Q_ideal` (`~10.4k–11.0k`) and `Q_robust` (`~4.47k–4.51k`) remain constrained by `Q_retention` harmonic dilution (`Q_dis ~ 7.8k`). Breaking toward `5e4` requires either substrate/airbridge 3D FDTD validation or a new topological core/envelope basin outside `n=7` L3 that simultaneously raises `Q_rad`, `Q_lat`, and `Q_dis`.
