# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Current Champion & Score Decomposition (Iteration 22 — `SCORE = 1.632149`)

| Metric | Iter 21 Champ | Iter 22 Ph1 Best (`AC2`) | Iter 22 Champion (`synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `1.627787` | `1.630716` | **`1.632149`** | Maximize | **`+0.004362` (`+0.268%`) vs Iter 21** (`+0.001433` vs Ph1) |
| **`Q_ideal`** | `10,418.84` | `10,196.66` | **`10,495.48`** | `5e4–2e5` | **`Q_rad = 33,695.5`**, **`Q_lat = 15,243.5`** |
| **`Q_robust` (`σ = 3 nm`)** | `4,468.88` | `4,436.07` | **`4,483.23`** | `≥ 1.5e4` | **Implied `Q_dis = 7,826.3`** (harmonic balance) |
| **`Q_retention`** | `0.4289` | `0.4351` | **`0.4272`** | `≥ 0.30` | **PASS** (`[0.3362, 0.4439]` across all 54 checks) |
| **`V_m / (λ_0 / n)^3`** | `2.0819` | `2.1040` | **`2.1032`** | `[1.5, 5.0]` | **SOLVED**: Centered inside `[1.5, 5.0]` |
| **`dVm_rel` / `cm_drift/a`** | `0.1055` / `0.1930` | `0.1111` / `0.1951` | **`0.1050` / `0.1981`** | `≤ 0.20` / `≤ 0.50` | **54/54 PASS**: `max dVm = 0.1701` (`-0.0220` vs Iter 21) |
| **`Q_0 / Q_1` & `Δλ`** | `16.925` & `12.732 nm` | `16.295` & `12.746 nm` | **`16.749` & `12.732 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **54/54 CLIFF-FREE**: `Δλ ∈ [12.655, 12.804]`, `Q_0/Q_1 ∈ [15.967, 17.333]` |
| **`λ_0` (`detuning`)** | `442.534` (`2.534 nm`) | `442.592` (`2.592 nm`) | **`442.599` (`2.599 nm`)** | `440.0 nm` | Cleared `±0.05 nm` & `±0.06 nm` 5-axis corners (`[442.242, 442.956] nm`) |
| **`Γ_GaN`** | `0.8068` | `0.8067` | **`0.8066`** | `≥ 0.80` | **PASS**: `[0.8062, 0.8069]` across all 54 checks |
| **Fabrication & Trust Region** | `w_min = 49.880 nm` | `w_min = 49.740 nm` | **`w_min = 48.660 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 67.01 nm`, `t = 160 nm`, `R_max = 2119.0308 ± 4.7833 nm`, `in_domain`) |

---

## 2. Verified Evaluator v4 Frontier & Iteration 22 Paradigm Shift

1. **Three-Stream Compact-$C^2$ Synthesis (`synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1`, `SCORE = 1.632149`)**:
   - Synthesized `Axial_C2_And_Pocket_Qdis_Explorer`'s additive compact $C^2$ axial `dx` (`|m|=4..7`, `ax_dx_amp = 1.72`) + compact $C^2$ inner-pocket `dy` shielding (`|n|=1..2`, `poc_amp = 0.48`) + compact $C^2$ outer `dy` (`|n|=5..7`, `g_amp = -7.39322`), `LowDetuning_BasinB_Optimizer`'s outward axial taper (`dx_0_2 = 44.76`) + `n=3` barrier balance (`dy_3_05 = -6.15, dy_3_25 = -0.55`), and `BasinA_Corner_Trajectory_Optimizer`'s `Q_dis`-recovery outer orbits (`dy_2_40 = 2.45, dx_3_05 = 0.56, dy_4_40 = 0.35, g_sx = 4.20`).
   - **Dual Corridor & `dVm_rel` Resolution**: Inward `dx_0_3` (`19.72 -> 19.18`) decoupled `dx_0_2 = 44.76` across both `cc06` (`M2`: `1.634303, dl = 12.66 nm`) and `co06` (`Q0/Q1`: `1.628773, Q0/Q1 = 17.33`, avoiding the `Q0/Q1 ~ 2.7` cliff seen at `dy_2_10 <= -0.94` with `dx_0_3 = 19.72`). Centering `a_nm = 141.25 nm, r0_nm = 33.505 nm` placed `[141.215, 141.285] nm` strictly between the `141.175 nm` (`0.2021`) and `141.295/141.315 nm` (`0.1985–0.1993`) `dVm_rel` resonances (**`54/54 PASS`**, `non_half SCORE in [1.628773, 1.634303]`, `max dVm = 0.1701`).
2. **Retained Orthogonal Pareto Benchmarks & Closed Branches**:
   - **Pareto Set**: `synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1` (`1.632149`, `54/54 PASS`, `max dVm = 0.1701`), `axial_c2_pocket_c2_outer_c2v_n7_l3_v1` (`1.630716`, `Q_dis = 7,852.2`, `w_min = 49.74 nm`, `52/52 PASS`), `basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1` (`1.629647`, `lam0 = 442.361 nm`, `Q_rad = 33,680`, `48/48 PASS`), `basin_a_guarded_c2_n7_l3_v1` (`1.628931`, `50/50 PASS`, `max dVm = 0.1720`), and `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`, `Q_ideal = 11,009.6`, `Q_robust = 4,510.3`).
   - **Closed in Iter 22**: Compact $C^2$ `dx` on `|n|=5..7` (`Q_dis = 5,507–6,463`), full `n=0` $C^2$ replacement (`Q0/Q1 = 2.03` or `Q_rad = 25,851`), `g_nc >= 4.95` (`cc06 M2`), `a = 141.26/141.28` with high `dx_0_2 >= 44.48` (`141.295/141.315 dVm = 0.1985–0.1993`), and `a = 141.17/141.22` (`0.2021–0.2055`).

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 23

1. **Bottleneck 1 — Full-Wave 3D FDTD (Meep) & Out-of-Sample $\sigma = 3\text{–}5\text{ nm}$ Verification (Highest Priority)**:
   - Benchmark `synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1` (`1.632149`), `axial_c2_pocket_c2_outer_c2v_n7_l3_v1` (`1.630716`, `Q_dis = 7,852.2`), and `basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1` (`1.629647`, `lam0 = 442.361 nm`) in full 3D FDTD + continuous-pitch $\sigma = 3\text{–}5\text{ nm}$ Monte Carlo to ground Evaluator v4's dormant-`dx` penalty and half-hundredth MC grid aliasing against physical 3D Maxwell behavior.
2. **Bottleneck 2 — Residual Clean Polish Inside `a = 141.25 nm` (`1.632149 -> 1.6330+`)**:
   - Positive clean gradients remain in the 54-point audit (`dx_0_2 + 0.2 = 1.632719`, `dy_3_15 - 0.3 = 1.632786`, `dy_2_10 + 0.2 = 1.632569`, `dy_1_25 + 0.2 = 1.632516`, `dx_2_10 + 0.2 = 1.632488`, `g_amp - 0.2 = 1.632453`, `dx_0_3 + 0.2 = 1.632349`, `g_sx + 0.15 = 1.632256`), with `f4_dx02_4480_m98` (`1.632134`, `cc06 = 1.634459`, `co06 = 1.628828`) confirming paired `(dx_0_2, dy_3_15, g_amp, dx_0_3-, dy_2_10-)` headroom inside `max dVm <= 0.175`.
3. **Bottleneck 3 — Physical `Q_ideal >= 5e4` Regime Gap**:
   - Within the `N=790` `n=7` L3 Evaluator v4 trust region, `Q_ideal` (`~10.5k–11.0k`) and `Q_robust` (`~4.48k–4.51k`) remain capped by harmonic `Q_dis ~ 7.8k–7.9k`. Advancing toward `5e4` requires either full 3D FDTD airbridge/substrate validation or discovering a new topological cavity/envelope basin outside `n=7` L3.
