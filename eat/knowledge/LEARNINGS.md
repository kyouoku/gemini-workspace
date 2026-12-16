# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Epoch 8 Active — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)**:
> - **Epoch 7 Archive (Iterations 16–22, Evaluator v4)**: Archived in [`eat/archive/baseline_l3_iter22.py`](../../archive/baseline_l3_iter22.py) and [`eat/knowledge/raw/iter_22_Synthesis_Auditor_Lander.md`](./raw/iter_22_Synthesis_Auditor_Lander.md).
> - **Epochs 1–3 Archive (Iterations 1–15)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured claims with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4.2, Epoch 8)

1. **Frozen Epoch 7 L3 Baseline Grounding (`eat/archive/baseline_l3_iter22.py`, `Call #9085`)**:
   - Under Evaluator v4.2 systematic-corner + `S_wall` auditing, the Iter 22 `n=7` L3 needle-eye champion (`N = 790`, `t = 160.0 nm`, `2r0 = 67.01 nm`, `AR = 2.3877`, `w_min = 48.66 nm`) collapses to **`SCORE = 0.095727`**, **`Q_worst = Q_sys_min = 286.575`** (vs `Q_robust_sigma3 = 4,483.209`, `Q_ideal = 10,495.368`), **`dVm_sys_max = 1.0167`**, and `S_wall = 2.1177` (`Vm = 2.1032`, `Gamma_GaN = 0.8066`, `Q0/Q1_sys_min = 5.505`, `dl_sys_min = 9.093 nm`).

2. **Promoted Iter 24 Champion — Cross-Synthesized Track 2 `DFM-1D` (`eat/candidate/cavity_design.py`, `dfm1d_nx32_2erf_hermite_y_endtap_v1`, `eat_ctl.py eval` & `Call #9460`)**:
   - **Geometry & Gates (100% PASS)**: `slab_shape = "nanobeam"`, `L_beam = 9600.0 nm`, `W_beam = 540.0 nm`, `t = 170.6 nm`, `r0 = 31.24 nm` (`2r0 = 62.48 nm >= 60 nm`), `AR = 2.7305 <= 2.80`, `N = 128` (`N_x = 32`, `a0 = 132.85 nm`, `y0 = 102.0 nm`), two-stage `erf` (`delta_c = 0.085, L_m = 660.0 nm; delta_c2 = 0.006, L_m2 = 1150.0 nm`), Gaussian-Hermite transverse shaping (`dy_m = -2.05 nm, dy2 = +1.95 nm, L_y = 600.0 nm`), quadratic outer-mirror end-tap (`n_tap_start = 28, end_dx = -4.3 nm, end_dy = +1.6 nm`), `w_min = 58.320 nm >= 40.0 nm`, `w_edge = 135.160 nm >= 40.0 nm`, exact $C_{2v}$ symmetry, deterministic.
   - **Official `eat_ctl.py eval` Metrics**: **`SCORE = 1.983745`** (**`20.72x`** L3; `+0.037442` vs Iter 23 `1.946303`), **`Q_worst = 12,679.228`** (**`44.24x`** L3; `+293.3` vs Iter 23), **`Q_sys_min = 128,527.711`** (**`448.5x`** L3), `Q_ideal = 249,569.779` (`Q_rad = 273,856.273`, `Q_lat = 2,822,108.876`), `Vm = 3.1372`, `dVm_rel_sigma3 = 0.0350`, `dVm_sys_max = 0.0792`, `cm_drift_over_a = 0.0875`, `Q0/Q1 = 100.0` (`100.0` sys_min), `delta_lambda = 6.872 nm` (`5.804 nm` sys_min), `lambda0 = 444.208 nm`, `Gamma_GaN = 0.8361`, **`S_wall = 1.5224`** (`-28.1%` vs L3 `2.1177`), `ood_distance = 0.4451` (`ood`).
   - **Verified Cross-Synthesis Mechanisms**:
     - Replacing single-stage `erf` with two-stage `erf` (`0.085/660 + 0.006/1150`) widened `dl_sys_min` (`5.640 -> 5.764 nm`, `SCORE: 1.970684 -> 1.974443`) by extending gentle mirror pitch grading to `x ~ 1150 nm` without red-shifting the core.
     - Strengthening Gaussian-Hermite transverse shaping (`dy_m = -2.05, dy2 = +1.95, L_y = 600`) slightly pinches the inner core (`|n|=1..4`) while flaring the shoulder (`|n| ~ 5..9`), cutting `S_wall` and lifting `Q_worst`, while co-tuning `(r0, t)` downward (`31.4/171.5 -> 31.24/170.6`) lowers `S_wall` (`1.5292 -> 1.5224`), `lambda0` (`444.26 -> 444.208`), and `AR` (`2.7309 -> 2.7305`).
     - An 8-point local neighborhood audit (`a0 +- 0.02`, `r0 +- 0.02`, `t +- 0.5`, `y0 +- 0.1`) confirmed a cliff-free smooth basin (`SCORE = 1.9594–1.9829`, `Q0/Q1_sys_min = 100.0`, `dl_sys_min = 5.465–5.803 nm`).

3. **Evaluator v4.2 `SCORE` Sensitivity Law & Track 2 Alternative Families (Iter 24)**:
   - Matched-pair regression (`MultiTrack_Bottleneck_Challenger`) showed `delta_lambda_sys_min` carries `+0.09 to +0.29 SCORE/nm` slope below `6.0 nm`, whereas `Q_worst` elasticity is `~0.45–0.50` and `S_wall` improves `SCORE` primarily through `Q_dis`.
   - Preserved Track 2 Pareto/topological designs: `e2_nx34_L9600_a1318_t170_dc100_Lm640` (`Q_worst = 14,082.9, lam = 441.18 nm`), `e2_w543_y101_t1695_a1322_cx012` (`Q_worst = 13,555.3, S_wall = 1.4603`), `Track2_Topology_And_Shielding_Explorer/best_ansatz.py` (`dual_zone_flare`, `SCORE = 1.768410, Q_worst = 11,254.4`), and `a11_ssh_wall_u3_dc09` (`SSH` domain wall, `SCORE = 1.598380, Q_worst = 9,750.3`).

4. **Track 1 (`W1`), Track 3 (`MPL-WGM`), and Track 4 (`CPC-SHU`) Status (Iter 24)**:
   - **Track 1 (`best_track1.py`, `Call #9327`)**: `SCORE = 0.660059`, `Q_worst = 1,509.998`, `in_domain`; `t1e5_pindxm04_t168_a1434.py` reached `Q_worst = 1,649.5` (`Q_rob = 2,004.9`, `dVm_sys = 0.162`). Remaining gaps (`cm_drift = 0.560`, `Gamma_GaN = 0.7349`) cannot be closed parametrically without collapsing `Q0/Q1_sys_min`.
   - **Track 3 (`best_track3.py`, `Call #9328`)**: `SCORE = 0.764254`, `Q_worst = 1,515.269`, `Gamma_GaN = 0.8588`, `S_wall = 0.9576`, `dVm_sys_max = 0.0135`; `t3e5_opt_c_bridge.py` cleared `dl_sys = 3.02 nm` (`SCORE = 0.740748`). Regime A perimeter `M0 = 17` WGM hits a `Vm ~ 5.6–6.1` floor (`> 5.0`).
   - **Track 4 (`best_ansatz.py`, `Call #9329`)**: `SCORE = 0.083850`, `Q_worst = 1,752.546`, `Vm = 5.8595`, `dVm_sys_max = 0.2505`.

---

## 2. Falsified Assumptions & Dead Ends (Epoch 8 — Evaluator v4.2)

1. **FALSIFIED — "Discontinuous 1–2 hole `(dx, dy)` core perturbations or outward core flaring (`dy_core >= +2 nm`) break Track 2's `S_wall` vs `dl_sys` ceiling under `DFM-1D`."**
   - In `exp1_t2_cross_synth.py`, abrupt `|n|=1,2` or `|n|=4..6` shifts (`s1_orb_dy12_p15/m10`, `dx12_p15/m15`, `dy45_m15`) broke adiabatic Bloch matching, dropping `Q_ideal` 1.5x–7x (`251k -> 36k–168k`) and `SCORE` (`1.671–1.850`), while outward `dy_12` *increased* `S_wall` (`1.5268 -> 1.5497`). Outward `dy_core = +2..+3 nm` with mirror pinch (`s1_hy_core_flare_p2/p3`) dropped `Q_ideal` (`159k–184k`), `Q_worst` (`12.3k–12.5k`), and `SCORE` (`1.906–1.929`). Smooth `Hermite-Y` (`dy_m < 0` core pinch + `dy2 > 0` shoulder flare) is what lowers `S_wall` (`1.5224`).
2. **FALSIFIED — "Uniform Maxwell proportional scaling (`s = 0.9906–0.9940`), positive `cx2 >= +0.006`, negative `cx2 = -0.002`, or `N_x != 32` beats `N_x = 32` in `SCORE`."**
   - Scaling `DFM-1D` to `439.5–441.2 nm` dropped `Q0/Q1_sys` to `2.25–2.39` (`SCORE = 0.679–0.694`); `cx2 = -0.002` dropped `dl_sys` to `5.331 nm` (`SCORE = 1.9362`); `cx2 >= +0.012` and `N_x = 34` reached `Q_worst = 13.56k–14.08k` (`S_wall = 1.4603`) but lost `SCORE` (`0.768–1.730`) due to narrowed `dl_sys` (`1.96–3.66 nm`).
3. **FALSIFIED — "Half-pitch glide-symmetric (`phi_x = 0.5`) / staggered nanobeams (`phi_x >= 0.02`), Vernier moire (`eps_m`), or large core flares (`dy_core >= +6 nm`) beat `C2v` `erf` ladders."**
   - `phi_x = 0.5` suffered zone-boundary doublet degeneracy (`dl <= 0.046 nm`); `phi_x = 0.02` dropped `Q_ideal` to `5,974` (`SCORE = 0.292`); Vernier moire collapsed at systematic corners (`Q_sys_min = 108.9–1,059.4`); `dy_core >= +6 nm` inflated `Vm > 5.0` or collapsed `Q0/Q1`.
4. **FALSIFIED — "Parametric Track 1 `W1` channel widening (`w1_dy0 >= 1.4`), outer pinching + slab thickening (`w1_dy0 <= 0, t >= 171`), or moderate `mg_ny_decay` (`1.65–1.72`) jointly closes `Gamma_GaN >= 0.75`, `cm_drift <= 0.50`, and `Q0/Q1_sys >= 5.0`."**
   - Widening `w1_dy0 >= 1.4` or pinching `w1_dy0 <= 0` with `t = 171–174 nm` (`t1_r2_pinch2/4`, `t1_w4`) hit `Gamma_GaN = 0.751–0.813` and `cm_drift = 0.325` but collapsed `Q0/Q1_sys_min` to `0.28–2.61` (`SCORE = 0.001–0.314`).
5. **FALSIFIED — "Double-sided radial waveguides, concentric Bragg disks, or thin/tight-buffer `M0 = 14–17` `MPL-WGM` disks (`disk` schema) clear `Vm <= 5.0` and `dl_sys >= 3.0 nm` in Regime A."**
   - Outer concentric hole rings in a finite `disk` broke TIR (`Q_lat = 377–4,972`, `Q_rad = 43.9–401`); thinning `t` to `143 nm` left `Vm = 5.608 > 5.0` (`dl_sys = 2.12 nm`); `M0 = 15, 16` suffered `Q_rad <= 958` or systematic crossings (`Q0/Q1_sys = 0.18–0.31`).
