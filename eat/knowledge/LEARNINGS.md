# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 21 Promoted Champion (`synthesized_c2_outer_apod_c2v_n7_l3_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.627787`)**:
   - **Architecture**: Cross-synthesized compact $C^2$ outer-apodized & barrier-shielded $C_{2v}$ `n=7` tapered L3 cavity (`N = 790`, `R_max = 2119.4987 nm` with exact symmetric `±4.7844 nm` shell-gap margin, `N = 790` invariant across `a ± 0.06, r0 ± 0.06 nm`, `a = 141.28 nm`, `r0 = 33.53 nm` / `2r0 = 67.0600 nm`, `r0/a = 0.23733`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbits (`n=0..7`)**:
     - Axial (`n=0, |m|=2..7`): `dx_0 = (43.72, 19.38, 7.62375, 8.4, 0.9, 0.5) nm`.
     - Core (`|n|=1, 2`): `dy_1 = (10.33144, 6.7965, 9.74079, 0.34131) nm`, `dx_1 = (-1.02015, 0.0, -1.0703, 0.0) nm`; `dy_2 = (5.55, 0.04, 3.44912, 3.0989, 2.19196) nm`, `dx_2_10 = 3.70044 nm`.
     - Deep mode-splitting barriers (`|n|=3, 4`): `dy_3 = (-5.96604, -15.30, -0.45074, -4.05869) nm`, `dx_3_05 = 0.49089 nm`; `dy_4 = (-4.65, -10.24298, -3.36426, -0.40, 0.5) nm`.
     - Compactly supported $C^2$ outer-transition apodization (`|n|=5..7, |x_0|/a <= 4.6`): `dy_mag(|n|, x_0) = g_amp * (1 - (|x_0|/(a*g_sx))^2)_+^3 * (1 - ((|n|-g_nc)/g_sn)^2)_+^3` with `g_amp = -7.28`, `g_nc = 4.8`, `g_sn = 3.20545`, `g_sx = 4.07133`.
   - **Official `eat_ctl.py eval` & Probe (`Call #6148`) Metrics**:
     - `SCORE = 1.627787` (**`+0.321%`** over Iter 20 `1.622585`; **`+0.002628`** over Phase 1 best `1.625159`).
     - `Q_ideal = 10,418.84` (`Q_rad = 32,641.564`, `Q_lat = 15,303.582`), `Q_robust_sigma3 = 4,468.884`, `Q_retention = 0.4289 >= 0.30`, **Implied `Q_dis = 7,825.37`**.
     - `Vm_over_lambda_n_cubed = 2.0819`, `dVm_rel_sigma3nm = 0.1055 <= 0.20`, `cm_drift_over_a = 0.1930 <= 0.50`.
     - `Q0_over_Q1 = 16.925 >= 5.0`, `delta_lambda_nm = 12.732 >= 3.0 nm`, `lambda0_nm = 442.534` (`detuning_nm = 2.534`).
     - `Gamma_GaN = 0.8068 >= 0.80`, `w_min_nm = 49.8800 >= 40.0 nm` (`+1.246 nm` wider than Iter 20), `max_r = 2114.7144 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry (`tol = 1e-6`), deterministic.
   - **48-Point Comprehensive Audit (`48/48 PASS`)**: `SCORE in [1.510899, 1.630428]` overall, **`[1.624448, 1.630428]` across all 40 non-odd-half-hundredth checks** (`cc05 = 1.630015`, `co05 = 1.625092`, `cc06 = 1.630428`, `co06 = 1.624448`, `r0 ± 0.05 = 1.628294 / 1.627025`, `a ± 0.05 = 1.627745 / 1.627799`, `a ± 0.01 = 1.627823 / 1.627813`); `dl in [12.669, 12.790] nm`; `Q0/Q1 in [16.398, 17.311]`; `Q_ret in [0.3479, 0.4409]`; `Gamma_GaN in [0.8063, 0.8072]`; `dVm_rel <= 0.1921`; `cm/a <= 0.4347`.

2. **Iteration 21 Phase 1 Streams & Cross-Synthesis Mechanisms**:
   - **Compact $C^2$ Outer-Transition Apodization (`Outer_Cladding_And_Qdis_Explorer/best_ansatz.py`, `Call #5613 = 1.625159`, `48/48 PASS`)**: Compactly supported `(1 - u^2)_+^3` across `|n|=5..7` (`|x_0|/a <= 4.6`) vanishes smoothly before the outer rim, avoiding non-compact Gaussian tail `cc05` `M2` collapses.
   - **Unlocked Core/Barrier Q-Recovery (`Joint_Core_Barrier_Q_Optimizer/best_ansatz.py`, `Call #5611 = 1.624951`, `32/32 PASS`)**: Unfreezing `dx_0_3`, `dx_1_25`, `dx_2_10`, `dy_1_15`, `dy_2_20`, `dy_3_05`, `dy_3_25`, `dy_4_00` lifted `Q_dis` (`7,830.6`) and `w_min` (`49.522 nm`). Grafting these plus `dy_2_30` (`3.693 -> 3.099`) and `dy_4_20..4_30` onto `OCQ`'s $C^2$ scaffold—while pulling `dy_2_10` inward (`1.36 -> 0.04 nm`) to clear `cc06`—synthesized **`1.627787`**.
   - **Co-Scaled Low-Detuning Synthesis (`Detuning_And_Fill_Coscaler/best_ansatz.py`, `Call #5612 = 1.622970`, `25/25 PASS` -> `d_dafc_c2_synth = 1.626158`)**: Diagonal `(a_nm = 141.02, r0_nm = 33.37, r0/a = 0.23663)` co-scaling cut detuning (`2.741 -> 2.228 nm`) and raised `Q_rad` (`34,887.0`); adding $C^2$ outer apodization and unlocked core/barrier shifts lifted it cleanly to **`1.626158`** (`cc06 = 1.627623`, `co06 = 1.623631`, `Q_rad = 35,487.2`, `lam0 = 442.184 nm`).

3. **Harmonic Robustness Identity & Corridor / Aliasing Physics (Challenger + Phase 2 Verified)**:
   - Exact harmonic identity $Q_{\text{robust},\sigma=3}^{-1} = Q_{\text{ideal}}^{-1} + Q_{\text{dis}}^{-1}$ fixes $Q_{\text{retention}} = Q_{\text{dis}} / (Q_{\text{dis}} + Q_{\text{ideal}})$. Raising `Q_lat` at the expense of `Q_dis` (e.g., `wide_core_barrier`: `dx_1_05 = -2.91`, `dy_1_25 = 6.80`) lowers `SCORE`, whereas lifting `Q_dis` via `dy_1_25` (`9.26 -> 9.74`), `dx_1_25` (`-1.17 -> -1.07`), `dy_3_15` (`-15.30`), `dy_3_25` (`-0.45`) raises `SCORE`.
   - Evaluator v4 odd half-hundredth `a_nm` (`±0.005, ±0.015, ±0.025, ±0.035 nm`) and nonzero tangential `dx` on dormant `|n|=1..5` (`dx_1_15, dx_2_20, dx_3_15, dx_4_10` even at `±0.6–1.2 nm` finite steps) trigger `Q_dis` drops (`5,578–7,763`), whereas `dy_4_20 = -3.36`, `dy_4_30 = -0.40` are smooth across `±0.15 nm` brackets.

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **FALSIFIED — "Single-Axis Positive Audit Hits Around `c2_outer_apodized_c2v_n7_l3_v1` (`dy_1_25+0.3`, `dy_1_15+0.3`, `dy_3_15-0.5`, `dy_4_00-0.5`, `g_amp-0.35`, `dx_0_3+0.35`, `r0+0.05`) Are Corner-Safe Without `dy_2_10` Re-Buffering"**:
   - All 8 positive nominal moves around `OCQ_PARAMS` (and `r1_combo_v1 = 1.627194`) collapsed on `cc06` (`dl = 1.13–1.18 nm`) at `dy_2_10 = 1.36 nm`, clearing `cc06` only after buffering `dy_2_10 <= 0.54 nm` (`0.04 nm` in the champion).
2. **FALSIFIED — "Non-Compact Gaussian/Super-Gaussian/`cos(2*theta)` Outer Apodization, `|n|=8` Outer Tails, or `wide_core` Flank Tightening (`dy_1_25 <= 8.0, dx_1_05 <= -1.6`) Outperform Compact $C^2$ `n=5..7` Apodization"**:
   - Non-compact Gaussian/super-Gaussian tails (`ap_g58_px26`, `g62_px30`) collapsed on `cc05` (`dl = 1.11–1.18 nm`); `|n|=8` dropped `SCORE` (`1.621929`); `wide_core` flank tightening cut `Q_dis` to `7,494–7,651` (`SCORE = 1.6014–1.6144`).
3. **FALSIFIED — "Large Finite `0.6–1.2 nm` Steps on Dormant Tangential `dx` (`|n|=1..5`) Avoid the `Q_dis` Drop, or Upward `r0_nm` Expansion (`33.54–33.62`) / `a <= 140.88 nm` Beats `a = 141.28, r0 = 33.53` Across 5-Axis Corners"**:
   - Finite `0.6–1.2 nm` steps on `dx_1_15, dx_1_35, dx_2_20, dx_3_15, dx_4_10` dropped `Q_dis` to `5,578–7,763`; buffered `r0 = 33.54–33.58` (`1.6269–1.6275`) trailed `f7_c2_dy315_dy400` (`1.627787`), and `a <= 140.88 nm` hit the `lam0 <= 441.55 nm` `M2` wall on `cc06` (`dl = 1.01 nm`).
4. **FALSIFIED — "Closed Pre-Iter-21 Branches"**:
   - Axial-only ellipses (`Rx >= 2143 nm`, cladding mode `~430 nm`, `Gamma = 0.76–0.78`), non-L3 solid cores (`H0, L1, L2, L4, Diamond-4`), pure $C^2$ DoG L3 (`1.557`), unbuffered single-point peaks (`nm1a_31`), low-fill `r0/a <= 0.230`, `t = 155 nm`, and Epoch-3 halo (`0.010644`).
