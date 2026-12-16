# Agent Report: Track2_Envelope_And_Detuning_Optimizer (Iteration 24)

SCORE=1.970684, Q_worst=12618.979, Q_ideal=251214.3, dl_sys_min=5.640, S_wall=1.5268, lam=444.249 (dfm1d_nx32_hermite_y_endtap_v1).

# Iteration 24 Report — Track2_Envelope_And_Detuning_Optimizer (`DFM-1D` Multi-Basis Envelope & Co-Scaling)

**Evaluator**: v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`), `eval_epoch: 8`  
**Starting Baseline**: `eat/candidate/cavity_design.py` (`dfm1d_nx32_solid_core_w540_t1715_v1`, Official Probe `Call #9100`: `SCORE = 1.946303`, `Q_worst = 12,385.894`, `Q_ideal = 213,095.304`, `Q_sys_min = 137,295.742`, `delta_lambda_sys_min = 5.560 nm`, `lambda0_nm = 444.183 nm`, `S_wall = 1.5332`, `Gamma_GaN = 0.8361`)  
**Final Exported Candidate**: `eat/candidates/Track2_Envelope_And_Detuning_Optimizer/best_ansatz.py` (`dfm1d_nx32_hermite_y_endtap_v1`, Official Probe `Call #9305`: **`SCORE = 1.970684`**)

---

## Hypothesis

1. **Wavelength Detuning Re-Centering via Co-Scaling**: Proportionally scaling `DFM-1D` planar and vertical dimensions (`a0, r0, t, W_beam, L_beam, y0, L_m, L_y`) or co-scaling `(a0, t, r0, delta_c, L_m)` downward can pull `lambda0_nm` from `444.183 nm` toward `440.0–442.5 nm` while testing whether systematic-corner single-mode separation (`Q0/Q1 >= 5.0`, `delta_lambda_sys_min >= 3.0 nm`) survives blue-shifting.
2. **Higher-Order Multi-Basis Coordinate Envelopes (`cx2`, `cx4`, `dy2`, `dy4`, Chebyshev, Outer Mirror Taper)**: Extending the single `erf` + Gaussian envelope of Iteration 23 with:
   - Longitudinal Hermite-Gaussian pitch shaping (`cx2 * L_m * u * exp(-u^2)` and `cx4 * L_m * u^3 * exp(-u^2)`) to flatten the cavity core and steepen the transition shoulder;
   - Transverse Gaussian-Hermite mode-gap shaping (`(dy_m + dy2 * u_y^2) * exp(-0.5 * u_y^2)` with tuned `L_y`) to deepen the transverse mode-gap barrier while drawing field out of the etched sidewalls (`S_wall` reduction, `Q_worst` increase);
   - Smooth quadratic outer-mirror adiabatic termination over `|n| = 28..32` (`end_dx`, `end_dy`) to reduce end-reflection impedance mismatch and widen `delta_lambda_sys_min`.
3. **Mirror Period Scaling (`N_x = 30–36`)**: Increasing `N_x` to `34` with compact beam length (`L_beam = 9600 nm`) or matched end-stubs can lift `Q_worst` toward `14,000+` if single-mode separation (`Q0/Q1`, `delta_lambda_sys_min`) can be preserved across systematic corners.

---

## Experiments

80 automated black-box probes (`Exp 1`–`Exp 6`) were executed via `eat_ctl.py probe` using the shared multi-basis `C2v`-symmetric generator `dfm1d_basis.py` and logged in `eat/candidates/Track2_Envelope_And_Detuning_Optimizer/probe_log.jsonl`:

- **Baseline Verification (`Call #9099`, `Call #9100`)**: Confirmed `eat/candidate/cavity_design.py` (`SCORE = 1.946303`).
- **Exp 1 (`exp1_coscale_and_basis.py`, 18 probes, `Calls #9105–9154`)**: Tested exact Maxwell proportional scaling to `440.0 nm` (`s = 0.990583`) and `441.5 nm` (`s = 0.993960`), AR-lowering co-scaling (`t = 166–168 nm, r0 = 31.8–32.0 nm`), longitudinal `cx2` (`±0.015, +0.030`), `cx4` (`+0.015`), dual-`erf` (`delta_c2 = ±0.015`), transverse `dy_m > 0` and `dy2`, outer mirror taper (`|n| = 27..32`), and `N_x = 34, 36`.
- **Exp 2 (`exp2_multi_basis_explore.py`, 20 probes, `Calls #9159–9214`)**: Tested co-scaled `a0 = 131.0–132.8 nm` with deeper chirps (`delta_c = 0.095–0.110, L_m = 600–670 nm`) and `cx2 > 0`, widened `W_beam = 543–544 nm` with `dy2 > 0`, `N_x = 34/36` at `L_beam = 9600–9960 nm`, smooth paired inner-hole shifts (`|n| = 1..4`), and Chebyshev `cheb_x`/`cheb_y` modulations.
- **Exp 3 (`exp3_bridge_detuning_and_qw.py`, 18 probes, `Calls #9220–9260`)**: Bridged `N_x = 34, L_beam = 9600–9700 nm` (`delta_c = 0.100–0.108`), isolated individual `cx2`, `dy2`, `L_y`, `W_beam`, and upward-`t` (`173–175 nm`) co-scaling, and tested `N_x = 33`, discovering `e3_dy2_+15_dym-18_t1715` (`Call #9243`, `SCORE = 1.947235`, `Q_worst = 12,622.5`).
- **Exp 4 (`exp4_nx_endstub_and_paired_basis.py`, 10 probes, `Calls #9263–9272`)**: Tested `N_x = 30, 31, 34` with matched `~670 nm` end-stubs (`L_beam = 9070, 9335, 10000 nm`), AR-reducing `(r0, t, a0)` co-scaling preserving `lambda0 ~ 444 nm`, and perturbations around `e3_dy2_+15_dym-18_t1715`.
- **Exp 5 (`exp5_final_polish.py`, 10 probes, `Calls #9275–9293`)**: Polished `(dy_m, dy2, L_y, cheb_y, a0, cx2, t, r0, end_tap)` around the Exp 3 leader, discovering `e5_dym-18_dy2+15_Ly650` (`SCORE = 1.952574`) and `e5_dym-18_dy2+15_endtap` (`SCORE = 1.961785`).
- **Exp 6 (`exp6_combine_winner.py`, 4 probes, `Calls #9295–9301`) & Final Export (`Call #9305`)**: Combined `L_y = 620–650 nm` with quadratic outer-mirror end-taper (`n_tap_start = 28`, `end_dx = -4.0 nm`, `end_dy = +1.5 nm`), exported `best_ansatz.py` (`dfm1d_nx32_hermite_y_endtap_v1`), and verified determinism, $C_{2v}$ symmetry, and final `eat_ctl.py probe` score (`Call #9305`).

---

## Results

### Baseline vs. Iteration 24 Track 2 Champion (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric | Iter 23 Promoted Champion (`eat/candidate/cavity_design.py`, `Call #9100`) | Iter 24 Track 2 Champion (`eat/candidates/Track2_Envelope_And_Detuning_Optimizer/best_ansatz.py`, `Call #9305`) | Delta / Change |
| :--- | :---: | :---: | :---: |
| **`SCORE`** | `1.946303` | **`1.970684`** | **`+0.024381` (`+1.25%`)** |
| **`Q_worst`** (`Q_robust_sigma3`) | `12,385.894` | **`12,618.979`** | **`+233.085` (`+1.88%`)** |
| **`Q_sys_min`** | `137,295.742` | **`141,701.477`** | **`+4,405.735` (`+3.21%`)** |
| **`Q_ideal`** (`Q_rad` / `Q_lat`) | `213,095.304` (`233.6k` / `2,436.6k`) | **`251,214.252`** (`274.1k` / `3,018.0k`) | **`+17.89%`** |
| **`Vm / (lambda0/n)^3`** | `3.1207` | **`3.1341`** | Inside Tier-2 `[2.0, 3.5]` |
| **`dVm_rel_sigma3nm` / `dVm_sys_max`** | `0.0368` / `0.0747` | **`0.0352`** / `0.0761` | Both `<= 0.10` (Tier-2) |
| **`cm_drift_over_a`** | `0.0839` | `0.0904` | `<= 0.50` |
| **`Q0_over_Q1` (nom / sys_min)** | `100.0` / `100.0` | **`100.0` / `100.0`** | Tier-2 `>= 10` |
| **`delta_lambda_nm` (nom / sys_min)** | `7.166` / `5.560` | `7.002` / **`5.640`** | **`+0.080 nm` sys_min** |
| **`lambda0_nm` (`detuning_nm`)** | `444.183` (`4.183`) | `444.249` (`4.249`) | Inside `[435, 445]` nm |
| **`Gamma_GaN` / `S_wall`** | `0.8361` / `1.5332` | **`0.8364` / `1.5268`** | **`-0.0064` `S_wall`** |
| **Fabrication Gates** | `N=128`, `2r0=62.80 nm`, `AR=2.7309`, `w_min=58.129 nm`, `w_edge=136.60 nm` | `N=128`, `2r0=62.80 nm`, `AR=2.7309`, `w_min=58.129 nm`, `w_edge=135.10 nm` | **100% PASS** |
| **Trust Region (`ood_distance`)** | `ood` (`0.4397`) | `ood` (`0.4397`) | Needs 3D FDTD check |

### Key Pareto Variants Observed
- **Highest `Q_worst` (`N_x = 34`, compact `L_beam = 9600 nm`)**: `e2_nx34_L9600_a1318_t170_dc100_Lm640` (`Call #9190`) reached **`Q_worst = 14,082.9`**, `Q_sys_min = 229,166.4`, `Q_ideal = 287,956.5`, `lambda0_nm = 441.179 nm`, `S_wall = 1.5284`, `Gamma_GaN = 0.8368`, at `SCORE = 0.768412` (`Q0/Q1 = 2.826/2.784`, `dl = 2.005/1.964 nm`).
- **Lowest `S_wall` + High `Q_worst` (`N_x = 32, W_beam = 543 nm, cx2 = +0.012`)**: `e2_w543_y101_t1695_a1322_cx012` (`Call #9172`) reached **`Q_worst = 13,555.3`**, **`S_wall = 1.4603`**, `Gamma_GaN = 0.8406`, `Q0/Q1 = 100.0/100.0`, `dl_nom = 9.079 nm`, at `SCORE = 1.730031` (`dl_sys_min = 3.460 nm`).
- **Best Multi-Basis Balanced Champion**: `best_ansatz.py` (`e6_Ly620_endtap_4_15`, `Call #9305`) raised `SCORE` to **`1.970684`**, `Q_worst` to **`12,619.0`**, `Q_sys_min` to **`141,701.5`**, `Q_ideal` to **`251,214.3`**, `dl_sys_min` to **`5.640 nm`**, and reduced `S_wall` to **`1.5268`**.

---

## Falsified Assumptions

1. **FALSIFIED — "Uniform proportional geometric scaling (`s = 0.9906–0.9940`) preserves `DFM-1D`'s `Q0/Q1 = 100.0` and `dl_sys_min >= 5.5 nm` while re-centering `lambda0_nm` to `440–441.5 nm`."**
   - In Exp 1 (`e1_scale440_full`, `Call #9105`, `lam = 439.505 nm`; `e1_scale4415_full`, `Call #9109`, `lam = 441.189 nm`), exact proportional scaling of all dimensions kept `Q_worst = 11,347–13,128` and `Vm = 3.14–3.15`, yet collapsed `Q0/Q1` (`3.26–3.35` nom, `2.25–2.39` sys_min) and `delta_lambda` (`2.52–2.57` nom, `2.32–2.35 nm` sys_min), cutting `SCORE` to `0.679–0.694`.
   - **Physical Cause**: Blue-shifting `lambda0` below `~442.8 nm` brings an upper-wavelength competing mode (`~443.8–446.5 nm` scaled) inside the evaluator's fixed-wavelength band around `440 nm`, and also narrows the margin at the `-5 nm t / +3 nm r0` blue-shifted systematic corner.
2. **FALSIFIED — "Adding positive longitudinal `cx2 >= 0.006` (`u*exp(-u^2)`), `cx4 > 0`, or dual-`erf` (`delta_c2 != 0`) directly improves `SCORE` on `W = 540–544 nm`."**
   - `e1_cx2_+015` (`Call #9118`) raised `Q_worst` to `13,179` (`S_wall = 1.5063`), and `e2_w543_y101_t1695_a1322_cx012` (`Call #9172`) reached `Q_worst = 13,555` (`S_wall = 1.4603`), but flattening the core pitch (`cx2 > 0`) softened the fundamental mode confinement at the systematic corner (`dl_sys_min = 3.46–3.66 nm`) and red-shifted `lambda0` (`444.3–445.9 nm`), reducing `SCORE` (`1.720–1.731`). Compensating by lowering `a0` to `132.0–132.3 nm` (`e3_cx2_+006_dc094_a1323`, `SCORE = 1.236`) triggered the `<442.8 nm` corner `dl_sys_min` drop (`1.619 nm`).
3. **FALSIFIED — "Extending `N_x` to `30, 31, 33, 34, 36` on the promoted `W = 540 nm` manifold beats `N_x = 32` in `SCORE`."**
   - In Exp 2–4, `N_x = 30` (`SCORE = 0.266`), `N_x = 31` (`1.392`), `N_x = 33` (`1.471`), `N_x = 34` (`0.301–0.768`), and `N_x = 36` (`0.247–1.285`) all scored below `N_x = 32` (`1.971`) due to either higher competing-mode `Q1` (`Q0/Q1 = 1.0–2.8` at `N_x = 34`) or narrower `dl_sys_min` (`0.71–2.50 nm`).
4. **FALSIFIED — "All 6 targets (`Q_worst >= 15,000`, `dl_sys_min >= 6.0 nm`, centered `detuning <= 2.5 nm`) can be simultaneously closed via low-dimensional analytical envelope tuning alone under `backend=v4.2`."**
   - Across 80 probes, `all_6_targets_met` remained `false`, revealing a strict surrogate trade-off on `N_x = 32` between `Q_worst >= 13.5k` (`S_wall <= 1.46`) vs. `dl_sys_min >= 5.5 nm` and `lambda0 <= 442.5 nm` vs. `Q0/Q1_sys_min >= 5.0`.

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`, Colab GPU / HP Z840 PyMeep)**:
   - Validate `eat/candidates/Track2_Envelope_And_Detuning_Optimizer/best_ansatz.py` (`SCORE = 1.970684`, `ood_distance = 0.4397`), `e2_nx34_L9600_a1318_t170_dc100_Lm640` (`Q_worst = 14,083`, `lambda0 = 441.18 nm`), and `e2_w543_y101_t1695_a1322_cx012` (`Q_worst = 13,555`, `S_wall = 1.4603`) in full 3D FDTD (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC). In particular, verify in 3D FDTD whether the `~443.8–446.5 nm` competing mode observed in v4.2 when `lambda0 < 442.8 nm` is a real physical nanobeam mode or a surrogate window artifact.
2. **Full-Coordinate 2.5D Adjoint Optimization (`adjoint_25d`)**:
   - Initialize `adjoint_25d` from `best_ansatz.py` (`SCORE = 1.970684`) with explicit minimax constraints on `delta_lambda_sys_min >= 5.6 nm` and `S_wall` minimization across all 128 hole coordinates $(x_i, y_i)$ to break the `Q_worst = 12.6k -> 15k+` barrier.
3. **Regime B (`SiO2` / Sapphire) Check**:
   - Evaluate `best_ansatz.py` and thicker-slab (`t = 180–195 nm`, `r0 = 33–35 nm`, `AR <= 2.80`) variants under Regime B substrate boundary conditions.
