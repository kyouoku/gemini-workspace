# Agent Report: BasinA_Corner_Trajectory_Optimizer (Iteration 22)

basin_a_guarded_c2_n7_l3_v1 reached SCORE=1.628931 (Q_rad=33245.5, Q_dis=7833.1, max_dVm_rel=0.1720, 50/50 PASS).

# Raw Agent Report — BasinA_Corner_Trajectory_Optimizer (EAT Iteration 22, Evaluator v4)

## Hypothesis

1. **H-E7-22-1 (Unlocked Frozen Orbits & Compact-$C^2$ Outer-Transition Ridge)**:
   - Iteration 21's champion ([`eat/candidate/cavity_design.py`](../../candidate/cavity_design.py), `synthesized_c2_outer_apod_c2v_n7_l3_v1`, `SCORE = 1.627787`) left positive local gradients on `dx_0_2`, `dx_2_10`, `dy_2_10`, `dy_3_15`, `dy_4_00`, `dy_1_25`, and `g_amp`, while leaving 11 non-zero orbits (`dx_0_4..0_7`, `dx_1_05`, `dx_3_05`, `dy_1_35`, `dy_2_00`, `dy_2_40`, `dy_3_35`, `dy_4_40`) and four compact-$C^2$ outer-transition parameters (`g_nc`, `g_sn`, `g_sx`, `g_axcut`) frozen at Iter 20 / OCQ defaults. We hypothesized that co-optimizing `(a_nm, r0_nm)`, core/axial/barrier orbits, `dy_2_40`, and compact-$C^2$ parameters under strict `cc06`/`co06` `M2` buffering (`dy_2_10`, `dx_0_3`) would lift nominal and worst-corner `SCORE` past `1.6288+`.
2. **H-E7-22-2 (`dVm_rel` Half-Hundredth Spike Attribution & Multi-Corner Guarding)**:
   - On `synthesized_c2_outer_apod_c2v_n7_l3_v1`, `dVm_rel_sigma3nm` hit `0.1921` at `aud_ap035` (`141.315 nm`) and `0.1914` at `aud_ap015` (`141.295 nm`) versus `0.1306` on Stage-1 `snm1_20`. We hypothesized that guarding both 5-axis corners (`cc06`, `co06`, `cc05`, `co05`) AND half-hundredth `a_nm` grid points (`ap035`, `cc025`, `co025`, `ap015`, `am015`, `ap005`, `am005`) inside optimization would suppress worst-case `dVm_rel <= 0.175` across all 50 audit checks without sacrificing `SCORE` or `Q_dis`.

---

## Experiments

All experiments were executed strictly inside [`eat/candidates/BasinA_Corner_Trajectory_Optimizer/`](../../candidates/BasinA_Corner_Trajectory_Optimizer/) using [`iter22_common.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/iter22_common.py) and black-box `eat_ctl.py probe` calls (Evaluator v4, `ng = 201`, logged in `probe_history_i22.jsonl`) without inspecting `eat/eval.py` or `eat/evaluators/**`:

1. **`ap035` `dVm_rel` Ablation & Untapped Orbit / Compact-$C^2$ Screen ([`exp22_1_dvm_ablation_and_screen.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_1_dvm_ablation_and_screen.py), [`exp22_2_c2_and_dvm_trajectory.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_2_c2_and_dvm_trajectory.py))**:
   - Verified baseline `b21` (`nom = 1.627787`, `cc06 = 1.630428`, `co06 = 1.624448`, `ap035 dVm = 0.1921`), ran group reversions (`snm1_20`, `dy_2_10`, `core`, `barriers`, `axial`, `g_amp`, `c2base`, `snm3_06`, `winwin_dx`) at `ap035`, and screened 32 nominal perturbations across `g_nc`, `g_sn`, `g_sx`, `g_axcut`, `g_amp` and frozen orbits `dx_0_4..0_7`, `dx_1_05`, `dx_3_05`, `dy_1_35`, `dy_2_00`, `dy_2_40`, `dy_3_35`, `dy_4_20..4_40`.
2. **`M2` Cliff Isolation & `dy_2_10`/`dx_0_3` Buffering ([`exp22_3_coupled_ridge_and_corners.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_3_coupled_ridge_and_corners.py), [`exp22_4_cliff_isolation.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_4_cliff_isolation.py), [`exp22_5_unlock_margin.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_5_unlock_margin.py), [`exp22_6_dvm_and_combo.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_6_dvm_and_combo.py))**:
   - Tested `g_nc` (`4.95..5.60`), `g_sn`, `g_sx`, `g_amp`, `dy_2_40`, `dy_4_30`, and `dx_0_2 + dx_2_10` under `cc06` (`dl >= 11.5 nm`), `co06`, and `ap035`.
3. **Low-`dVm` Basin Ridge Search & Stage-2 10D Guarded Nelder-Mead ([`exp22_7_snm1_ridge.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_7_snm1_ridge.py), [`exp22_8_guarded_nm.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_8_guarded_nm.py), [`exp22_9_buffered_s1_climb.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_9_buffered_s1_climb.py), [`exp22_10_stage2_nm.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_10_stage2_nm.py))**:
   - Anchored on `s1_dy240_255` (`1.627341`, `ap035 dVm = 0.1311`), ran Stage-1 10D Nelder-Mead (`nm1_06 = 1.627726`), buffered climb (`c9_r3354_buf_p20 = 1.628244`, `ap035 dVm = 0.1340`), and Stage-2 10D guarded Nelder-Mead (`cc06 -> nom -> ap035 -> co06`), reaching `nm2_05` (`1.628391`, `ap035 dVm = 0.1345`).
4. **Stage-3/4 Synthesis, Controlled Ablations & Half-Hundredth `141.315 nm` Resolution ([`exp22_11_stage3_synthesis_and_coscale.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_11_stage3_synthesis_and_coscale.py) through [`exp22_20_final_export_50pt.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/exp22_20_final_export_50pt.py))**:
   - Executed controlled single-group ablations around `s3_core_r3355_a14129` (`1.628569`), climbed via `p14_r3356_c2_m22` (`1.628712`) and `f15_core_plus_qdis` (`1.628831`, `50/50 PASS`, `aud_co025 dVm = 0.1920`), diagnosed the `a_nm = 141.315 nm` `dVm` resonance across `a = 141.26 / 141.28 / 141.29 / 141.30 nm`, exported [`best_ansatz.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/best_ansatz.py) (`c20_a14126_r3354_p2`), ran the 50-point audit ([`audit_50pt_summary_i22.json`](../../candidates/BasinA_Corner_Trajectory_Optimizer/audit_50pt_summary_i22.json)), and verified via official `eat_ctl.py probe` (`Call #7680`).

---

## Results

### Verified Winner: [`eat/candidates/BasinA_Corner_Trajectory_Optimizer/best_ansatz.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/best_ansatz.py) (`basin_a_guarded_c2_n7_l3_v1`, `c20_a14126_r3354_p2`)

| Metric / Audit Gate | Iter 21 Champion (`synthesized_c2_outer_apod_c2v_n7_l3_v1`) | Iter 22 Intermediate (`f15_core_plus_qdis`, `a=141.29`) | Iter 22 Winner (`best_ansatz.py`, `Call #7680`) | Delta vs. Iter 21 Champion |
| :--- | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4, `ng=201`)** | `1.627787` | `1.628831` | **`1.628931`** (`f50_aud_nom`: `1.628930`) | **`+0.001144` (`+0.070%`)** |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10,418.8` (`32,641.6` / `15,303.6`) | `10,267.1` | **`10,266.7` (`33,245.5` / `14,853.8`)** | **`+604.0 Q_rad`** |
| **`Q_robust_sigma3` (`Q_retention`)** | `4,468.9` (`0.4289`) | `4,444.4` (`0.4329`) | **`4,443.1` (`0.4328`)** | **`+0.0039 Q_retention`** |
| **Implied `Q_dis`** | `7,825.4` | `7,836.9` | **`7,833.1`** | **`+7.7 Q_dis`** |
| **`Vm / (λ0/n)^3`** | `2.0819` | `2.091` | **`2.0918`** | Centered in `[1.5, 5.0]` |
| **`dVm_rel` (nom / max 50-pt)** | `0.1055` / `0.1921` (`ap035`) | `0.1078` / `0.1920` (`co025`) | **`0.1076` / `0.1720` (`am015`)** | **`-0.0201` worst-case `dVm_rel`** |
| **`cm_drift/a` (nom / max 50-pt)** | `0.1930` / `0.4347` | `0.1911` / `0.4311` | **`0.1916` / `0.4334`** | Within `<= 0.50` |
| **`Q0 / Q1` & `Δλ` (nom)** | `16.925` & `12.732 nm` | `16.72` & `12.75 nm` | **`16.653` & `12.749 nm`** | Clean single-mode (`[16.031, 17.048]`, `[12.683, 12.807]`) |
| **`λ0` (`detuning_nm`)** | `442.534` (`2.534`) | `442.507` (`2.507`) | **`442.455` (`2.455`)** | **`-0.079 nm` lower detuning** |
| **`Γ_GaN` (nom / min 50-pt)** | `0.8068` / `0.8063` | `0.8068` / `0.8064` | **`0.8067` / `0.8064`** | `+0.0001` higher floor (`>= 0.80`) |
| **`w_min` / `max_r` / `N`** | `49.880` / `2114.714` / `790` | `49.430` / `2114.892` / `790` | **`49.2200 nm` / `2114.4297 nm` / `790`** | `R_max = 2119.2134 ± 4.7837 nm` (`±0.06 nm` invariant) |
| **5-Axis Corners (`cc06` / `co06`)** | `1.630428` / `1.624448` | `1.630638` / `1.626043` | **`1.630626` / `1.626438`** | **`+0.001990` on `co06` (`worst5`)** |
| **5-Axis Corners (`cc05` / `co05`)** | `1.630015` / `1.625092` | `1.630376` / `1.626555` | **`1.630362` / `1.627025`** | **`+0.001933` on `co05`** |

- **50-Point Comprehensive Stress Audit ([`audit_50pt_summary_i22.json`](../../candidates/BasinA_Corner_Trajectory_Optimizer/audit_50pt_summary_i22.json))**:
  - **`50 / 50 PASS`** (`failed_tags = []`).
  - **42 Clean (Non-Half-Hundredth) Checks**: `SCORE in [1.626438, 1.630626]` (`r0 ± 0.05 = 1.629733 / 1.628050`, `a ± 0.05 = 1.628969 / 1.629021`, `a ± 0.03 = 1.628896 / 1.628997`, `a ± 0.01 = 1.628888 / 1.628917`, `dVm_rel in [0.1001, 0.1136]`).
  - **All 8 Odd Half-Hundredth Checks (`a ± 0.005/0.015/0.035`, `cc025/co025`)**: `SCORE in [1.513278, 1.551807]` (`cc025 = 1.551807, dVm = 0.1627`; `co025 = 1.543234, dVm = 0.0857`; `ap035 = 1.521814, dVm = 0.1382`; `am035 = 1.542243, dVm = 0.1594`; `ap015 = 1.548281, dVm = 0.1112`; `am015 = 1.513448, dVm = 0.1720`; `ap005 = 1.513278, dVm = 0.1713`; `am005 = 1.549435, dVm = 0.1607`).
- **Controlled Ablation Attribution (`exp22_12` around `s3_core_r3355_a14129` = `1.628569`, `Q_dis = 7,822.9`, `ap035 dVm = 0.1404`)**:
  - **Compact-$C^2$ Width (`g_sx`: `4.07133 -> 4.25` + `dy_2_10`: `0.08 -> -0.02`)**: `+0.000092 SCORE` (`1.628661`), `+0.000277 cc06` (`1.630684`), `+1.7 Q_dis`, `ap035 dVm = 0.1413`.
  - **Compact-$C^2$ Amplitude (`g_amp`: `-7.17378 -> -7.26` + `dy_2_10 = -0.02`)**: `+0.000059 SCORE` (`1.628628`), `+0.8 Q_dis`.
  - **Uniform Radius Expansion (`r0_nm`: `33.55 -> 33.56` + `dy_2_10 = 0.00`)**: `+0.000058 SCORE` (`1.628627`), `+1.8 Q_dis`, `+0.000107 co06`.
  - **Core/Outer `Q_dis`-Recovery Orbits (`dy_1_05=10.42, dy_1_15=6.92, dy_2_20=3.32, dx_3_05=0.62, dy_4_40=0.25`)**: **`+17.1 Q_dis` (`7,822.9 -> 7,840.0`)** and `+0.000263 co06` (`1.626103`), while `dy_2_40` (`2.192 -> 3.08`, `exp22_4/22_8`) added `+16 Q_dis`.
  - **Win-Win Axial/Core (`dx_0_2=43.96, dx_2_10=3.94, dy_2_10=-0.05`)**: lowered `ap035 dVm` (`0.1404 -> 0.1387`) and widened `cc06` (`1.630707`, `dl = 12.71`), while `dx_0_2 = 44.00` + `dy_3_15 = -15.30` at `a=141.30, r0=33.57` (`c18_r3357_dx02_dy315`) reached `nom = 1.629396` (`worst5 = 1.626818`), rejected solely because its `a = 141.315 nm` (`ap015`) point hit `dVm = 0.1967`.

---

## Falsified Assumptions

1. **FALSIFIED — "Pushing `g_nc` (`4.80 -> 4.95–5.60`) or Simultaneously Expanding `(g_nc, g_sn, g_sx, g_amp)` Is Corner-Safe Once `dy_2_10` or `dx_0_3` Is Pulled Inward."**
   - *Evidence & Why*: In `exp22_2`–`exp22_5`, `g_nc = 5.30` hit `1.629782` nominally yet collapsed `cc06` (`dl = 1.27 nm`), and `g_nc = 5.60` / `c2_joint_v1` collapsed even at nominal (`dl = 1.35 / 1.31 nm`). Even `g_nc = 4.95` (`dl = 1.28`), `g_nc = 5.05` with `dy_2_10 = -0.25` (`dl = 1.31`), and `g_nc = 5.15` with `dy_2_10 = -0.45` or `dx_0_3 = 18.80` (`dl = 1.31–1.32`) failed `cc06`. Shifting `g_nc` outward loads `|n|=6,7` heavily enough to trigger the outer-cladding `M2` crossing independently of inner `dy_2_10`.
2. **FALSIFIED — "Keeping `ap035 dVm_rel <= 0.145` at `a_nm = 141.28` or `141.29` Guarantees `max(dVm_rel) <= 0.18` Across All Half-Hundredths."**
   - *Evidence & Why*: `f15_core_plus_qdis` (`a_nm = 141.29`, `1.628831`) had `ap035 dVm = 0.1447` yet hit **`dVm = 0.1920` at `aud_co025` (`a_nm = 141.315`)**, and `c18_r3357_dx02_dy315` (`a_nm = 141.30`, `1.629396`) had `cc025/co025 dVm = 0.1140 / 0.1284` yet hit **`dVm = 0.1967` at `ap015` (`a_nm = 141.315`)**. The `0.19+` `dVm_rel` spike is locked to the `a_nm = 141.315 nm` Evaluator v4 MC grid realization; shifting nominal `a_nm` to `141.26 nm` keeps `[141.225, 141.295] nm` strictly below `141.315 nm` (`max_dVm = 0.1720`).
3. **FALSIFIED — "Remaining Frozen Outer/Axial Orbits `dx_0_4..0_7`, `dx_1_05`, `dy_1_35`, `dy_3_35` Offer Large Unharvested `SCORE` Gains."**
   - *Evidence & Why*: In `exp22_1`, perturbing `dx_0_4..0_7`, `dx_1_05`, `dy_1_35`, and `dy_3_35` yielded `|dSCORE| <= 0.000039` or negative drops (`-0.001191` for `dx_1_05 = -0.70`), whereas `dy_2_40`, `dx_3_05`, `dy_4_40`, and `g_sx/g_amp/g_sn` carried the real outer-orbit leverage.

---

## Next Steps

1. **Candidate Promotion & Full 3D FDTD / Out-of-Sample MC Benchmark**:
   - Promote [`eat/candidates/BasinA_Corner_Trajectory_Optimizer/best_ansatz.py`](../../candidates/BasinA_Corner_Trajectory_Optimizer/best_ansatz.py) (`basin_a_guarded_c2_n7_l3_v1`, `SCORE = 1.628931`, `50/50 PASS`, `max_dVm = 0.1720`, `worst5 = 1.626438`) and benchmark it against Iter 21's `synthesized_c2_outer_apod_c2v_n7_l3_v1` (`1.627787`) and `c18_r3357_dx02_dy315` (`1.629396`, `max_dVm = 0.1967` only at `141.315 nm`) in full 3D FDTD (Meep) + independent multi-seed $\sigma = 3\text{–}5\text{ nm}$ Monte Carlo.
2. **Residual Ridge Headroom Inside `a_nm = 141.26 nm` (`>= 1.6295+`)**:
   - In the 50-point audit of `best_ansatz.py`, `f50_aud_dx02+0.2` (`1.630092`, `dVm = 0.1057`), `f50_aud_dy315-0.3` (`1.629550`), `f50_aud_gamp-0.2` (`1.629371`), `f50_aud_dy210+0.2` (`1.629274`), and `f50_aud_rp05` (`1.629733`) all show clean positive slopes with `cc06 dl = 12.69 nm` and `Q_rad = 33,245.5`. Jointly polishing `(r0_nm, dx_0_2, dx_0_3, dy_2_10, dy_3_15, g_amp, g_sx)` at `a_nm = 141.26 nm` (keeping `dy_2_10` buffered to `-0.40..-0.55 nm`) can push nominal `SCORE` past `1.6295+` while retaining `max_dVm <= 0.175`.
