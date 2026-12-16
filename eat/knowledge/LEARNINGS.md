# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Epoch 8 Active — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)**:
> - **Epoch 7 Archive (Iterations 16–22, Evaluator v4)**: Archived in [`eat/archive/baseline_l3_iter22.py`](../../archive/baseline_l3_iter22.py) and [`eat/knowledge/raw/iter_22_Synthesis_Auditor_Lander.md`](./raw/iter_22_Synthesis_Auditor_Lander.md).
> - **Epochs 1–3 Archive (Iterations 1–15)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured claims with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4.2, Epoch 8)

1. **Frozen Epoch 7 L3 Baseline Grounding (`eat/archive/baseline_l3_iter22.py`, `Call #9085`)**:
   - Under Evaluator v4.2 systematic-corner + `S_wall` auditing, the Iter 22 `n=7` L3 needle-eye champion (`N = 790`, `t = 160.0 nm`, `2r0 = 67.01 nm`, `AR = 2.3877`, `w_min = 48.66 nm`) collapses to **`SCORE = 0.095727`**, **`Q_worst = Q_sys_min = 286.575`** (vs `Q_robust_sigma3 = 4,483.209`, `Q_ideal = 10,495.368`), **`dVm_sys_max = 1.0167`**, and `S_wall = 2.1177` (with `Vm = 2.1032`, `Gamma_GaN = 0.8066`, `Q0/Q1_sys_min = 5.505`, `dl_sys_min = 9.093 nm`).

2. **Promoted Iter 23 Champion — Track 2 `DFM-1D` (`eat/candidate/cavity_design.py`, `dfm1d_nx32_solid_core_w540_t1715_v1`, `eat_ctl.py eval` & `Call #9087`)**:
   - **Geometry & Gates (100% PASS)**: `slab_shape = "nanobeam"`, `L_beam = 9600.0 nm`, `W_beam = 540.0 nm`, `t = 171.5 nm`, `r0 = 31.4 nm` (`2r0 = 62.80 nm >= 60 nm`), `AR = 2.7309 <= 2.80`, `N = 128` holes (`N_x = 32`, `a0 = 132.85 nm`, `y0 = 102.0 nm`, `delta_c = 0.09`, `L_m = 700.0 nm`, `dy_m = -1.2 nm`, `L_y = 700.0 nm`), `w_min = 58.129 nm >= 40.0 nm`, `w_edge = 136.60 nm >= 40.0 nm`, exact $C_{2v}$ symmetry, deterministic.
   - **Official `eat_ctl.py eval` Metrics**: **`SCORE = 1.946303`** (**`20.33x`** L3), **`Q_worst = 12,385.894`** (**`43.22x`** L3), **`Q_sys_min = 137,295.742`** (**`479.1x`** L3), `Q_ideal = 213,095.304` (`Q_rad = 233,572.369`, `Q_lat = 2,436,601.718`), `Vm = 3.1207`, `dVm_rel_sigma3 = 0.0368`, `dVm_sys_max = 0.0747`, `cm_drift_over_a = 0.0839`, `Q0/Q1 = 100.0` (`100.0` sys_min), `delta_lambda = 7.166 nm` (`5.560 nm` sys_min), `lambda0 = 444.183 nm`, `Gamma_GaN = 0.8361`, **`S_wall = 1.5332`** (`-27.6%` vs L3 `2.1177`), `ood_distance = 0.4397` (`ood`).
   - **Mechanism & Flat Basin**: Shortening `a0` from `162 nm` to `132.85 nm` at `W_beam = 540 nm, y0 = 102 nm, t = 171.5 nm` locks the fundamental TE dielectric mode into the ~140 nm unetched central solid core, while `N_x = 32` eliminates competing end/band-edge modes (`Q0/Q1 = 100.0`). Phase 2 local probes (`refine_t2.py`, 8 probes) confirmed a broad plateau (`SCORE = 1.9437–1.9463` across `(a0, t, r0, L_y, end_dy)`), while Track 2 Exp 6 (`c6_a1322_t168_w545_y100`, `SCORE = 1.665633`) reached `Q_worst = 13,135.6`, `S_wall = 1.4201`, `Gamma_GaN = 0.8428` (`dl_sys_min = 3.217 nm`).

3. **Track 1 Champion (`pinned_w1_modegap_hetero_c2v_t1_v1`, `Call #9086`)**:
   - **Geometry & Metrics**: `slab_shape = "infinite_slab"`, `N = 728` (shell-locked `R_max = 2114.1111 nm`), `a = 143.6 nm`, `r0 = 34.25 nm` (`2r0 = 68.50 nm`), `t = 166.8 nm`, `AR = 2.4350`, `w_min = 70.757 nm`, `in_domain` (`ood = 0.0`). **`SCORE = 0.660059`** (**`6.90x`** L3), **`Q_worst = Q_sys_min = 1,509.998`** (**`5.27x`** L3), `Q_robust = 1,852.116`, `Q_ideal = 4,172.988`, `Vm = 4.0134`, `dVm_sys_max = 0.1915`, `Q0/Q1 = 6.656` (`6.093` sys_min), `delta_lambda = 6.254` (`6.158 nm` sys_min), `lambda0 = 442.617 nm`. Remaining gaps: `cm_drift_over_a = 0.5597` (`> 0.50`, though `e16_ny150` cleared `0.2713` at `SCORE = 0.559009`), `Gamma_GaN = 0.7349` (`< 0.75`), `S_wall = 2.9192`. Variant `e14f_7_mg_dy_nm` reached `Q_worst = 1,835.133` (`6.40x` L3).

4. **Track 3 Champion (`mpl_wgm_m17_n6_17_17_v1`, `Call #9088`)**:
   - **Geometry & Metrics**: `slab_shape = "disk"`, `R_disk = 696.0 nm`, `t = 179.5 nm`, `r0 = 35.0 nm` (`2r0 = 70.00 nm`), `AR = 2.5643`, `N = 40` (`N_list = [6, 17, 17]`, `R = [215, 388, 484] nm`, outer stagger `pi/17`), `w_min = 54.944 nm`, `w_edge = 177.0 nm`, `ood = 0.2673`. **`SCORE = 0.764254`** (**`7.98x`** L3), `Q_worst = Q_sys_min = 1,515.269`, `Q_robust = 1,692.232`, `Q_ideal = 1,812.646`, `dVm_rel = 0.0194`, **`dVm_sys_max = 0.0135`**, **`cm_drift_over_a = 0.0069`**, `Q0/Q1 = 47.285` (`34.534` sys_min), **`Gamma_GaN = 0.8588`**, **`S_wall = 0.9576`** (lowest across all tracks). Remaining gaps: `Vm = 6.0171` (`> 5.0`), `delta_lambda = 2.684` (`2.544 nm` sys_min, `< 3.0 nm`, though `opt_c_700_r36p5_010` cleared `dl_sys = 3.192 nm` at `SCORE = 0.758486`).

5. **Track 4 Champion (`track4_cpc_shu_n8_opt5_23`, `Call #9089`)**:
   - **Geometry & Metrics**: `slab_shape = "infinite_slab"`, `N = 832` (16 concentric golden-angle-twisted rings, `N0 = 8, r_core = 180, a_r = 126, a_t = 136 nm`), `r0 = 35.45 nm` (`2r0 = 70.90 nm`), `t = 174.5 nm`, `AR = 2.4612`, `w_min = 52.604 nm`, `boundary` (`ood = 0.0`). **`SCORE = 0.083850`**, `Q_worst = Q_sys_min = 1,752.546` (`6.12x` L3), `Q_robust = 1,989.394`, `Q_ideal = 2,942.278` (`Q_lat = 12,435.7`), `dVm_rel = 0.0626`, `cm_drift_over_a = 0.2583`, `Q0/Q1 = 8.650` (`5.335` sys_min), `delta_lambda = 3.139` (`3.022 nm` sys_min), `Gamma_GaN = 0.7781`, `S_wall = 2.4968`. Remaining gaps: `Vm = 5.8595` (`> 5.0`), `dVm_sys_max = 0.2505` (`> 0.20`). Small/medium-core `CPC-SHU` reached `Q_ideal = 11,222.2` / `Q_lat = 85,166.1`, and exact `Z^4` `Stampfli-QC12` reached `Gamma_GaN = 0.8059, S_wall = 1.8308`.

---

## 2. Falsified Assumptions & Dead Ends (Epoch 8 — Evaluator v4.2)

1. **FALSIFIED — "Catalog Seeds (`SC-DV-MBC`, `DFM-1D`, `MPL-WGM`, `SHU-IBE`, `K-FW-BIC`) Resonate Near High-Q 440 nm Modes Without Re-Scaling."**
   - `SC-DV-MBC` (`a0=180`): `SCORE = 0.000166`, `lam = 411.3 nm`, `Vm = 59.85`; re-scaled Kekulé K-to-$\Gamma$ folding caps `Q_rad ~ 1/u_v^2` (`SCORE <= 0.013348`).
   - `DFM-1D` (`a0=162, W=450`): `SCORE = 0.000502`, `Q_ideal = 298.6`, `Vm = 20.50`; requires `a0 ~ 132.85 nm, W = 540 nm, N_x = 32`.
   - `MPL-WGM` (`R_disk=1750, N=[16,16,20,20]`): `SCORE = 0.015737`, `Vm = 18.55`, `dl = 0.062 nm` (physical `M0 ~ 45`, scattering `M-2N=5` into the light cone).
   - `SHU-IBE` Vogel / periodic-box SHU (`mean_S = 3.3e-5`): `Q_lat <= 730`, `SCORE <= 0.010947` in $n=2.40$ GaN.
   - `K-FW-BIC` honeycomb: `w_min >= 40 nm` forces `a0 >= 173 nm`, pushing 1st-BZ K-point to `470.8 nm` and leaving `440 nm` in gapless upper bands (`Q_lat = 58–240`, `SCORE <= 0.001357`).

2. **FALSIFIED — "Track 2 `DFM-1D` Wide Cores (`W_beam >= 555 nm`), 4-Row Ladders (`W = 660–800 nm`), `N_x = 26–28`, or Non-Quadratic `p_env` Beat `N_x = 32, W = 540 nm`."**
   - `N_x = 28` suffered `Q0/Q1 = 1.019 / 0.802`; `W >= 555 nm` and 4-row ladders collapsed `Q0/Q1_sys` (`0.05–1.2`); `p_env != 2.0`, `L_beam >= 9700 nm`, `|n|=1` shifts, and `u_m = 0.5 nm` (`SCORE = 1.870173`, `dl_sys = 4.646 nm`) all scored below `best_ansatz.py` (`1.946303`).

3. **FALSIFIED — "Track 1 `W1` Deep Negative Mirrors (`mg_dy = +26..+36 nm`), `r0 <= 32.5 nm`, or Larger `R_max = 2320 nm` Are Corner-Safe."**
   - `w1C` deep wells bound multiple modes (`dVm_sys = 0.69–10.56`, `Q0/Q1_sys = 0.07–1.23`); `r0 <= 32.5 nm` dropped below `30 nm` at `-3 nm` corner (`Q_lat = 1216–1825`); `R_max = 2320 nm` hit a waveguide-end Fabry-Perot collapse (`SCORE = 0.002153`).

4. **FALSIFIED — "Track 3 Azimuthal Moire (`p_moire = 1, 2`), DFB Defects, Tight `dR = 65–75 nm`, or `M0 = 15, 16` Disks Beat `C_17` `[6, 17, 17]`."**
   - Breaking `C_17` symmetry dropped `Q_rad` (`1503–2062 -> 69–986`) and raised `Vm` (`6.03 -> 6.11–7.22`); `dR = 65–75 nm` collapsed `Q_rad/dl`; `M0 = 16` suffered systematic mode crossings (`Q0/Q1_sys = 0.17–2.49`).

5. **FALSIFIED — "Track 4 High-Fill `CPC-SHU` (`r0 >= 38 nm`) or Multi-Ring Elliptical Cladding Splits Degeneracy Safely."**
   - `r0 >= 38 nm` shifted 440 nm into air-band modes (`Gamma_GaN = 0.55–0.66`, `S_wall = 3.29–4.23`); elliptical cladding (`m = 1..6`) broke radial Bragg coherence (`Q_lat: 21.3k -> 1.6k–2.0k`).
