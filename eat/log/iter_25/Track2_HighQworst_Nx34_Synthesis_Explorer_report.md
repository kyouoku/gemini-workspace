# Agent Report: Track2_HighQworst_Nx34_Synthesis_Explorer (Iteration 25)

Breakthrough: dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1 reached SCORE=2.567919 (+29.45%), all_6_targets_met=true, Q_worst=15747.077, Q_sys_min=247316.1, Q_ideal=334831.0, S_wall=1.4457, dl_sys=5.463nm.

# Iteration 25 Report — Track2_HighQworst_Nx34_Synthesis_Explorer (`N_x = 34` + Low-`S_wall` Cross-Synthesis)

**Evaluator**: v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`), `eval_epoch: 8`  
**Starting Baseline**: Iter 24 Promoted Champion (`eat/candidate/cavity_design.py`, `dfm1d_nx32_2erf_hermite_y_endtap_v1`, Official Probe `Call #9470`: `SCORE = 1.983745`, `Q_worst = 12,679.228`, `Q_ideal = 249,569.8`, `Q_sys_min = 128,527.7`, `delta_lambda_sys_min = 5.804 nm`, `S_wall = 1.5224`, `Gamma_GaN = 0.8361`, `all_6_targets_met = false`)  
**Frozen Comparison Baseline**: `eat/archive/baseline_l3_iter22.py` (`SCORE = 0.095727`, `Q_worst = 286.575`, `S_wall = 2.1177`)  
**Final Exported Candidate**: `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py` (`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1`, Official Probe `Call #9963`: **`SCORE = 2.567919`**, **`Q_worst = 15,747.077`**, **`all_6_targets_met = true`**)

---

## Hypothesis

1. **Higher-Period & Low-`S_wall` Cross-Synthesis (`N_x >= 33` + `W_beam > 540 nm` + Phase 2 Envelopes)**: The Iter 24 Phase 1 Pareto outliers (`e2_nx34_L9600_a1318_t170_dc100_Lm640`: `Q_worst = 14,082.9, Q0/Q1 = 2.8/2.8`; and `e2_w543_y101_t1695_a1322_cx012`: `Q_worst = 13,555.3, S_wall = 1.4603, dl_sys_min = 3.460 nm`) failed `SCORE` because they lacked Phase 2's softened two-stage `erf`, Gaussian-Hermite transverse shaping (`Hermite-Y`), and quadratic outer-mirror adiabatic termination (`end_tap`) and operated at suboptimal `(lambda0, W_beam, L_beam)` corners.
2. **Unlocking Tier-2 `Q_worst >= 15,000` & `all_6_targets_met = true`**: Combining `N_x = 34` (`N = 136`) with a slightly widened low-`S_wall` solid-core ridge (`W_beam = 543–543.8 nm, y0 = 101.5–102.0 nm`), softened two-stage `erf` compression (`delta_c ~ 0.074, L_m ~ 710 nm; delta_c2 ~ 0.012, L_m2 ~ 1210 nm`), strengthened `Hermite-Y` (`dy_m ~ -2.9 nm, dy2 ~ +2.8 nm, L_y ~ 560 nm`), quadratic `end_tap`, and tuned `(a0, t, L_beam)` will simultaneously suppress `M1` (`Q0/Q1 = 100.0/100.0`), lower `S_wall < 1.45`, widen `delta_lambda_sys_min > 5.4 nm`, and lift `Q_worst > 15,500`, unlocking `all_6_targets_met = true`.
3. **Cliff-Free Manufacturing Plateau**: Auditing the local neighborhood (`L_beam ± 1 nm`, `a0 ± 0.04 nm`, `t ± 0.3 nm`, `r0 ± 0.03 nm`, `y0 ± 0.1 nm`, `W_beam ± 0.2 nm`) will identify a smooth, cliff-free interior plateau away from the `L_beam >= 9626 nm` and `W_beam >= 544 nm` mode boundaries.

---

## Experiments

162 automated black-box `eat_ctl.py probe` evaluations (`Exp 1`–`Exp 10`, `Calls #9470–#9958`) plus 1 final clean confirmation probe (`Call #9963`) on `best_ansatz.py` were executed inside `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/` using `dfm1d_synth_basis.py` and logged in `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/probe_log.jsonl`:

- **Exp 1 (`exp1_diagnostic_transplant.py`, 18 probes, `Calls #9470–#9521`)**: Verified Iter 24 champion (`ref_iter24_champ`, `Call #9470`) and `e2_nx34` baseline (`nx34_e2_repro`, `Call #9473`), transplanted Phase 2 (`2-stage erf + Hermite-Y + end-tap`) across `N_x = 33, 34, 35, 36` (`L_beam = 9600–10000 nm`) and wider beams (`W_beam = 543–546 nm`), discovering `nx34_w543_y101_p2_a1326` (`Call #9518`, `Q_worst = 14,677.4, Q0/Q1 = 100/100, S_wall = 1.4754`) and `nx36_L9600_p2` (`Call #9499`, `SCORE = 1.724745`).
- **Exp 2 (`exp2_pareto_bridge.py`, 18 probes, `Calls #9527–#9579`)**: Isolated `(W_beam, y0, delta_c, L_m, t, a0)` on `N_x = 34` (`L = 9600`), `N_x = 36` (`L = 9600–9700`), and `N_x = 32` (`W = 540–543`), discovering `nx34_w543_y1015_a1324` (`Call #9534`, `SCORE = 1.797917, Q_worst = 14,706.0, dl_sys = 3.569 nm`), `nx34_w543_y101_dc075_Lm700` (`Call #9539`, `Q_worst = 15,565.8, S_wall = 1.4493`), and `nx36_L9700_p2` (`Call #9546`, `SCORE = 1.851980, Q_worst = 13,109.1, dl_sys = 4.505 nm`).
- **Exp 3 (`exp3_nx34_nx36_unlock.py`, 18 probes, `Calls #9581–#9631`)**: Re-centered `lambda0` on `nx34_dc075`, unlocking `all_6_targets_met = true` at **`nx34_dc075_a1324_y1015` (`Call #9581`, `SCORE = 2.210431, Q_worst = 15,411.2`)**, and discovered `L_beam = 9640` widening `dl_sys_min` (`4.231 nm`).
- **Exp 4 (`exp4_nx34_dc075_climb.py`, 18 probes, `Calls #9634–#9681`)**: Tuned `a0`, `t`, `y0`, `Hermite-Y`, `L_beam = 9620` on `N_x = 34`, and tested `dc = 0.075` on `N_x = 32, 36`; **`nx34_dc075_L9620_a1322` (`Call #9671`) jumped to `SCORE = 2.490356` (`Q_worst = 15,440.6, dl_sys = 4.905 nm, met = True`)**.
- **Exp 5 (`exp5_nx34_L9620_opt.py`, 18 probes, `Calls #9685–#9733`)**: Mapped `L_beam = 9610–9635` (`L9625` `Call #9693`: **`SCORE = 2.525469, Q_worst = 15,471.1, dl_sys = 5.174 nm`**; `L9630` cliff `Q_worst = 13,547.1`), `(W_beam, y0)` (`L9620_y1018_w543`: `2.510050`; `W=544` cliff), `2-stage erf`, `Hermite-Y`, and `end-tap`.
- **Exp 6 (`exp6_joint_climb.py`, 18 probes, `Calls #9736–#9796`)**: Finely scanned `L_beam = 9623–9628` (pinpointing `L = 9626` `Q_worst` step) and combined `W_beam = 543.5, y0 = 101.7` (`L9625_w5435_y1017`, `Call #9772`: **`SCORE = 2.551638, Q_worst = 15,476.7, dl_sys = 5.361 nm`**).
- **Exp 7 (`exp7_polish_and_audit.py`, 18 probes, `Calls #9799–#9851`)**: Polished `L_beam`, `(W_beam, y0)`, `Hermite-Y` (`w5435_y1017_hy26_Ly570`, `Call #9827`: `Q_worst = 15,609.6, S_wall = 1.4502`), `2-stage erf` (`w5435_dc074_dc2_0125`, `Call #9813`: `SCORE = 2.554793`), and `y0 = 101.8` (`w5435_y1018`, `Call #9811`: `SCORE = 2.554958`).
- **Exp 8 (`exp8_final_synthesis_and_audit.py`, 18 probes, `Calls #9856–#9904`)**: Combined all winning axes at `L = 9625` (`s_L9625_dc0745_y10185_a13212`, `Call #9865`: `SCORE = 2.564056`) and `L = 9624` (`s_L96240_w5436_y1018_hy245`, `Call #9871`: `SCORE = 2.551003`), plus a 10-point neighborhood audit around `L = 9624` (`SCORE = 2.532105–2.559636`, 10/10 `met = True`).
- **Exp 9 (`exp9_final_polish.py`, 10 probes, `Calls #9908–#9935`) & Exp 10 (`exp10_peak_and_audit.py`, 8 probes, `Calls #9939–#9958`)**: Jointly polished `y0 = 101.85, a0 = 132.10, W_beam = 543.6, L_beam = 9624.0` with `Hermite-Y` up to `dy_m = -3.20, dy2 = +3.10, L_y = 550` (`hy320_Ly550`, `Call #9942`: `Q_worst = 15,810.2, S_wall = 1.4414, SCORE = 2.565166`), audited `L ± 1 nm`, `a0 ± 0.04 nm`, `t ± 0.3 nm` around `hy290` (`6/6` `met = True`, `SCORE = 2.547908–2.567919`), and exported `best_ansatz.py` (`Call #9963`, **`SCORE = 2.567919`**).

---

## Results

### Promoted Iter 24 Champion vs. Iteration 25 `Nx=34` Exported Champion (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric / Gate | Frozen L3 Baseline (`eat/archive/baseline_l3_iter22.py`) | Iter 24 Champion (`eat/candidate/cavity_design.py`, `Call #9470`) | **Iter 25 `Nx=34` Champion (`eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py`, `Call #9963`)** | Change vs. Iter 24 Champion |
| :--- | :---: | :---: | :---: | :---: |
| **Design** | `baseline_l3_iter22` (`N=790`) | `dfm1d_nx32_2erf_hermite_y_endtap_v1` (`N=128`) | **`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1` (`N=136`)** | `N_x: 32 -> 34` |
| **`SCORE` (v4.2)** | `0.095727` | `1.983745` (`20.72x` L3) | **`2.567919` (`26.82x` vs L3)** | **`+0.584174` (`+29.45%`)** |
| **`all_6_targets_met`** | `false` | `false` | **`true`** | **Unlocked** |
| **`Q_worst`** (`Q_robust_sigma3`) | `286.575` (`Q_sys_min`) | `12,679.228` | **`15,747.077` (`54.95x` vs L3)** | **`+3,067.849` (`+24.20%`)** |
| **`Q_sys_min`** | `286.575` | `128,527.711` | **`247,316.107` (`863.0x` vs L3)** | **`+118,788.396` (`1.92x`)** |
| **`Q_ideal`** (`Q_rad`/`Q_lat`) | `10,495.4` | `249,569.779` (`273.9k`/`2,822.1k`) | **`334,830.989` (`367.8k`/`3,749.2k`)** | **`+85,261.2` (`+34.16%`)** |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `3.1372` | **`3.1873`** | Tier-2 `[2.0, 3.5]` |
| **`dVm_rel_sigma3nm` / `dVm_sys_max`** | `0.1050` / `1.0167` | `0.0350` / `0.0792` | **`0.0114` / `0.0739`** | **`-67.4%` random `dVm`**, both `<= 0.10` |
| **`cm_drift_over_a`** | `0.1981` | `0.0875` | `0.1330` | `<= 0.50` |
| **`Q0/Q1` (nom / sys_min)** | `16.749` / `5.505` | `100.0` / `100.0` | **`100.0` / `100.0`** | Tier-2 `>= 10` |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `6.872` / `5.804` | **`9.010` / `5.463`** | **`+2.138 nm` nom**, `-0.341 nm` sys |
| **`lambda0_nm` (`detuning_nm`)** | `442.599` (`2.599`) | `444.208` (`4.208`) | **`444.106` (`4.106`)** | `-0.102 nm` closer to `440 nm` |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5224` | **`0.8424` / `1.4457` (`-31.7%` vs L3)** | **`+0.0063` `Gamma`**, **`-5.04%` `S_wall`** |
| **Fabrication Gates** | `N=790, AR=2.3877, w=48.66` | `N=128, AR=2.7305, w=58.32, w_edge=135.16` | **`N=136, 2r0=62.50nm, t=170.3nm, AR=2.7248, w_min=58.230nm, w_edge=137.100nm`** | **100% PASS, lower `AR`** |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `ood` (`0.4451`) | `ood` (`0.4168`) | Slightly lower `ood`, needs 3D FDTD |

### Key Verified Findings & Peak Pareto Variants
1. **Why the Cross-Synthesis Unlocked `all_6_targets_met = true` and `SCORE = 2.567919`**:
   - **Softened Two-Stage `erf` (`delta_c = 0.0743, L_m = 710 nm; delta_c2 = 0.0120, L_m2 = 1210 nm`)**: Lowering `delta_c` (`0.085 -> 0.0743`) with stronger outer-wing grading (`delta_c2: 0.006 -> 0.0120`) on `N_x = 34` pushed `Q_ideal` above `334k` and `Q_worst` past `15,400`, lifting `SCORE` from `1.7979` (`Call #9534`) to `2.2104` (`Call #9581`) once `lambda0` was centered cleanly.
   - **Slightly Wider Solid-Core Ridge (`W_beam = 543.6 nm, y0 = 101.85 nm`) + Stronger `Hermite-Y` (`dy_m = -2.90 nm, dy2 = +2.80 nm, L_y = 560 nm`)**: Cut `S_wall` from `1.5224 -> 1.4457` (and down to `1.4414` at `Q_worst = 15,810.2` in `hy320_Ly550`, `Call #9942`), raising `Q_worst` to `15,747.1` and `Gamma_GaN` to `0.8424` while holding `dl_nom = 9.010 nm` and `Q0/Q1_sys_min = 100.0`.
   - **Precision `L_beam = 9624.0 nm` Tuning**: Extending `L_beam` from `9600 -> 9624 nm` widened `delta_lambda_sys_min` from `3.590 nm` (`Call #9634`) to `5.463 nm` (`Call #9963`) while keeping `L_beam` `2.0 nm` safely inside the `L_beam <= 9625 nm` plateau.
2. **Smooth Neighborhood Plateau Verification (`Exp 10`, `Calls #9944–#9958`)**:
   - All 6 perturbations around `hy290` (`L = 9623, 9625 nm`, `a0 = 132.06, 132.14 nm`, `t = 169.7, 170.3 nm`) remained strictly `all_6_targets_met = true` with `SCORE = 2.547908–2.567919`, `Q_worst = 15,725.8–15,747.1`, `S_wall = 1.4455–1.4465`, `dl_sys_min = 5.311–5.463 nm`, and `Q0/Q1_sys_min = 100.0`. (Earlier `Exp 8`, `Calls #9873–#9904`, similarly verified 10/10 smooth neighbors around `s_L96240_w5436_y1018_hy245` with `SCORE = 2.532105–2.559636`.)
3. **Highest-`Q_worst` / Lowest-`S_wall` Pareto Variant**: `hy320_Ly550` (`Call #9942`, `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/exp10_peak_and_audit.py`) reached **`Q_worst = 15,810.180`**, **`S_wall = 1.4414`**, **`Gamma_GaN = 0.8424`**, `SCORE = 2.565166`, `dl_sys_min = 5.425 nm`, `met = True`.

---

## Falsified Assumptions

1. **FALSIFIED — "Increasing `N_x` to `34` or widening `W_beam >= 543 nm` inherently cannot achieve `Q0/Q1_sys_min = 100.0` and `delta_lambda_sys_min > 5.4 nm` alongside `Q_worst >= 15,000`."**
   - *Evidence & Mechanism*: In Iter 24, `N_x = 34` failed `Q0/Q1` (`1.7–2.8`) because `a0 = 131.8` (`lam = 441.18`) triggered the `<443.4 nm` competing mode, or `W = 540` with stiff `delta_c = 0.09–0.10` and `L_beam = 9600` destabilized `M1`. Pairing `N_x = 34` with `W_beam = 543.6 nm, y0 = 101.85 nm`, softened two-stage `erf` (`delta_c = 0.0743`), `lambda0 ~ 444.0 nm`, and `L_beam = 9624 nm` held `Q0/Q1_sys_min = 100.0`, `dl_sys_min = 5.463 nm`, and `Q_worst = 15,747.1` (`SCORE = 2.567919`).
2. **FALSIFIED — "Extending `L_beam` cleanly above `9625 nm` (to `9626–9635 nm` or `9750–10000 nm`) monotonically improves `N_x = 34` performance, or widening `W_beam >= 544 nm` stays cliff-free."**
   - *Evidence & Mechanism*: Across both `W = 543.0` (`Exp 5–6`) and `W = 543.5` (`Exp 7`), `L_beam >= 9626 nm` suffered a sharp `Q_robust_sigma3` step drop (`15,478 -> 13,569` at `w5435_L9626`, `Call #9805`, `met = False`), while `L = 9750–10000 nm` inflated `S_wall` (`1.680–1.977`). Similarly, `W_beam = 544.0 nm` (`L9620_y1018_w544`, `Call #9707`, `SCORE = 1.9395, met = False`; `L9620_y1015_w544`, `Call #9703`, `Q0/Q1 = 3.7/3.3`) hit the transverse `M1` mode-crossing boundary. Keeping `L_beam = 9624.0 nm` and `W_beam = 543.6 nm` remains strictly inside the smooth basin.
3. **FALSIFIED — "Pushing `delta_c` down to `0.070–0.073` on `N_x = 34` safely increases `Q_worst` without systematic-corner mode delocalization."**
   - *Evidence & Mechanism*: `nx34_dc070_dc2_015_a1321` (`Call #9648`, `SCORE = 0.036553`, `Q0/Q1_sys = 0.3`) and `L9625_dc073_a1320` (`Call #9765`, `SCORE = 1.337348`, `dVm_sys_max = 0.3369 > 0.20`) failed systematic corners despite `Q_worst = 15,652–15,760`. Staying at `delta_c = 0.0743` preserves `dVm_sys_max = 0.0739 <= 0.10`.

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`, Colab GPU / HP Z840 PyMeep)**:
   - Include `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py` (`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1`, `SCORE = 2.567919`, `Q_worst = 15,747.1`, `ood_distance = 0.4168`) in the mandatory `FR-CAL-04` 3D FDTD batch validation (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) alongside Iter 24's `N_x = 32` design (`1.983745`) to confirm whether the `N_x = 34` `Q_worst` gain, `L = 9625->9626` boundary, and `lambda0 ~ 443.4 nm` competing-mode threshold hold in full 3D Maxwell.
2. **All-Hole 2.5D/3D Adjoint Optimization (`adjoint_25d`) Seeded from `best_ansatz.py`**:
   - Use `best_ansatz.py` as the starting seed for all-hole continuous coordinate adjoint optimization to push `S_wall < 1.40`, `Q_worst > 16,500`, `dl_sys_min >= 6.0 nm`, `Gamma_GaN >= 0.85`, and center `lambda0` toward `440–442 nm` while maintaining `Q0/Q1_sys >= 10` and `dVm_sys_max <= 0.08`.
3. **Regime B (`SiO2` / Sapphire Substrate) Check**:
   - Benchmark `dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1` and thicker-slab (`t = 180–195 nm`, `AR <= 2.80`) `N_x = 34` variants under Regime B substrate conditions.
