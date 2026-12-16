# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 8 Active — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`, non-L3 minimax `Q_worst`, `AR <= 2.80`, systematic corners, `S_wall`)**:
> - **Epoch 7 Archive (Iterations 16–22, Evaluator v4 L3 baseline)**: Frozen at [`eat/archive/baseline_l3_iter22.py`](../../archive/baseline_l3_iter22.py) (`SCORE = 1.632149` under v4; **`SCORE = 0.095727`, `Q_worst = 286.575`** under v4.2) and documented in [`eat/knowledge/raw/iter_22_Synthesis_Auditor_Lander.md`](./raw/iter_22_Synthesis_Auditor_Lander.md).
> - **Historical Epochs 1–3 (Iterations 1–15)**: Archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Epoch 8 Cross-Track Leaderboard (Iteration 23 — Evaluator v4.2, `regime=A_airbridge`)

| Metric / Gate | Frozen L3 Baseline (`baseline_l3_iter22.py`, `Call #9085`) | Track 1 (`pinned_w1_modegap`, `Call #9086`) | **Track 2 (`dfm1d_nx32_solid_core`, Promoted, `Call #9087` / `eval`)** | Track 3 (`mpl_wgm_m17_n6_17_17`, `Call #9088`) | Track 4 (`cpc_shu_n8_opt5_23`, `Call #9089`) | Rev4 Tier-1 / Tier-2 Target |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Track & Schema** | Frozen L3 (`infinite_slab`) | `track1_2d_topo` (`infinite_slab`) | **`track2_1d_ladder` (`nanobeam`)** | `track3_wgm_disk` (`disk`) | `track4_aperiodic_sub` (`infinite_slab`) | Non-L3 enforced |
| **`SCORE` (v4.2)** | `0.095727` | `0.660059` (`6.90x`) | **`1.946303` (`20.33x` vs L3)** | `0.764254` (`7.98x`) | `0.083850` (`0.88x`) | Maximize |
| **`Q_worst`** | `286.575` (`Q_sys_min`) | `1,509.998` (`Q_sys_min`) | **`12,385.894` (`43.22x` vs L3)** | `1,515.269` (`Q_sys_min`) | `1,752.546` (`Q_sys_min`) | `>= 3x` L3 / Tier-2 `>= 1.5e4` |
| **`Q_robust_sigma3`** | `4,483.209` | `1,852.116` | **`12,385.894`** | `1,692.232` | `1,989.394` | Minimax component 1 |
| **`Q_sys_min`** | `286.575` | `1,509.998` | **`137,295.742` (`479.1x`)** | `1,515.269` | `1,752.546` | Minimax component 2 |
| **`Q_ideal` (`Q_rad`/`Q_lat`)** | `10,495.4` (`33.7k`/`15.2k`) | `4,173.0` (`5.48k`/`17.5k`) | **`213,095.3` (`233.6k`/`2,436.6k`)** | `1,812.6` (`1.84k`/`134.1k`) | `2,942.3` (`3.85k`/`12.4k`) | `>= 2e4` / `5e4–2e5` |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `4.0134` | **`3.1207`** | `6.0171` (**FAIL** `>5.0`) | `5.8595` (**FAIL** `>5.0`) | `[1.5, 5.0]` (`[2.0, 3.5]`) |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` (**FAIL**) | `0.0654` / `0.1915` | **`0.0368` / `0.0747`** | `0.0194` / `0.0135` | `0.0626` / `0.2505` (**FAIL**) | `<= 0.20` (`<= 0.10`) |
| **`cm_drift_over_a`** | `0.1981` | `0.5597` (**FAIL** `>0.50`) | **`0.0839`** | `0.0069` | `0.2583` | `<= 0.50` |
| **`Q0/Q1` (nom / sys)** | `16.749` / `5.505` | `6.656` / `6.093` | **`100.0` / `100.0`** | `47.285` / `34.534` | `8.650` / `5.335` | `>= 5.0` (`>= 10`) |
| **`dl_nm` (nom / sys)** | `12.732` / `9.093` | `6.254` / `6.158` | **`7.166` / `5.560`** | `2.684` / `2.544` (**FAIL**) | `3.139` / `3.022` | `>= 3.0 nm` (`>= 6.0 nm`) |
| **`lambda0_nm` (`detuning`)** | `442.599` (`2.599`) | `442.617` (`2.617`) | **`444.183` (`4.183`)** | `442.041` (`2.041`) | `441.781` (`1.781`) | `[435, 445]` nm |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.7349` (**FAIL**) / `2.9192` | **`0.8361` / `1.5332` (`-27.6%`)** | `0.8588` / `0.9576` | `0.7781` / `2.4968` | `Gamma >= 0.75` (`0.80`), min `S_wall` |
| **Fab Gates (`w_min`/`AR`)** | `48.66` / `2.3877`, `N=790` | `70.76` / `2.4350`, `N=728` | **`58.13` / `2.7309`, `N=128`, `w_edge=136.6`** | `54.94` / `2.5643`, `N=40`, `w_edge=177.0` | `52.60` / `2.4612`, `N=832` | `w >= 40`, `AR <= 2.80`, `2r0 >= 60` |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `in_domain` (`0.0`) | **`ood` (`0.4397`)** | `ood` (`0.2673`) | `boundary` (`0.0`) | **FR-CAL-04 3D FDTD check** |

---

## 2. Iteration 23 Strategic Breakthrough & Cross-Track Audit

1. **Promoted Champion — Track 2 `DFM-1D` (`eat/candidate/cavity_design.py`, `SCORE = 1.946303`, `Q_worst = 12,385.894`)**:
   - Replacing the L3 defect with a corrugation-free wide GaN nanobeam (`L_x = 9600 nm, W_y = 540 nm, t = 171.5 nm, N = 128` holes, `2r0 = 62.80 nm, AR = 2.7309`) with an unetched ~140 nm central solid core flanked by two `erf`-chirped hole rows (`a0 = 132.85 nm, delta_c = 0.09, L_m = 700 nm, y0 = 102 nm, dy_m = -1.2 nm`) locks the fundamental TE mode inside the solid core (`Gamma_GaN = 0.8361`, `S_wall = 1.5332`, `-27.6%` vs L3 `2.1177`).
   - Beats the frozen Epoch 7 L3 baseline by **`20.33x` in `SCORE`**, **`43.22x` in `Q_worst`**, and **`479.1x` in `Q_sys_min`** (`137,295.7`), clearing every Tier-1 fabrication, mode-volume, stability (`dVm_sys_max = 0.0747`), single-mode (`Q0/Q1 = 100.0`, `dl_sys_min = 5.560 nm`), and confinement gate.
   - Phase 2 local refinement (`refine_t2.py`, 8 probes) confirmed `best_ansatz.py` sits on a flat basin plateau (`1.9437–1.9463`), with `r6_um05` raising `Q_worst` to `12,524.9` (`S_wall = 1.5285`) at the cost of narrower `dl_sys_min` (`4.646 nm`, `SCORE = 1.870173`).
2. **Speciation Protection Across Tracks 1, 3, and 4 (All Preserved in `eat/candidates/<role>/best_ansatz.py`)**:
   - **Track 1 (`pinned_w1_modegap_hetero_c2v_t1_v1`, `SCORE = 0.660059`, `Q_worst = 1,510.0`)**: Eliminated L3's systematic cliff (`dVm_sys_max = 0.1915`, `Q0/Q1_sys_min = 6.093`, `dl_sys_min = 6.158 nm`, `in_domain`), outperforming `SC-DV-MBC` (`max SCORE = 0.013348`). Remaining gaps: `cm_drift = 0.5597 > 0.50`, `Gamma_GaN = 0.7349 < 0.75`, `Q_rad = 5,481`, `S_wall = 2.9192`.
   - **Track 3 (`mpl_wgm_m17_n6_17_17_v1`, `SCORE = 0.764254`, `Q_worst = 1,515.3`)**: Matching `R_disk = 696 nm` to `M0 = 17` staggered rings `[6, 17, 17]` achieved the lowest `S_wall = 0.9576`, highest `Gamma_GaN = 0.8588`, and near-zero systematic drift (`dVm_sys_max = 0.0135`, `cm_drift = 0.0069`), with remaining gaps `Vm = 6.0171 > 5.0`, `dl_sys_min = 2.544 < 3.0 nm`, and `Q_rad = 1,837.5`.
   - **Track 4 (`track4_cpc_shu_n8_opt5_23`, `SCORE = 0.083850`, `Q_worst = 1,752.5`)**: Concentric golden-twist `CPC-SHU` (`N0=8`, 16 rings, `N=832`) restored isotropic radial Bragg confinement (`Q_lat = 12,436` up to `85,166` in `cpc_sc`), clearing single-mode corner gates (`Q0/Q1_sys = 5.335`, `dl_sys = 3.022 nm`), with remaining gaps `Vm = 5.8595 > 5.0`, `dVm_sys_max = 0.2505 > 0.20`, and `Q_rad = 3,854.2`.

---

## 3. Bottleneck Decomposition & Next Priorities (Iteration 24+)

1. **Priority 1 — Mandatory 3D FDTD Grounding (`FR-CAL-04`, Colab GPU / Z840 PyMeep)**:
   - Both top-scoring designs are OOD relative to the legacy 2D calibration pool: Track 2 (`ood_distance = 0.4397`) and Track 3 (`ood_distance = 0.2673`). Before deeper surrogate optimization, validate Track 2 (`best_ansatz.py` + `c6_a1322_t168_w545_y100`), Track 1 (`best_ansatz.py`), Track 3 (`best_ansatz.py` + `opt_c_700_r36p5_010`), Track 4 (`best_ansatz.py`), and `baseline_l3_iter22.py` in full 3D FDTD (nominal + systematic corners + $\sigma=3\text{ nm}$ MC) and recalibrate if rank correlation shifts.
2. **Priority 2 — Closing Track 2 Stretch Targets (`Q_worst: 12.4k -> >= 15k`, `detuning: 4.18 nm -> <= 2.5 nm`)**:
   - Track 2's systematic floor (`Q_sys_min = 137.3k`) is solved; the binding bottleneck is `Q_robust_sigma3 = 12,385.9` (`all_6_targets_met = false`). Multi-hole adiabatic mirror termination (`|n|=28..32`) and full-coordinate 2.5D adjoint optimization (`adjoint_25d`) should push `S_wall` below `1.35` and `Q_worst >= 15,000` while centering `lambda0` closer to `440–442 nm`.
3. **Priority 3 — Track-Specific Adjoint & Regime B (`SiO2` / Sapphire) Expansion**:
   - Track 1 (`W1`): 2.5D adjoint coordinate shaping to fix `cm_drift <= 0.45`, `Gamma_GaN >= 0.75`, and `Q_rad > 20k`.
   - Track 3 (`MPL-WGM`): Double-sided radial waveguide disk (balancing WGM field across staggered rings) + Regime B (`t <= 200 nm`) evaluation where high `n_eff` excels on sapphire.
   - Track 4 (`CPC-SHU` / `Stampfli-QC12`): All-hole 2.5D adjoint shaping to lift `Q_rad` above `15k` and reduce `Vm <= 5.0`, plus Regime B sapphire validation.
