# Agent Report: LowDetuning_BasinB_Optimizer (Iteration 22)

basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1 reached SCORE=1.629647 (Q_rad=33680.1, Q_ideal=10406.9, Q_robust=4463.2, lam0=442.361nm, 48/48 PASS).

# Raw Agent Report — LowDetuning_BasinB_Optimizer (EAT Iteration 22 Phase 1, Evaluator v4)

## Hypothesis

1. **Unoptimized Headroom on the Low-Detuning Basin B Scaffold (`d_dafc_c2_synth`, `SCORE = 1.626158`, `λ_0 = 442.184 nm`)**:
   - In Iteration 21, simply grafting compactly supported $C^2$ outer-transition apodization (`|n|=5..7`) and un-tuned core/barrier orbits onto `Detuning_And_Fill_Coscaler`'s downward co-scaled scaffold (`a_nm = 141.02, r0_nm = 33.37`) reached `SCORE = 1.626158` (`Q_rad = 34,887.2`, `detuning = 2.184 nm`) with zero post-synthesis optimization, leaving `Q_dis = 7,785.6` (`-39.8` vs Basin A's `7,825.4`) and un-tuned `dx_0_2 / dx_0_3 / dx_2_10 / dy_1_25 / dy_3_15..25 / g_amp / g_sn`.
   - We hypothesized that multi-stage 5-axis corner-guarded optimization (`nom + cc06 + co06 + cc05 + co05`) combined with odd half-hundredth `dVm_rel <= 0.20` guarding (`ap/am 0.005..0.035 nm`) and gentle co-scaled `(a_nm, r0_nm)` re-centering along the Basin B contour (`a = 140.94–141.20 nm`) would unlock higher `Q_lat`, `Q_dis`, and `SCORE > 1.629+` while preserving higher `Q_rad` and lower detuning than Iter 21's Basin A champion (`1.627787`, `lam0 = 442.534 nm`, `Q_rad = 32,641.6`).
2. **Inward `dy_2_10` Decoupling & Basin-Specific Axial Phase Matching (`dx_0_2`)**:
   - Because Basin B operates closer to the lower `M2` wavelength wall (`lam0_cc06 ~ 441.8 nm` vs `442.18 nm` in Basin A), we hypothesized that Basin B requires inward `dy_2_10 < 0` decoupling to absorb `cc06` `M2` shifts when `dy_3_15`, `dy_3_25`, `dx_2_10`, `dx_0_3`, and `g_amp` are pushed deeper, and that Basin B's optimal axial taper `dx_0_2` differs qualitatively from Basin A (`43.72 nm` vs `>= 44.23–44.50 nm`).

---

## Experiments

All experiments were executed strictly inside [`eat/candidates/LowDetuning_BasinB_Optimizer/`](../../candidates/LowDetuning_BasinB_Optimizer/) using [`basinb_common.py`](../../candidates/LowDetuning_BasinB_Optimizer/basinb_common.py) and black-box Evaluator v4 (`ng = 201`) `eat_ctl.py probe` calls (logged in `probe_history.jsonl`, never inspecting `eat/eval.py` or `eat/evaluators/**`):

1. **Basin B Seed Verification, Cross-Graft Screen & Co-Scaled Contour ([`exp1_baseline_and_screen.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp1_baseline_and_screen.py), [`exp1b_contour_and_half_check.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp1b_contour_and_half_check.py))**:
   - Verified `b0_seed` (`d_dafc_c2_synth`) and `g_dy325_m45` across 9-point checks (`5` corners + `ap015/am015/ap035/am035`).
   - Screened Basin A barrier/apodization grafts (`g_amp=-7.28`, `dy_4_10..30`, `dx_0_3=19.38`, `dy_1_25=9.74`, `dy_3_15=-15.30`, `dy_3_05=-5.97`, `dy_4_00=-4.65`, `dx_0_2=43.72`) and mapped the co-scaled `(a_nm, r0_nm)` contour from `(140.94, 33.34)` to `(141.18, 33.47)` and `(141.16, 33.48)` with centered `N = 790` shell-gap `R_max_nm` (`±0.06 nm` invariant) and `ap015/am015` `dVm_rel` checks.
2. **Stage-1 Core/Apodization 8D Corner-Guarded Nelder-Mead (`bnm1`, [`exp2_stage1_screen_and_nm1.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp2_stage1_screen_and_nm1.py))**:
   - Screened `dy_2_10 < 0` low-detuning decoupling (`a=141.02, dy_2_10=-0.45`) and `(a=141.12..141.20)` blends, then ran `30` evaluations of 3-corner-guarded (`nom + cc06 + co06`) 8D Nelder-Mead over `[dy_2_10, dy_1_25, dy_1_15, dy_2_20, dy_2_30, dx_2_10, dx_1_25, g_amp]` from `c_a14116_r3348` (`1.627650`) -> [`stage1_bnm1_best.json`](../../candidates/LowDetuning_BasinB_Optimizer/stage1_bnm1_best.json) (`bnm1_03`, `1.628128`).
3. **Stage-2 Buffered Orbit Screen & 8D Nelder-Mead (`bnm2`, [`exp3_stage2_barrier_and_nm2.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp3_stage2_barrier_and_nm2.py))**:
   - Measured clean partial derivatives on `bnm1_03` buffered at `dy_2_10 = -0.18 nm` across `dx_0_2, dx_0_3, dx_2_10, dy_1_05, dy_1_25, dy_2_00, dy_3_15, dy_3_25, dy_4_10..30, g_amp, g_sx, g_sn` and `(a, r0)` co-scaling (`141.08..141.18`), then ran `28` evaluations of 8D 3-corner-guarded Nelder-Mead (`bnm2`) -> [`stage2_bnm2_best.json`](../../candidates/LowDetuning_BasinB_Optimizer/stage2_bnm2_best.json) (`bnm2_04`, `1.628337`).
4. **Stage-3 Clean Buffering, `dx_0_2` Discovery & 8D Nelder-Mead (`bnm3`, [`exp4_stage3_clean_polish.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp4_stage3_clean_polish.py))**:
   - Tested deep `dy_2_10 = -0.55..-0.95 nm` buffering on the 11-lever and 6-lever syntheses (`s3_synth11_m75 = 1.628545`), discovered upward `dx_0_2 = 44.40 nm` (`s3_b2_dx02_4440 = 1.628598`), and ran `28` evaluations of 8D 3-corner-guarded Nelder-Mead (`bnm3`) -> [`stage3_bnm3_best.json`](../../candidates/LowDetuning_BasinB_Optimizer/stage3_bnm3_best.json) (`bnm3_25`, `1.629151`).
5. **Stage-4 Half-Hundredth `dVm_rel` Guarding, Fine Co-Scaling, Export & 48-Point Stress Audit ([`exp5_final_polish_and_dvm_guard.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp5_final_polish_and_dvm_guard.py), [`exp6_micro_polish_and_48pt_audit.py`](../../candidates/LowDetuning_BasinB_Optimizer/exp6_micro_polish_and_48pt_audit.py))**:
   - Screened all 8 odd half-hundredth pitches (`±0.005, ±0.015, ±0.025, ±0.035 nm`) alongside `dx_0_2 = 44.50..44.60 nm` and fine `(a_nm, r0_nm)` re-centering (`141.10..141.19 nm`), selected `p4_a14117_r33485` (`basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1`), exported self-contained [`best_ansatz.py`](../../candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py), verified determinism/`C2v` symmetry/`N=790` `±0.06 nm` invariance/`eat_ctl.py probe` (`Call #7561`), and ran the full **48-point** audit ([`audit_48pt_summary_i22.json`](../../candidates/LowDetuning_BasinB_Optimizer/audit_48pt_summary_i22.json)).

---

## Results

### Verified Basin B Winner: [`eat/candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py`](../../candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py) (`basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1`, `Call #7561`)

| Metric / Gate | Iter 21 Basin B Seed (`d_dafc_c2_synth`) | Iter 21 Basin A Champ (`synthesized_c2_outer_apod_c2v_n7_l3_v1`) | Iter 22 Basin B Winner (`basinb_coscaled_c2_outer_apod_c2v_n7_l3_v1`, `Call #7561`) | Delta vs. Iter 21 Basin A (vs. Basin B Seed) |
| :--- | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4, `ng=201`)** | `1.626158` | `1.627787` | **`1.629647`** | **`+0.001860` (`+0.114%`)** (`+0.003489`) |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10,198.1` (`35,487.2` / `14,310.7`) | `10,418.8` (`32,641.6` / `15,303.6`) | **`10,406.9` (`33,680.1` / `15,060.5`)** | **`+1,038.5 Q_rad`** (`+749.8 Q_lat` vs Seed) |
| **`Q_robust_sigma3` (`Q_ret`)** | `4,415.0` (`0.4329`) | `4,468.9` (`0.4289`) | **`4,463.2` (`0.4289`)** | `>= 0.30` (`+48.2 Q_robust` vs Seed) |
| **Implied `Q_dis`** | `7,785.6` | `7,825.4` | **`7,814.7`** | **`+29.1` vs Seed** |
| **`Vm / (λ_0/n)^3`** | `2.096` | `2.0819` | **`2.0941`** | Centered in `[1.5, 5.0]` |
| **`dVm_rel` / `cm_drift/a`** | `0.0997` / `—` | `0.1055` / `0.1930` | **`0.1007` / `0.1945`** | **`-0.0048 dVm_rel`** vs Basin A (`<= 0.20`) |
| **`Q0 / Q1` & `Δλ`** | `16.39` & `12.60 nm` | `16.925` & `12.732 nm` | **`16.836` & `12.707 nm`** | `>= 5.0` & `>= 3.0 nm` (`+0.446 Q0/Q1` vs Seed) |
| **`λ0` (`detuning_nm`)** | `442.184` (`2.184`) | `442.534` (`2.534`) | **`442.361` (`2.361`)** | **`-0.173 nm` lower detuning** vs Basin A |
| **`Γ_GaN`** | `0.8070` | `0.8068` | **`0.8067`** | `>= 0.80` (`[0.8063, 0.8070]` 48/48) |
| **`w_min` / `max_r` / `N`** | `48.85` / `2110.7` / `790` | `49.880` / `2114.71` / `790` | **`48.912 nm` / `2113.049 nm` / `790`** | `R_max = 2117.8296 ± 4.7806 nm`, `2r0 = 66.9700 nm` |
| **5-Axis Corners (`cc05` / `co05`)** | `1.627425` / `1.624185` | `1.630015` / `1.625092` | **`1.631171` / `1.627040`** | **`+0.001156` / `+0.001948`** vs Basin A |
| **5-Axis Corners (`cc06` / `co06`)** | `1.627623` / `1.623631` | `1.630428` / `1.624448` | **`1.631415` / `1.626541`** | **`+0.000987` / `+0.002093`** vs Basin A |

### Optimization Trajectory, Co-Scaled Contour & 48-Point Stress Audit

- **Basin B Multi-Stage Progression**:
  - `b0_seed` (`1.626158`, `lam0=442.184`) -> `g_dy325_m45` (`1.626456`, `max_dVm=0.1559`) -> `c_a14116_r3348` (`1.627650`, `max_dVm=0.1358`) -> `bnm1_03` (`1.628128`, `dy_1_25=9.90`) -> `bnm2_04` (`1.628337`, `dx_0_3=19.05`) -> `s3_b2_dx02_4440` (`1.628598`, `dx_0_2=44.40, dy_2_10=-0.05`) -> `bnm3_25` (`1.629151`, `dy_2_10=-0.09217, dx_2_10=3.79572, dy_3_25=-0.63078, g_sn=3.123`) -> **`p4_a14117_r33485` (`1.629647`, `a=141.17, r0=33.485, dx_0_2=44.50`)**.
- **Retained Lower-Detuning Pareto Variants (All 5-Corner + Half-Hundredth Verified)**:
  - `p4_a14119_r33495`: `SCORE = 1.629661` (`cc06 = 1.631590`, `co06 = 1.626527`, `lam0 = 442.404 nm`, `Q_rad = 33,576.5`, `min_ret8 = 0.3364` at `ap025`, `max_dVm8 = 0.1940`) — slightly higher nominal peak, lower half-hundredth `Q_ret` margin (`0.3364` vs `0.3511` in `best_ansatz.py`).
  - `p4_a14114_r33470`: `SCORE = 1.629263` (`cc06 = 1.630999`, `co06 = 1.626175`, `lam0 = 442.290 nm`, `Q_rad = 33,735.4`, `min_ret8 = 0.3486`, `max_dVm8 = 0.1937` at `ap035`).
  - `s3_synth11_m75` (`a=141.16, r0=33.48, dy_2_10=-0.75`): `SCORE = 1.628545` (`cc06 = 1.630336`, `co06 = 1.625817`, `lam0 = 442.253 nm`, `Q_dis = 7,831.6`, `w_min = 49.22 nm`).
  - `c_a14110_r3345`: `SCORE = 1.627186` (`lam0 = 442.185 nm`, `Q_rad = 34,101.9`).
- **48-Point Comprehensive Audit on [`best_ansatz.py`](../../candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py) ([`audit_48pt_summary_i22.json`](../../candidates/LowDetuning_BasinB_Optimizer/audit_48pt_summary_i22.json))**:
  - **Pass Rate**: **`48 / 48` PASS** (`failed_tags = []`, `in_domain = 48/48`, `solver_converged = 48/48`).
  - **All Non-Half-Hundredth Checks**: **`SCORE in [1.626541, 1.631415]`** (`cc06 = 1.631415`, `co06 = 1.626541`, `cc05 = 1.631171`, `co05 = 1.627040`, `r0 ± 0.05 = 1.630040 / 1.628681`, `a ± 0.05 = 1.629506 / 1.629497`, `a ± 0.03 = 1.629611 / 1.629520`, `a ± 0.02 = 1.629597 / 1.629616`, `a ± 0.01 = 1.629596 / 1.629605`).
  - **All 48 Checks (including `cc025/co025` & odd half-hundredths `a ± 0.005..0.035`)**: `SCORE in [1.515742, 1.631415]`, `delta_lambda_nm in [12.630, 12.767] nm`, `Q0/Q1 in [16.260, 17.256]`, `Q_retention in [0.3455, 0.4419]`, `Gamma_GaN in [0.8063, 0.8070]`, `max(dVm_rel_sigma3nm) = 0.1939 <= 0.20`, `max(cm_drift/a) = 0.3994 <= 0.50`.
  - **Geometry & Invariance**: `build_cavity()` verified deterministic (`assert c1 == c2`), exact `C2v` symmetry (`tol = 1e-6`), `2r0 = 66.9700 nm >= 60.0 nm`, `w_min = 48.9120 nm >= 40.0 nm`, `max_r = 2113.0490 nm <= 2500.0 nm`, `N = 790` invariant across `a ± 0.06 nm, r0 ± 0.06 nm` at `R_max_nm = 2117.8296 nm` (`±4.7806 nm` margin).

---

## Falsified Assumptions

1. **FALSIFIED — "Basin B (`d_dafc_c2_synth`) Shares Basin A's Optimal Axial Taper (`dx_0_2 = 43.72 nm`) and Inner Barrier Values (`dy_3_05 = -5.97, dy_4_00 = -4.65 nm`), and Can Directly Absorb Basin A's `g_amp = -7.28` / `dy_4_10..30` / `dx_0_3 = 19.38` Without Deeper `dy_2_10 <= -0.55..-0.75 nm` Buffering."**
   - *Evidence & Why*: In `exp1`, `exp1b`, and `exp3`, pulling `dx_0_2` down toward Basin A (`44.23 -> 43.90 nm`, `s2b_dx02_4390`) dropped `SCORE` by `-0.001239` (`1.627266 -> 1.626027`), whereas pushing `dx_0_2` **upward** (`44.23 -> 44.40 -> 44.50 nm`) drove the biggest Basin B gains (`1.628337 -> 1.628598 -> 1.629647`). Likewise, `dy_3_05 = -5.966` (`1.625995`) and `dy_4_00 = -4.65` (`1.626076`) trailed Basin B's `-6.30` and `-4.86` (`1.626158`). Finally, stacking all positive Basin A/B barrier/apodization levers required `dy_2_10 <= -0.75 nm` (`s3_synth11_m75 = 1.628545`) to clear `cc06`, whereas `dy_2_10 = -0.35..-0.55 nm` failed `cc06` (`dl = 1.18–1.20 nm`).
2. **FALSIFIED — "Staying Below `a_nm <= 141.06 nm` Outperforms Gentle Upward Co-Scaled Re-Centering (`a = 141.14–141.19 nm`) on Half-Hundredth `dVm_rel` Stability and Net `SCORE`."**
   - *Evidence & Why*: In `exp1b` and `exp5`, `c_a14106_r3341` (`1.626596`) spiked `dVm_rel = 0.1908` at `am015` and `p4_a14110_r33450` (`1.628640`) trailed `p4_a14117_r33485` (`1.629647`, `lam0 = 442.361 nm`) and `p4_a14114_r33470` (`1.629263`, `lam0 = 442.290 nm`) because `Q_lat` recovered (`14,311 -> 15,061`) faster than `Q_rad` eased (`35,487 -> 33,680`) while opening `cc06` `M2` clearance (`1.631415`).
3. **FALSIFIED — "Sub-`442.1 nm` `a = 141.02 nm` Can Beat `a = 141.17 nm` Under `Q0/Q1 >= 15.4` Corner Guarding."**
   - *Evidence & Why*: Even with `dy_2_10 = -0.45 nm` decoupling at `a = 141.02, r0 = 33.37` (`s2_lowdet_a14102_neg210`), `cc06` `Q0/Q1` dropped to `15.39` and nominal `SCORE` stayed at `1.626212` vs `1.629647` (`Q0/Q1 = 16.260–17.256` across all 48 audit points).

---

## Next Steps

1. **Phase 2 Cross-Synthesis (Basin B + `Axial_C2` / `Pocket_C2`)**:
   - Notice in the 48-point audit of [`best_ansatz.py`](../../candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py), positive local gradients still remain on `aud_dy210+0.2` (`1.630002`), `aud_dx02+0.2` (`1.630243`), `aud_dy315-0.3` (`1.629958`), `aud_gamp-0.2` (`1.629896`), `aud_dy125+0.2` (`1.629859`), `aud_dy400-0.3` (`1.629843`), and `aud_dx210+0.2` (`1.629814`). Grafting Basin B's `(a=141.17, r0=33.485, dx_0_2=44.50)` higher-`Q_rad` / lower-detuning scaffold with `Axial_C2_And_Pocket_Qdis_Explorer`'s `Q_dis`-lifting additive `C^2` axial (`|m|=4..7`) and inner-pocket (`|n|=1..2`) modulation under `dy_2_10 <= -0.80 nm` + 48-pt half-hundredth `dVm_rel` guarding is a high-leverage path past **`1.6315–1.632+`**.
2. **Full-Wave 3D FDTD (Meep) Verification**:
   - Benchmark [`best_ansatz.py`](../../candidates/LowDetuning_BasinB_Optimizer/best_ansatz.py) (`SCORE = 1.629647`, `Q_rad = 33,680.1`, `lam0 = 442.361 nm`, `Q_robust = 4,463.2`, `dVm_rel = 0.1007`) alongside the lower-detuning variant `p4_a14114_r33470` (`442.290 nm`, `Q_rad = 33,735.4`) and Basin A candidates in full 3D FDTD + multi-seed `σ = 3–5 nm` Monte Carlo.
