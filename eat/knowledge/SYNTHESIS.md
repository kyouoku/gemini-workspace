# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 8 Campaign Complete (Iterations 23–25) — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)**:
> - **Final Promoted Champion (`eat/candidate/cavity_design.py`, Track 2 `DFM-1D`, `eat_ctl.py eval` & `Call #10151`)**: **`dfm1d_nx34_cross_synth_decoupled_v1`** — **`SCORE = 2.583487`** (**`26.99x`** frozen L3), **`Q_worst = 15,844.248`** (**`55.29x`** frozen L3, Tier-2 `>= 15,000` cleared), **`all_6_targets_met = true`**, **`S_wall = 1.4425`** (**`-31.9%`** vs L3).
> - **Frozen Epoch 7 L3 Baseline (`eat/archive/baseline_l3_iter22.py`, `Call #10031`)**: `SCORE = 0.095727`, `Q_worst = 286.575`, `S_wall = 2.1177`.
> - **Historical Archives**: Epoch 7 (`iter_22_Synthesis_Auditor_Lander.md`); Epochs 1–3 (`legacy_SYNTHESIS_iters_1_to_13.md`, `iter_15_Geometry_Lander.md`).

---

## 1. Epoch 8 Final Cross-Track Leaderboard (Iteration 25 — Evaluator v4.2, `regime=A_airbridge`)

| Metric / Gate | Frozen L3 Baseline (`baseline_l3_iter22.py`, `#10031`) | Track 1 Best (`best_track1_cross_synth.py`, `#10148`) | **Track 2 Champion (`cavity_design.py`, `eval` / `#10151`)** | Track 2 `Nx=32` Smooth (`Track2_SmoothBasis`, `#10034`) | Track 2 DualZone (`Track2_Topology`, `#10039`) | Track 3 (`best_track3.py`, `#10037`) | Track 4 (`Track4/best_ansatz.py`, `#10038`) | Rev4 Tier-1 / Tier-2 Target |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Track & Schema** | Frozen L3 (`infinite_slab`) | `track1_2d_topo` (`infinite_slab`) | **`track2_1d_ladder` (`nanobeam`)** | `track2_1d_ladder` (`nanobeam`) | `track2_1d_ladder` (`nanobeam`) | `track3_wgm_disk` (`disk`) | `track4_aperiodic_sub` (`infinite_slab`) | Non-L3 enforced |
| **`SCORE` (v4.2)** | `0.095727` | `0.711221` (`7.43x`) | **`2.583487` (`26.99x` vs L3)** | `1.986893` (`20.76x`) | `1.768410` (`18.47x`) | `0.764254` (`7.98x`) | `0.083850` (`0.88x`) | Maximize |
| **`all_6_targets_met`** | `false` | `false` | **`true`** | `false` | `false` | `false` | `false` | All Tier-1 gates |
| **`Q_worst`** | `286.575` (`Q_sys`) | `1,725.364` (`Q_sys`) | **`15,844.248` (`55.29x` vs L3)** | `12,695.663` (`44.30x`) | `11,254.449` (`39.27x`) | `1,515.269` (`Q_sys`) | `1,752.546` (`Q_sys`) | `>= 3x` L3 / `>= 1.5e4` |
| **`Q_robust_sigma3`** | `4,483.209` | `2,064.355` | **`15,844.248`** | `12,695.663` | `11,254.449` | `1,692.232` | `1,989.394` | Minimax 1 |
| **`Q_sys_min`** | `286.575` | `1,725.364` | **`255,135.857` (`890.3x`)** | `127,709.869` | `84,026.566` | `1,515.269` | `1,752.546` | Minimax 2 |
| **`Q_ideal` (`Q_rad`/`Q_lat`)** | `10,495.4` (`33.7k`/`15.2k`) | `4,506.5` (`5.95k`/`18.5k`) | **`358,936.0` (`394.5k`/`3,992.6k`)** | `251,220.1` (`275.9k`/`2,812.1k`) | `111,057.1` (`126.6k`/`907.2k`) | `1,812.6` (`1.84k`/`134.1k`) | `2,942.3` (`3.85k`/`12.4k`) | `>= 2e4` / `5e4–2e5` |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `4.1754` | **`3.1955`** | `3.1394` | `3.0101` | `6.0171` (**FAIL**) | `5.8595` (**FAIL**) | `[1.5, 5.0]` (`[2.0, 3.5]`) |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` (**FAIL**) | `0.1065` / `0.1917` | **`0.0118` / `0.0743`** | `0.0351` / `0.0798` | `0.0512` / `0.0682` | `0.0194` / `0.0135` | `0.0626` / `0.2505` (**FAIL**) | `<= 0.20` (`<= 0.10`) |
| **`cm_drift_over_a`** | `0.1981` | `0.5578` (**FAIL**) | **`0.1351`** | `0.0852` | `0.1319` | `0.0069` | `0.2583` | `<= 0.50` |
| **`Q0/Q1` (nom / sys)** | `16.749` / `5.505` | `7.171` / `6.780` | **`100.0` / `100.0`** | `100.0` / `100.0` | `100.0` / `100.0` | `47.285` / `34.534` | `8.650` / `5.335` | `>= 5.0` (`>= 10`) |
| **`dl_nm` (nom / sys)** | `12.732` / `9.093` | `6.268` / `6.185` | **`8.937` / `5.537`** | `6.883` / `5.831` | `7.625` / `4.510` | `2.684` / `2.544` (**FAIL**) | `3.139` / `3.022` | `>= 3.0` (`>= 6.0 nm`) |
| **`lambda0_nm` (`detuning`)** | `442.599` (`2.599`) | `443.810` (`3.810`) | **`444.180` (`4.180`)** | `444.238` (`4.238`) | `443.516` (`3.516`) | `442.041` (`2.041`) | `441.781` (`1.781`) | `[435, 445]` nm |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.7401` (**FAIL**) / `2.8945` | **`0.8425` / `1.4425` (`-31.9%`)** | `0.8363` / `1.5210` | `0.8317` / `1.5744` | `0.8588` / `0.9576` | `0.7781` / `2.4968` | `Gamma >= 0.75` (`0.80`) |
| **Fab Gates (`w_min`/`AR`)** | `48.66` / `2.3877`, `N=790` | `70.52` / `2.5109`, `N=728` | **`58.35` / `2.7276`, `N=136`, `w_edge=137.15`** | `58.39` / `2.7332`, `N=128`, `w_edge=135.26` | `56.50` / `2.6820`, `N=128`, `w_edge=133.90` | `54.94` / `2.5643`, `N=40`, `w_edge=177.0` | `52.60` / `2.4612`, `N=832` | `w >= 40`, `AR <= 2.80`, `2r0 >= 60` |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `in_domain` (`0.0`) | **`ood` (`0.4186`)** | `ood` (`0.4462`) | `ood` (`0.4368`) | `ood` (`0.2673`) | `boundary` (`0.0`) | **FR-CAL-04 3D FDTD** |

---

## 2. Epoch 8 Score & $Q_{\text{worst}}$ Progression (Iterations 23 → 25)

| Stage | Promoted Design (`eat/candidate/cavity_design.py`) | Key Architectural Mechanism | `SCORE` | `Q_worst` | `Q_sys_min` | `dl_sys` (nm) | `S_wall` | `all_6_targets_met` |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Epoch 7 Baseline** | `baseline_l3_iter22.py` (frozen L3, `N=790`) | Tapered C2v L3 defect | `0.095727` | `286.6` | `286.6` | `9.093` | `2.1177` | `false` |
| **Iter 23 Champion** | `dfm1d_nx32_solid_core_w540_t1715_v1` (`N=128`) | Solid-core `DFM-1D`, single `erf`, `W=540 nm` | `1.946303` | `12,385.9` | `137,295.7` | `5.560` | `1.5332` | `false` |
| **Iter 24 Champion** | `dfm1d_nx32_2erf_hermite_y_endtap_v1` (`N=128`) | + 2-stage `erf`, coupled `Hermite-Y`, `end_tap` | `1.983745` | `12,679.2` | `128,527.7` | `5.804` | `1.5224` | `false` |
| **Iter 25 P1 `Nx34`** | `dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1` (`N=136`) | + `Nx=34`, `W=543.6 nm`, softened 2-`erf` | `2.567919` | `15,747.1` | `247,316.1` | `5.463` | `1.4457` | **`true`** |
| **Iter 25 P2 Final** | **`dfm1d_nx34_cross_synth_decoupled_v1` (`N=136`)** | + **Decoupled `L_y1<L_y2` (`547.4/587.1`), `n_tap=29/p=1.648`, co-scaled `(r0=31.2, t=170.2)`** | **`2.583487`** | **`15,844.2`** | **`255,135.9`** | **`5.537`** | **`1.4425`** | **`true`** |

- **14-Point Multi-Axis Stress Verification (`stress_audit.json`, `Calls #10134–#10147`)**: Around `dfm1d_nx34_cross_synth_decoupled_v1`, all 14 perturbations (`a0 ± 0.03 nm`, `r0 ± 0.03 nm`, `t ± 0.50 nm`, `y0 ± 0.10 nm`, `W_beam ± 0.20 nm`, `L_beam ± 1.00 nm`, and opposing `(r0 ± 0.02, t ∓ 0.30)`) achieved **`14/14 all_6_targets_met = true`**, `SCORE in [2.566311, 2.583855]`, `Q_worst in [15,797.6, 15,884.0]`, `dl_sys_min >= 5.380 nm`, and `Q0/Q1_sys_min = 100.0`.
- **Track 1–4 Speciated Champions Preserved**:
  - **Track 1 (`in_domain`)**: `Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`0.702295`, `Q_worst=1,675.7`) + Iter 25 P2 cross-synthesized `Final_Synthesis_And_Verification_Lander/best_track1_cross_synth.py` (`0.711221`, `Q_worst=1,725.4`, `Q_rob=2,064.4`, `Gamma_GaN=0.7401`), plus `best_track1.py` (`0.660059`).
  - **Track 2 Alternatives**: `Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py` (`2.567919`), `Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py` (`1.986893`, `dl_sys=5.831 nm`), `Track2_Topology_And_Shielding_Explorer/best_ansatz.py` (`dualzone`, `1.768410`), and `Synthesis_And_Promotion_Lander/best_ansatz.py` (`1.983745`).
  - **Track 3 (`disk`)**: `best_track3.py` (`0.764254`, `S_wall=0.9576`, `Gamma_GaN=0.8588`).
  - **Track 4 (`infinite_slab`)**: `Track4_Aperiodic_BIC_Architect/best_ansatz.py` (`0.083850`, `Q_worst=1,752.5`).

---

## 3. Campaign Handoff: Mandatory `FR-CAL-04` 3D FDTD Grounding & Epoch 9 Priorities

1. **Immediate Priority — `FR-CAL-04` 3D FDTD Grounding Batch (`fr_cal_04_handoff_manifest.json`)**:
   - Policy rev4 §7.3 mandates full 3D FDTD grounding (Colab GPU JAX + HP Z840 PyMeep MPI at `48`/`64 px/um`, nominal + $\Delta r_{\text{global}}=\pm 3\text{ nm}$, $\Delta t=\pm 5\text{ nm}$, $2^\circ$–$5^\circ$ sidewall taper, $\sigma=3\text{–}5\text{ nm}$ MC) on all 9 prioritized candidates in `eat/candidates/Final_Synthesis_And_Verification_Lander/fr_cal_04_handoff_manifest.json` (`cavity_design.py`, `Nx34 P1`, `Nx32 SmoothBasis`, `DualZone`, `best_track1_cross_synth.py`, `Track1_Smooth_W1`, `best_track3.py`, `Track4/best_ansatz.py`, and frozen `baseline_l3_iter22.py`).
   - Specifically audit whether Track 2's `L_beam = 9624 vs 9626 nm` end-stub sensitivity, `W_beam = 543.6 vs 544.0 nm` transverse margin, and `<442.8 nm` competing-mode intrusion are physical in true 3D Maxwell; if rank order shifts, recalibrate via `eat_ctl.py rebase-eval`.
2. **All-Hole Continuous Adjoint Optimization (`adjoint_25d`) & Regime B (`SiO2` / Sapphire)**:
   - Seed `adjoint_25d` from `dfm1d_nx34_cross_synth_decoupled_v1` (to push `S_wall < 1.40`, `dl_sys >= 6.0 nm`, `lambda0 -> 440–442 nm`) and `smooth_hermite_pinned_w1_c2v_t1_v1` (to break Track 1's parametric `Gamma_GaN >= 0.75` vs `Q0/Q1_sys >= 5.0` coupling), and benchmark Track 2 (`DFM-1D`), Track 3 (`MPL-WGM`), and Track 4 (`CPC-SHU`) under Regime B (`SiO2` / sapphire, `t <= 200 nm`).
