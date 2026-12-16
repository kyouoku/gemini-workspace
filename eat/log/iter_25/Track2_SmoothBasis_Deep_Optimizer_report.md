# Agent Report: Track2_SmoothBasis_Deep_Optimizer (Iteration 25)

Nx=32 smooth-basis polish (dfm1d_nx32_smoothbasis_v1) reached SCORE=1.986893, Q_worst=12695.663, Q_ideal=251220.1, dl_sys=5.831nm, S_wall=1.5210, 8/8 neighborhood audit clean.

# EAT Iteration 25 Report — `Track2_SmoothBasis_Deep_Optimizer` (`DFM-1D` Smooth Multi-Basis Deep Optimization)

- **Role**: `Track2_SmoothBasis_Deep_Optimizer`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Starting Baseline**: Iter 24 Promoted Champion `eat/candidate/cavity_design.py` (`dfm1d_nx32_2erf_hermite_y_endtap_v1`, `SCORE = 1.983745`, `Q_worst = 12,679.228`, `Q_ideal = 249,569.779`, `delta_lambda_sys_min = 5.804 nm`, `S_wall = 1.5224`, `lambda0_nm = 444.208 nm`)
- **Final Exported Candidate**: `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py` (`dfm1d_nx32_smoothbasis_v1`, Official Probe `Call #10030`: **`SCORE = 1.986893`**, **`Q_worst = 12,695.663`**)

---

## Hypothesis

1. **Higher-Order & Decoupled Smooth Multi-Basis Extensions**: Decoupling the Gaussian-Hermite transverse decay lengths (`L_y_nm` for core pinch `dy_m` vs `L_y2_nm` for shoulder flare `dy2`), testing higher smooth even transverse modes (`dy4_nm * u_y4^4 * exp(-0.5 * u_y4^2)`), adding a 3rd smooth `erf` axial compression stage (`delta_c3, L_m3_nm`) or weak axial Hermite pitch (`cx2`), and refining the outer-mirror adiabatic termination (`n_tap_start`, `end_dx_nm`, `end_dy_nm`, `end_p`) will further suppress radiative/sidewall scattering and widen `delta_lambda_sys_min` without introducing Bloch-matching cliffs.
2. **Constant-$\lambda_0$ Minimax Ridge Co-Optimization**: Because `delta_lambda_sys_min` is governed by the balance across $\pm\Delta r_{\text{global}}, \pm\Delta t$ systematic corners around $\lambda_0 \approx 444.20\text{–}444.24\text{ nm}$ (while `beam_length_nm` controls the unpatterned end-stub reflection phase around `9600 nm`), multi-stage derivative-free optimization (coordinate-pattern search + tight-simplex bounded Nelder-Mead aligned to the constant-$\lambda_0$ ridge) can jointly optimize `(r0, t, a0, beam_length_nm, L_m2, delta_c2, dy_m, L_y, dy2, L_y2, end_dx, end_dy, end_p)` to raise `SCORE`, `Q_worst`, and `delta_lambda_sys_min` while lowering `S_wall`.

---

## Experiments

All experiments were executed strictly inside `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/` using local fabrication pre-checks (`ansatz_gen.py`) and black-box `eat_ctl.py probe` calls (`probe_runner.py` -> `probe_log.jsonl`, 232 logged probes spanning `Calls #9465–#10029`, plus `test_r3123.py` `Call #9462` and final `best_ansatz.py` confirmation `Call #10030`):

1. **Exp 1 — Smooth Multi-Basis Exploratory Screening (`exp1_basis_scout.py`, 26 probes)**:
   - Tested decoupled `L_y_nm` vs `L_y2_nm` (`500–720 nm`), `dy4_nm = ±0.5 nm` (`L_y4 = 650, 850 nm`), stronger `Hermite-Y` (`dy_m = -2.20..-2.40`, `dy2 = 2.15..2.40`), 3rd `erf` stage (`delta_c3 = ±0.003, L_m3 = 2000 nm`), weak `cx2 = ±0.002`, outer end-tap variants (`n_tap_start = 27–29`, `end_p = 1.5, 2.8`), and global steps in `(r0, t, W_beam, y0, a0, beam_length_nm)`.
2. **Exp 2 — End-Tap, `beam_length_nm` Phase, `erf` & Core Sensitivity Probes (`exp2_dl_and_endtap_probe.py`, 21 probes)**:
   - Quantified `end_tap` contribution (`tap_off` vs `end_p = 3.5, 4.5`, `n_tap_start = 30`), fine `beam_length_nm` phase sweep (`9560, 9580, 9620, 9640 nm`), primary/secondary `erf` derivatives (`dc1, Lm1, dc2, Lm2`), and `(y0, W_beam, a0, t)` sensitivities.
3. **Exp 3 — Fine End-Tap / `L_beam` Refinement + Initial 8D Nelder-Mead (`exp3_dfo_stage1.py`, 38 probes)**:
   - Scanned `beam_length_nm = 9596–9608 nm` and `n_tap_start = 31, 32`, discovering `s3a_tap31_dx43_dy16_p20` (`SCORE = 1.985092`, `Q_worst = 12,682.9`, `dl_sys = 5.819 nm`), followed by a 30-evaluation 8D Nelder-Mead run (`s3b_nm_01..30`).
4. **Exp 4 — Multi-Pass Coordinate & Coupled-Pattern Search (`exp4_pattern_search.py`, 52 probes)**:
   - Evaluated 50 single-axis and constant-$\lambda_0$-coupled directions (`r0+t`, `dy_m+dy2`, `dc1+Lm1`, `y0+W_beam`, small `dy4 = ±0.08 nm`, `dc3 = ±0.0004`, fine `L_beam ± 1, 3 nm`, and end-tap parameters) plus Pass 2 extrapolation/half-step polish, lifting `SCORE` to **`1.985555`** (`s4p1_06_end_p_m06`: `n_tap_start = 31, end_p = 1.4`).
5. **Exp 5 — Fine Ridge Combinations + Tight-Simplex 6D Nelder-Mead (`exp5_fine_ridge_nm.py`, 39 probes)**:
   - Tested 14 ridge-aligned multi-parameter combinations (reaching `1.986245` via `s5a_r3122_t17052_Lm1175`), followed by a 25-evaluation tight-simplex 6D Nelder-Mead over `(r0_nm, t_nm, L_m2_nm, dy_m_nm, dy2_nm, beam_length_nm)`, reaching **`1.986418`** (`s5b_nm_17`).
6. **Exp 6 — Two-Stage Complementary Tight-Simplex 6D Nelder-Mead Polish (`exp6_final_nm.py`, 44 probes)**:
   - Stage 6A (22 evals) optimized `(L_y_nm, L_y2_nm, delta_c2, end_dx_nm, end_dy_nm, end_p)` to **`1.986810`** (`s6a_20`).
   - Stage 6B (22 evals) co-optimized `(r0_nm, t_nm, a0_nm, L_m2_nm, dy_m_nm, dy2_nm)` to **`1.986893`** (`s6b_20`, `Call #10011`).
7. **Exp 7 — Remaining-Axes Micro-Check, 8-Point Stability Audit & Export (`exp7_audit_and_export.py`, 16 probes + final `best_ansatz.py` `Call #10030`)**:
   - Verified optimality over `(delta_c, L_m_nm, y0_nm, beam_width_nm)` (`s7_*`: `1.981558–1.985265`), audited an 8-point neighborhood (`a0 ± 0.02 nm`, `r0 ± 0.02 nm`, `t ± 0.50 nm`, `y0 ± 0.10 nm`), exported `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, and confirmed `SCORE = 1.986893` via `Call #10030`.

---

## Results

### Iter 24 Champion vs. Iter 25 Smooth Multi-Basis Champion (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric | Frozen L3 (`baseline_l3_iter22.py`) | Iter 24 Champion (`eat/candidate/cavity_design.py`) | **Iter 25 Best (`eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, `Call #10030`)** | Delta vs Iter 24 |
| :--- | :---: | :---: | :---: | :---: |
| **`SCORE` (v4.2)** | `0.095727` | `1.983745` | **`1.986893` (`20.76x` L3)** | **`+0.003148`** |
| **`Q_worst`** (`Q_robust_sigma3`) | `286.575` (`Q_sys_min`) | `12,679.228` | **`12,695.663` (`44.30x` L3)** | **`+16.435`** |
| **`Q_sys_min`** | `286.575` | `128,527.711` | `127,709.869` (`445.6x` L3) | `-817.842` |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10,495.4` | `249,569.8` (`273.9k` / `2,822.1k`) | **`251,220.142` (`275.9k` / `2,812.1k`)** | **`+1,650.3`** |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `3.1372` | `3.1394` (Tier-2 `[2.0, 3.5]`) | `+0.0022` |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` | `0.0350` / `0.0792` | `0.0351` / `0.0798` (both `<= 0.10`) | Stable |
| **`cm_drift_over_a`** | `0.1981` | `0.0875` | **`0.0852`** (`<= 0.50`) | **`-0.0023`** |
| **`Q0/Q1` (nom / sys_min)** | `16.749` / `5.505` | `100.0` / `100.0` | **`100.0` / `100.0`** (Tier-2 `>= 10`) | Preserved |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `6.872` / `5.804` | **`6.883` / `5.831`** | **`+0.011 / +0.027 nm`** |
| **`lambda0_nm` (`detuning_nm`)** | `442.599` (`2.599`) | `444.208` (`4.208`) | `444.238` (`4.238`, `[435, 445]`) | `+0.030 nm` |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5224` | **`0.8363` / `1.5210` (`-28.2%` vs L3)** | **`+0.0002 / -0.0014`** |
| **Fabrication Gates** | `N=790, AR=2.3877` | `N=128, AR=2.7305, w_min=58.32nm` | **`N=128, 2r0=62.415nm, t=170.592nm, AR=2.7332, w_min=58.385nm, w_edge=135.258nm`** | **100% PASS** |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `ood` (`0.4451`) | `ood` (`0.4462`) | Needs 3D FDTD |

- **8-Point Neighborhood Stability Audit around `dfm1d_nx32_smoothbasis_v1` (`Calls #10022–#10029`)**:
  - `a0 ± 0.02 nm`: `SCORE = 1.986015 / 1.981428`, `Q_worst = 12,687.6 / 12,699.4`, `dl_sys = 5.816 / 5.762 nm`
  - `r0 ± 0.02 nm`: `SCORE = 1.986525 / 1.986198`, `Q_worst = 12,700.2 / 12,690.6`, `dl_sys = 5.825 / 5.824 nm`
  - `t ± 0.50 nm`: `SCORE = 1.986083 / 1.979237`, `Q_worst = 12,695.2 / 12,696.0`, `dl_sys = 5.825 / 5.715 nm`
  - `y0 ± 0.10 nm`: `SCORE = 1.967996 / 1.975633`, `Q_worst = 12,723.1 / 12,662.4`, `dl_sys = 5.558 / 5.692 nm`
  - All 8 neighbors maintained `Q0/Q1_sys_min = 100.0` and smooth basin behavior (`SCORE in [1.9680, 1.9865]`).
- **Key Physical Mechanisms Confirmed**:
  1. Concentrating the outer-mirror adiabatic termination onto the final two mirror holes (`n_tap_start = 31`, `end_dx = -4.2015 nm`, `end_dy = +1.5343 nm`, `end_p = 1.5598`) while leaving `|n| = 28..30` unperturbed improved `SCORE` (`+0.0013` over `n_tap_start = 28`) and widened `dl_sys_min` vs `tap_off` (`5.704 -> 5.831 nm`).
  2. Decoupling transverse Gaussian-Hermite decay lengths (`L_y1 = 602.01 nm`, `L_y2 = 595.45 nm`), extending the secondary `erf` shoulder (`L_m2 = 1192.14 nm`, `delta_c2 = 0.00601`), and co-tuning `(r0 = 31.2075 nm, t = 170.592 nm, a0 = 132.852 nm, beam_length_nm = 9600.16 nm)` jointly lowered `S_wall` (`1.5224 -> 1.5210`), raised `Q_worst` (`12,679.2 -> 12,695.7`) and `Q_ideal` (`249.6k -> 251.2k`), and widened `dl_sys_min` (`5.804 -> 5.831 nm`).

---

## Falsified Assumptions

1. **FALSIFIED — "Adding a quartic transverse Gaussian-Hermite mode (`dy4 != 0`), a 3rd axial `erf` stage (`delta_c3 != 0`), or weak axial Hermite pitch (`cx2 != 0`) around the converged 2-erf + Hermite-Y basin improves `SCORE` or pushes `delta_lambda_sys_min >= 6.0 nm`."**
   - *Evidence & Mechanism*: Both moderate (`dy4 = ±0.5 nm`: `SCORE = 1.9216–1.9513`, `dl_sys = 5.060–5.305 nm`; `delta_c3 = ±0.003`: `SCORE = 1.3302–1.8208`, `dl_sys = 1.856–4.141 nm`; `cx2 = ±0.002`: `SCORE = 1.8045–1.9409`, `dl_sys = 3.987–5.319 nm`) and tiny (`dy4 = ±0.08 nm`: `SCORE = 1.9789–1.9803`, `dl_sys = 5.737–5.750 nm`; `delta_c3 = ±0.0004`: `SCORE = 1.9487–1.9771`, `dl_sys = 5.324–5.693 nm`) perturbations degraded `dl_sys_min` and `SCORE`. Around the converged minimax basin, extra axial/transverse polynomial lobes detune `lambda0` away from `~444.2 nm` and soften the systematic-corner bandgap margin.
2. **FALSIFIED — "Large `beam_length_nm` shifts (`±20–200 nm`) or coarse-stepped 8D Nelder-Mead (`maxfev = 30`) can climb across the `DFM-1D` minimax ridge."**
   - *Evidence & Mechanism*: Shifting `beam_length_nm` to `9560 / 9580 / 9620 / 9640 / 9800 nm` caused oscillatory Fabry-Perot end-stub mode interactions (`dl_sys = 2.746 / 2.096 / 4.908 / 1.456 / 0.554 nm`, crashing to `SCORE = 0.000627` at `9800 nm`). Likewise, coarse 8D Nelder-Mead (`s3b_nm_01..30`) stepped off the `~0.05 nm`-wide `lambda0` minimax ridge and spent its budget contracting back (`max SCORE = 1.983016 < 1.985092`). Only tight-simplex Nelder-Mead (`dr0 ~ 0.010–0.015 nm`, `dt ~ 0.04–0.06 nm`) stayed inside the ridge and converged cleanly (`1.986893`).
3. **FALSIFIED — "Low-dimensional smooth basis tuning alone can push `delta_lambda_sys_min >= 6.0 nm` and `Q_worst >= 15,000` simultaneously under Evaluator v4.2."**
   - *Evidence & Mechanism*: Across 232 probes spanning all smooth basis extensions (`2-erf`, `3-erf`, `cx2`, decoupled `Hermite-Y`, `dy4`, outer end-tap, and global `(r0, t, a0, W_beam, y0, L_beam)`), `s5b_nm` and `s6a/s6b` tightly saturated at `SCORE = 1.986893` (`dl_sys_min = 5.831 nm`, `Q_worst = 12,695.7`). Higher-`Q_worst` / lower-`S_wall` points (e.g., `s2_dc2_002`: `Q_worst = 12,981.1`; `s1_r305_t1675`: `Q_worst = 12,875.7, S_wall = 1.5080`; `s1_W542_y1022`: `Q_worst = 12,915.0`; `s2_L9560`: `Q_worst = 13,331.7`) universally traded off `dl_sys_min` (`2.75–5.48 nm`).

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`)**: Because `dfm1d_nx32_smoothbasis_v1` has `ood_distance = 0.4462` (`ood`) and `beam_length_nm` exhibits sharp end-stub sensitivity around `9600 nm`, run Colab GPU / HP Z840 PyMeep 3D FDTD validation (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) on `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py` alongside Iter 24's champion to verify whether the `dl_sys_min = 5.831 nm` ceiling and end-stub phase sensitivity are physical in 3D Maxwell.
2. **All-Hole 2.5D/3D Adjoint Optimization (`adjoint_25d`)**: Seed per-hole coordinate optimization from `best_ansatz.py` (`SCORE = 1.986893`) with explicit systematic-corner `delta_lambda_sys_min >= 6.0 nm` and `S_wall` minimax objectives to break past the low-dimensional envelope saturation (`5.831 nm` / `12.7k`).
3. **Regime B (`SiO2` / Sapphire) Evaluation**: Benchmark `dfm1d_nx32_smoothbasis_v1` and thicker-slab (`t <= 200 nm`) co-scaled variants under Regime B substrate conditions.
