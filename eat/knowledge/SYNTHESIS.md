# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 8 Active — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`, non-L3 minimax `Q_worst`, `AR <= 2.80`, systematic corners, `S_wall`)**:
> - **Epoch 7 Archive (Iterations 16–22, Evaluator v4 L3 baseline)**: Frozen at [`eat/archive/baseline_l3_iter22.py`](../../archive/baseline_l3_iter22.py) (`SCORE = 1.632149` under v4; **`SCORE = 0.095727`, `Q_worst = 286.575`** under v4.2) and documented in [`eat/knowledge/raw/iter_22_Synthesis_Auditor_Lander.md`](./raw/iter_22_Synthesis_Auditor_Lander.md).
> - **Historical Epochs 1–3 (Iterations 1–15)**: Archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Epoch 8 Cross-Track Leaderboard (Iteration 24 — Evaluator v4.2, `regime=A_airbridge`)

| Metric / Gate | Frozen L3 Baseline (`baseline_l3_iter22.py`, `Call #9085`) | Track 1 (`pinned_w1_modegap`, `Call #9327`) | **Track 2 (`dfm1d_nx32_2erf_hermite_y_endtap_v1`, Promoted, `Call #9460` / `eval`)** | Track 2 Alt (`t2_dualzone_2stage_endflare`, `Call #9326`) | Track 3 (`mpl_wgm_m17_n6_17_17`, `Call #9328`) | Track 4 (`cpc_shu_n8_opt5_23`, `Call #9329`) | Rev4 Tier-1 / Tier-2 Target |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Track & Schema** | Frozen L3 (`infinite_slab`) | `track1_2d_topo` (`infinite_slab`) | **`track2_1d_ladder` (`nanobeam`)** | `track2_1d_ladder` (`nanobeam`) | `track3_wgm_disk` (`disk`) | `track4_aperiodic_sub` (`infinite_slab`) | Non-L3 enforced |
| **`SCORE` (v4.2)** | `0.095727` | `0.660059` (`6.90x`) | **`1.983745` (`20.72x` vs L3)** | `1.768410` (`18.47x`) | `0.764254` (`7.98x`) | `0.083850` (`0.88x`) | Maximize |
| **`Q_worst`** | `286.575` (`Q_sys_min`) | `1,509.998` (`Q_sys_min`) | **`12,679.228` (`44.24x` vs L3)** | `11,254.449` (`39.27x`) | `1,515.269` (`Q_sys_min`) | `1,752.546` (`Q_sys_min`) | `>= 3x` L3 / Tier-2 `>= 1.5e4` |
| **`Q_robust_sigma3`** | `4,483.209` | `1,852.116` | **`12,679.228`** | `11,254.449` | `1,692.232` | `1,989.394` | Minimax component 1 |
| **`Q_sys_min`** | `286.575` | `1,509.998` | **`128,527.711` (`448.5x`)** | `84,026.566` (`293.2x`) | `1,515.269` | `1,752.546` | Minimax component 2 |
| **`Q_ideal` (`Q_rad`/`Q_lat`)** | `10,495.4` (`33.7k`/`15.2k`) | `4,173.0` (`5.48k`/`17.5k`) | **`249,569.8` (`273.9k`/`2,822.1k`)** | `111,057.1` (`126.6k`/`907.2k`) | `1,812.6` (`1.84k`/`134.1k`) | `2,942.3` (`3.85k`/`12.4k`) | `>= 2e4` / `5e4–2e5` |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `4.0134` | **`3.1372`** | `3.0101` | `6.0171` (**FAIL** `>5.0`) | `5.8595` (**FAIL** `>5.0`) | `[1.5, 5.0]` (`[2.0, 3.5]`) |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` (**FAIL**) | `0.0654` / `0.1915` | **`0.0350` / `0.0792`** | `0.0512` / `0.0682` | `0.0194` / `0.0135` | `0.0626` / `0.2505` (**FAIL**) | `<= 0.20` (`<= 0.10`) |
| **`cm_drift_over_a`** | `0.1981` | `0.5597` (**FAIL** `>0.50`) | **`0.0875`** | `0.1319` | `0.0069` | `0.2583` | `<= 0.50` |
| **`Q0/Q1` (nom / sys)** | `16.749` / `5.505` | `6.656` / `6.093` | **`100.0` / `100.0`** | `100.0` / `100.0` | `47.285` / `34.534` | `8.650` / `5.335` | `>= 5.0` (`>= 10`) |
| **`dl_nm` (nom / sys)** | `12.732` / `9.093` | `6.254` / `6.158` | **`6.872` / `5.804`** | `7.625` / `4.510` | `2.684` / `2.544` (**FAIL**) | `3.139` / `3.022` | `>= 3.0 nm` (`>= 6.0 nm`) |
| **`lambda0_nm` (`detuning`)** | `442.599` (`2.599`) | `442.617` (`2.617`) | **`444.208` (`4.208`)** | `443.516` (`3.516`) | `442.041` (`2.041`) | `441.781` (`1.781`) | `[435, 445]` nm |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.7349` (**FAIL**) / `2.9192` | **`0.8361` / `1.5224` (`-28.1%`)** | `0.8317` / `1.5744` | `0.8588` / `0.9576` | `0.7781` / `2.4968` | `Gamma >= 0.75` (`0.80`), min `S_wall` |
| **Fab Gates (`w_min`/`AR`)** | `48.66` / `2.3877`, `N=790` | `70.76` / `2.4350`, `N=728` | **`58.32` / `2.7305`, `N=128`, `w_edge=135.16`** | `56.50` / `2.6820`, `N=128`, `w_edge=133.90` | `54.94` / `2.5643`, `N=40`, `w_edge=177.0` | `52.60` / `2.4612`, `N=832` | `w >= 40`, `AR <= 2.80`, `2r0 >= 60` |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `in_domain` (`0.0`) | **`ood` (`0.4451`)** | `ood` (`0.4368`) | `ood` (`0.2673`) | `boundary` (`0.0`) | **FR-CAL-04 3D FDTD check** |

---

## 2. Iteration 24 Strategic Breakthrough & Cross-Track Audit

1. **Promoted Champion — Cross-Synthesized Track 2 `DFM-1D` (`eat/candidate/cavity_design.py`, `dfm1d_nx32_2erf_hermite_y_endtap_v1`, `SCORE = 1.983745`, `Q_worst = 12,679.228`)**:
   - Cross-pollinates **two-stage multi-scale `erf` compression** (`delta_c = 0.085, L_m = 660 nm; delta_c2 = 0.006, L_m2 = 1150 nm` from `Track2_Topology_And_Shielding_Explorer`) with **Gaussian-Hermite transverse mode-gap shaping** (`dy_m = -2.05 nm, dy2 = +1.95 nm, L_y = 600 nm`) and **quadratic outer-mirror adiabatic termination** (`|n| = 28..32`, `end_dx = -4.3 nm, end_dy = +1.6 nm` from `Track2_Envelope_And_Detuning_Optimizer`), co-scaled to `r0 = 31.24 nm, t = 170.6 nm` (`AR = 2.7305`).
   - Improves over Iter 23 (`1.946303`) across every primary metric: `SCORE: 1.946303 -> 1.983745` (`+0.037442`, **`20.72x`** L3), `Q_worst: 12,385.9 -> 12,679.2` (`+293.3`, **`44.24x`** L3), `Q_ideal: 213.1k -> 249.6k`, `dl_sys_min: 5.560 -> 5.804 nm`, `S_wall: 1.5332 -> 1.5224` (`-28.1%` vs L3), `lambda0: 444.183 -> 444.208 nm`, and `w_min: 58.13 -> 58.32 nm`. An 8-point neighborhood audit confirmed a cliff-free plateau (`SCORE = 1.9594–1.9829`, `Q0/Q1_sys = 100.0`).
2. **Evaluator v4.2 Objective Physics & Track 2 Pareto Frontiers**:
   - Forensic regression (`MultiTrack_Bottleneck_Challenger`) proved `delta_lambda_sys_min` carries `+0.09 to +0.29 SCORE/nm` marginal weight while `Q_worst` elasticity is `~0.45–0.50` (`S_wall` acts indirectly via `Q_dis`).
   - Alternative Track 2 Pareto & topological families are preserved in `eat/candidates/`: `Track2_Envelope_And_Detuning_Optimizer/best_ansatz.py` (`SCORE = 1.970684`), `e2_nx34_L9600_a1318_t170_dc100_Lm640` (`Q_worst = 14,082.9, lam = 441.18 nm`), `e2_w543_y101_t1695_a1322_cx012` (`Q_worst = 13,555.3, S_wall = 1.4603`), `Track2_Topology_And_Shielding_Explorer/best_ansatz.py` (`dual_zone_flare`, `SCORE = 1.768410`), and `a11_ssh_wall_u3_dc09` (`SSH` domain-wall, `SCORE = 1.598380, Q_worst = 9,750.3`).
3. **Track 1 & Track 3 Parametric Boundary Audit (Challenger Rank 2 & Rank 3 Tested)**:
   - **Track 1 (`W1`, `in_domain`)**: Preserved at `best_track1.py` (`SCORE = 0.660059, Q_worst = 1,510.0`) and `t1e5_pindxm04_t168_a1434.py` (`Q_worst = 1,649.5, Q_rob = 2,004.9`). Phase 1 & Phase 2 tests proved that parametric outer pinching/thickening (`w1_dy0 <= 0.5` or `>= 1.4`, `t >= 170 nm`) breaks `Q0/Q1_sys_min >= 5.0` (`0.86–3.92`) whenever `Gamma_GaN >= 0.75` is reached.
   - **Track 3 (`MPL-WGM`, `disk`)**: Preserved at `best_track3.py` (`SCORE = 0.764254, Q_worst = 1,515.3, Gamma_GaN = 0.8588, S_wall = 0.9576`) and `t3e5_opt_c_bridge.py` (`dl_sys = 3.02 nm, SCORE = 0.740748`). Both double-sided radial waveguides and concentric Bragg disks (`disk` schema) leaked laterally (`Q_lat = 377–4,972`), while Regime A `M0 = 17` perimeter WGM hits a circumferential `Vm ~ 5.6–6.1` floor.
   - **Track 4 (`CPC-SHU`)**: Preserved at `eat/candidates/Track4_Aperiodic_BIC_Architect/best_ansatz.py` (`SCORE = 0.083850, Q_worst = 1,752.5`).

---

## 3. Mandatory Next-Step Priorities (Iteration 25+ / FR-CAL-04 Circuit Breaker)

1. **Priority 1 — Mandatory 3D FDTD Grounding (`FR-CAL-04`, Colab GPU / HP Z840 PyMeep — BEFORE Iter 25 EAT)**:
   - Policy rev4 §7.3 mandates a 3D FDTD circuit breaker every 3–5 iterations, and Track 2 (`ood_distance = 0.4451`) and Track 3 (`0.2673`) are OOD relative to the legacy 2D calibration set. Run batch 3D FDTD (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) on: `eat/candidate/cavity_design.py` (`dfm1d_nx32_2erf_hermite_y_endtap_v1`), `Track2_Envelope_And_Detuning_Optimizer` (`e2_nx34_...` at `lam = 441.18 nm`, `e2_w543_...` at `S_wall = 1.4603`), `Track2_Topology_And_Shielding_Explorer/best_ansatz.py` & `a11_ssh_wall_u3_dc09`, `best_track1.py` / `t1e5_pindxm04`, `best_track3.py`, `Track4/best_ansatz.py`, and frozen `baseline_l3_iter22.py`. Verify whether the `lam < 442.8 nm` competing mode in Track 2 and `Q0/Q1` drop in thickened Track 1 are physical in 3D Maxwell; recalibrate (`rebase-eval`) if rank correlation shifts.
2. **Priority 2 — Full-Coordinate 2.5D/3D Adjoint Optimization (`adjoint_25d`)**:
   - Parametric 1D/2D envelopes cannot cleanly break Track 2's `S_wall <= 1.40` vs `dl_sys >= 5.8 nm` trade-off (and discontinuous 1–2 orbit shifts broke adiabaticity), nor Track 1's `Gamma_GaN >= 0.75` vs `Q0/Q1_sys >= 5.0` coupling. Use all-hole continuous coordinate adjoint optimization (`adjoint_25d`) seeded from the promoted Track 2 champion and Track 1 `t1e5_pindxm04`.
3. **Priority 3 — Regime B (`SiO2` / Sapphire Substrate, `t <= 200 nm`) Evaluation**:
   - Evaluate promoted Track 2 (`DFM-1D`), Track 3 (`MPL-WGM`, where high `n_eff` shines on sapphire), and Track 4 (`CPC-SHU` / `Stampfli-QC12`) under Regime B substrate boundary conditions.
