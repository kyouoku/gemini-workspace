# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md). Epoch-3 scores (`0.416487`) score only `0.010644` under v4.

---

## 1. Current Champion & Score Decomposition (Iteration 18 — `SCORE = 1.590301`)

| Metric | v4 Baseline (Epoch-3) | Iter 17 Champion | Iter 18 Champion (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `0.010644` | `1.572325` | **`1.590301`** | Maximize | **`149.41x` over v4 baseline** (`+1.14%` over Iter 17) |
| **`Q_ideal`** | `125.34` | `9,835.42` | **`9,852.97`** | `5e4–2e5` | **`Q_rad` = `37,637.9` (`+14.3%`)**; **`Q_lat`-limited (`13,347.0`)** |
| **`Q_robust` (`σ = 3 nm`)** | `123.87` | `4,123.61` | **`4,190.56`** | `≥ 1.5e4` | **`+1.62%` over Iter 17**; `3.58x` shy of `1.5e4` target |
| **`Q_retention`** | `0.9882` | `0.4193` | **`0.4253`** | `≥ 0.30` | **PASS** (`+41.8%` margin; smooth across `±0.05 nm` & 5-axis corners) |
| **`V_m / (λ_0 / n)^3`** | `25.8932` | `2.0151` | **`2.0441`** | **`[1.5, 5.0]`** | **SOLVED**: Centered inside `[1.5, 5.0]` window |
| **`dVm_rel` / `cm_drift/a`** | `0.0242` / `0.1442` | `0.0574` / `0.1984` | **`0.0786` / `0.2307`** | `≤ 0.20` / `≤ 0.50` | **PASS**: Both well inside target gates |
| **`Q_0 / Q_1` & `Δλ`** | `1.265` & `4.781 nm` | `17.356` & `11.373 nm` | **`17.245` & `11.713 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **SOLVED**: `41/41` stress-test cliff-free (`Δλ ≥ 11.605 nm`) |
| **`λ_0` (`detuning`)** | `411.94 nm` (`28.06 nm`) | `441.496 nm` (`1.496 nm`) | **`441.804 nm` (`1.804 nm`)** | `440.0 nm` | **HEADROOM**: Held safely above `~441.36 nm` secondary-mode crossing |
| **`Γ_GaN`** | `0.6409` | `0.8071` | **`0.8074`** | `≥ 0.80` | **SOLVED**: Cleared `≥ 0.80` gate (`+0.0074` margin) |
| **Fabrication & Trust Region** | `w_min = 86.8 nm`, `N = 559` | `w_min = 49.12 nm`, `N = 790` | **`w_min = 48.93 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 65.56 nm`, `t = 160 nm`, `R_max = 2105.549 nm` `±4.754 nm` gap, `in_domain`) |

---

## 2. Verified Evaluator v4 Architecture & Pareto Frontier Map (Epoch 7, Iteration 18)

1. **Promoted Family — Cross-Synthesized Deep $C_{2v}$ Co-Scaled `n=7` L3 (`c2v_scaled_deep_n7_l3_v1`, `SCORE = 1.590301`)**:
   - Synthesizes `Deep_C2v_Qrad_Robust_Optimizer`'s unlocked 2D $C_{2v}$ core/barrier orbits (`dx_3_05=1.20`, `dy_1_35=0.699`, `dy_2_40=2.233`, `dy_3_35=-1.20`, `n=5,6` inward matching; `deep_c2v_qrad_robust_v1`, `SCORE = 1.587150`, `Q_rad = 40,336.5`, `42/42` pass) with `Bandgap_Qlat_Scaling_Explorer`'s upward `(r0/a, a)` co-scaling (`r0/a = 0.23350`, `a = 140.386 nm`, `r0 = 32.7801 nm`), `n=7` outer transition-shell matching (`dy_7 = -0.4, -0.5, -0.4`, `dy_5_35 = -0.5`), symmetric `N = 790` shell-gap centering (`R_max = 2105.549 nm`, `±4.754 nm`), and barrier re-balancing (`dy_1_05 = 7.308`, `dy_2_10 = 5.054`, `dy_3_15 = -11.250 nm`).
   - Passes **41/41** neighborhood, manufacturing-tolerance (`r0/a ± 0.05 nm`), and 5-axis combined corner stress tests (`min Δλ = 11.605 nm`, `min Q_ret = 0.3442`, `SCORE = [1.4741, 1.5910]`).
2. **Deeper-Bandgap High-`Q_lat` / High-`Q_ret` Branch (`Bandgap_Qlat_Scaling_Explorer/best_ansatz.py`, `SCORE = 1.584193`)**:
   - Co-scaled `r0/a = 0.23574` (`a = 140.81 nm`, `r0 = 33.195 nm`) + `n=5..7` matching + 8-hole axial taper achieves higher `Q_lat = 14,735.6` (`Q_ret = 0.4296`, `Δλ = 12.032 nm`), and `r0/a = 0.2378–0.260` scales `Q_lat` up to `55,769` (`best_7a.py`: `Q_lat = 18,085.7`, `Q0/Q1 = 19.63`, `SCORE = 1.559494`).
   - **Critical Phase 2 Finding**: `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (`r0/a = 0.23574`) passed 18/18 single-axis checks but collapsed on the combined 5-axis corner `band_corner_cliff` (`Δλ = 12.032 -> 0.698 nm`, `SCORE = 0.615442`), showing that upward `r0/a` co-scaling without core re-buffering narrows multi-axis corner margin.
3. **Smooth-Envelope High-Retention L3–L5 (`High_Q_Robust_Architect/best_ansatz.py`, `SCORE = 1.500888`) & Topological Soliton (`Envelope_Topology_Architect/best_ansatz.py`, `SCORE = 1.037057`)**:
   - Windowed exponential Bloch-tail (`Q_retention = 0.4719`, `dVm_rel = 0.0489`, `Q_lat = 16,607.5`) and anisotropic `sech` phase-slip soliton (`Q_retention = 0.8644`, `cm_drift/a = 0.0379`, `w_min = 128.13 nm`, `TR = boundary`) remain the top orthogonal Pareto benchmarks for disorder stability.
4. **Evaluator Characterization Insights (Epoch 7)**:
   - Under Evaluator v4, `SCORE` strongly rewards simultaneous `Q_robust` and `Q_retention`, penalizing `Q_ideal` / `Q_lat` gains (`13,123` / `21,364` in `p3a_r32.55_a140.2_s1.0`) when `Q_retention` drops (`0.3387`, `SCORE = 1.543161`).
   - Exact-zero displacement steps (`dx_3_15`, `dx_2_20`, `dx_0_10` at `±0.05 nm`) and odd half-hundredth pitch increments (`da = ±0.005, ±0.015, ±0.035 nm`) exhibit discrete MC-bin `Q_robust` steps while `Q_ideal` and `Δλ` remain smooth; candidates must be audited across both dense `da` steps and 5-axis corners.

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 19

1. **Bottleneck 1 — Breaking the `Q_lat` (`13.3k`) vs. `Q_retention` (`0.425`) Pareto Wall**:
   - `c2v_scaled_deep_n7_l3_v1` has `Q_rad = 37,638` (`2.82x` `Q_lat = 13,347`), so `Q_ideal = 9,853` is `74%` limited by lateral leakage. Unoptimized `r0/a >= 0.235` lifts `Q_lat` to `17.6k–55.8k` but drops `Q_ret` (`0.339–0.375`) and shifts the `Δλ` cliff upward.
   - *Action*: Jointly optimize the full unlocked $C_{2v}$ core (`n=0..4`) + `n=5..7` transition shells at `r0/a = 0.236–0.242` with **explicit 5-axis corner guards** and **multi-point disorder regularization** to hold `Q_ret >= 0.42` and `Γ_GaN >= 0.805` while lifting `Q_lat >= 20,000` (`Q_ideal >= 13,500`, `Q_robust >= 5,700`).
2. **Bottleneck 2 — Secondary-Mode Crossing & Residual `1.804 nm` Red Detuning**:
   - The secondary-mode `Δλ ~ 1 nm` crossing sits near `λ0 ~ 441.36 nm` (`r0/a = 0.234`) and constrains pitch downscaling toward `440.0 nm`.
   - *Action*: Co-optimize `(dy_1, dy_2, dy_2_30)` together with `(a, r0)` to push the competing higher-order mode away from `440.0 nm`, eliminating the `1.80 nm` red detuning without shrinking 5-axis corner `Δλ` margin.
3. **Bottleneck 3 — Full-Wave 3D FDTD (Meep) & $\sigma = 5.0\text{ nm}$ Out-of-Sample Ground Truth**:
   - Benchmark `c2v_scaled_deep_n7_l3_v1` (`1.590301`), `deep_c2v_qrad_robust_v1` (`1.587150`), `windowed_exp_bloch_l3_v1` (`1.500888`), and `sech_soliton_phase_slip_x_v1` (`1.037057`) in 3D FDTD and multi-seed $\sigma = 3\text{–}5\text{ nm}$ MC to validate true 3D $Q$ and remove MC-bin artifacts.
