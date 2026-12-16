# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Epoch 8 Campaign Summary (Iterations 23–25) — Research Policy rev4 & Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)**:
> - **Epoch 7 L3 Archive**: [`eat/archive/baseline_l3_iter22.py`](../../archive/baseline_l3_iter22.py) (`SCORE = 0.095727`, `Q_worst = 286.575` under v4.2; [`iter_22_Synthesis_Auditor_Lander.md`](./raw/iter_22_Synthesis_Auditor_Lander.md)).
> - **Epochs 1–3 Archive**: [`legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - **Structured Claims**: [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4.2, Epoch 8)

1. **Frozen Epoch 7 L3 Baseline (`eat/archive/baseline_l3_iter22.py`, `Call #10031`)**:
   - Under Evaluator v4.2 systematic corners + `S_wall`, the Iter 22 L3 champion (`N=790, t=160.0 nm, 2r0=67.01 nm, AR=2.3877, w_min=48.66 nm`) collapses to **`SCORE = 0.095727`**, **`Q_worst = Q_sys_min = 286.575`**, **`dVm_sys_max = 1.0167`** (FAIL), and `S_wall = 2.1177` (`Q_ideal = 10,495.4, Q_rob = 4,483.2, Vm = 2.1032, Gamma_GaN = 0.8066, Q0/Q1_sys = 5.505`).

2. **Final Iter 25 Promoted Champion — Cross-Synthesized `Nx=34` Track 2 `DFM-1D` (`eat/candidate/cavity_design.py`, `dfm1d_nx34_cross_synth_decoupled_v1`, `eat_ctl.py eval` & `Call #10151`)**:
   - **Geometry & Gates (100% PASS)**: `slab_shape = "nanobeam"`, `L_beam = 9624.0 nm`, `W_beam = 543.6 nm`, `t = 170.20 nm`, `r0 = 31.20 nm` (`2r0 = 62.40 nm >= 60 nm`), `AR = 2.7276 <= 2.80`, `N = 136` (`N_x = 34`, `a0 = 132.10 nm`, `y0 = 101.85 nm`), softened 2-stage `erf` (`delta_c = 0.0743, L_m = 710.0 nm; delta_c2 = 0.01187, L_m2 = 1206.67 nm`), decoupled asymmetric `Hermite-Y` (`dy_m = -3.05 nm, L_y1 = 547.41 nm; dy2 = +3.18 nm, L_y2 = 587.11 nm`), softened outer end-tap (`n_tap_start = 29, end_dx = -4.4778 nm, end_dy = +1.60 nm, end_p = 1.6481`), `w_min = 58.347 nm >= 40`, `w_edge = 137.150 nm >= 40`, exact $C_{2v}$ symmetry, deterministic.
   - **Official `eat_ctl.py eval` Metrics**: **`SCORE = 2.583487`** (**`26.99x`** L3; `+30.23%` vs Iter 24 `1.983745`), **`Q_worst = 15,844.248`** (**`55.29x`** L3; clears Tier-2 `>= 15,000`), **`Q_sys_min = 255,135.857`** (**`890.3x`** L3), `Q_ideal = 358,935.984` (`Q_rad = 394,547.1`, `Q_lat = 3,992,642.9`), `Vm = 3.1955`, `dVm_rel_sigma3 = 0.0118`, `dVm_sys_max = 0.0743` (both `<= 0.10`), `cm_drift_over_a = 0.1351`, `Q0/Q1 = 100.0 / 100.0`, `delta_lambda = 8.937 / 5.537 nm`, `lambda0 = 444.180 nm`, `Gamma_GaN = 0.8425`, **`S_wall = 1.4425`** (**`-31.9%`** vs L3 `2.1177`), **`all_6_targets_met = true`**, `ood_distance = 0.4186`.
   - **Verified Cross-Synthesis Mechanisms (Iter 24 → Iter 25)**:
     - **Scaffold + Ridge Unlock (Iter 25 P1 `Nx34`)**: Upgrading `N_x = 32 -> 34`, widening `W_beam = 540.0 -> 543.6 nm` (`y0 = 101.85 nm`), softening 2-stage `erf` (`0.085 -> 0.0743` + `0.006 -> 0.0120`), and strengthening `Hermite-Y` (`-2.90/+2.80, L_y=560`) unlocked `all_6_targets_met = true` (`SCORE: 1.983745 -> 2.567919`, `Q_worst: 12,679.2 -> 15,747.1`, `S_wall: 1.5224 -> 1.4457`).
     - **Decoupled `L_y1 < L_y2` + Softened `end_tap` + Downward `(r0, t)` (Iter 25 P2)**: Tightening core-pinch length `L_y1` (`560 -> 547.41 nm`) while extending shoulder-flare length `L_y2` (`560 -> 587.11 nm`), broadening/softening `end_tap` (`n_tap_start = 29, end_p = 1.6481, end_dx = -4.4778`), co-scaling `(r0, t) = (31.20, 170.20) nm`, and tuning `dy_m = -3.05, dy2 = +3.18` via tight-simplex Nelder-Mead further lifted `SCORE` (`2.567919 -> 2.583487`), `Q_worst` (`15,747.1 -> 15,844.2`), `Q_sys_min` (`247.3k -> 255.1k`), and `dl_sys_min` (`5.463 -> 5.537 nm`) while cutting `S_wall` (`1.4457 -> 1.4425`).
   - **14/14 Multi-Axis Stress Verification (`stress_audit.json`, `Calls #10134–#10147`)**: All 14 perturbations (`a0 ± 0.03`, `r0 ± 0.03`, `t ± 0.50`, `y0 ± 0.10`, `W_beam ± 0.20`, `L_beam ± 1.00`, opposing `(r0 ± 0.02, t ∓ 0.30)`) maintained **`14/14 all_6_targets_met = true`**, `SCORE in [2.566311, 2.583855]`, `Q_worst in [15,797.6, 15,884.0]`, `dl_sys_min >= 5.380 nm`, `Q0/Q1_sys_min = 100.0`.

3. **Track 1 (`in_domain`), Track 2 `Nx=32`, Track 3, and Track 4 Advances (Iter 25)**:
   - **Track 1 Cross-Synthesized (`best_track1_cross_synth.py`, `Call #10148`)**: Combining `Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`SCORE = 0.702295, Q_worst = 1,675.7`, `C^inf` Gaussian-Hermite cladding barrier `dy_bar = -2.2 nm, ny_bar = 1.36`) with inner `|n|=1` longitudinal pinning (`pin_dx1 = -0.4 nm`) lifted `SCORE` to **`0.711221`** (**`7.43x`** L3), **`Q_worst = 1,725.4`** (**`6.02x`** L3), **`Q_robust = 2,064.4`**, `Q_rad = 5,954.5`, `Gamma_GaN = 0.7401` (`in_domain`), though `Gamma_GaN < 0.75` and `cm_drift = 0.5578 > 0.50` persist.
   - **Track 2 `Nx=32` SmoothBasis (`Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, `Call #10034`)**: Concentrating `n_tap_start = 31` + decoupled `L_y1/L_y2` (`602.0/595.5`) reached `SCORE = 1.986893`, `Q_worst = 12,695.7`, `dl_sys_min = 5.831 nm`.
   - **Track 3 (`best_track3.py`, `Call #10037`)**: `SCORE = 0.764254`, `Q_worst = 1,515.3`, `Gamma_GaN = 0.8588`, `S_wall = 0.9576`, `Vm = 6.0171` (Regime B sapphire prime candidate).
   - **Track 4 (`Track4_Aperiodic_BIC_Architect/best_ansatz.py`, `Call #10038`)**: `SCORE = 0.083850`, `Q_worst = 1,752.5`, `Vm = 5.8595`.

---

## 2. Falsified Assumptions & Dead Ends (Epoch 8 — Evaluator v4.2)

1. **FALSIFIED (Iter 25 P1) — "Increasing `N_x` to `34` or widening `W_beam >= 543 nm` inherently prevents `Q0/Q1_sys = 100.0` and `dl_sys > 5.4 nm`."**
   - Iter 24 `N_x = 34` failed only due to `<443.4 nm` blue-detuned mode intrusion (`a0=131.8`) or stiff `delta_c=0.09–0.10` at `L=9600`. Pairing `N_x = 34` with `W_beam=543.6 nm`, `y0=101.85 nm`, softened 2-`erf` (`delta_c=0.0743`), `L_beam=9624.0 nm`, and `Hermite-Y` achieved `Q0/Q1_sys=100.0`, `dl_sys=5.537 nm`, and `Q_worst=15,844.2` (`all_6_targets_met=true`).
2. **FALSIFIED (Iter 25 P1) — "Extending `L_beam >= 9626 nm`, widening `W_beam >= 544 nm`, or lowering `delta_c <= 0.073` on `N_x = 34` remains cliff-free."**
   - `L_beam >= 9626 nm` dropped `Q_worst` by ~1,900 (`15,478 -> 13,569`); `W_beam = 544.0 nm` hit the `M1` crossing (`Q0/Q1=3.7/3.3`); `delta_c <= 0.073` failed systematic corners (`Q0/Q1_sys=0.3` or `dVm_sys_max=0.3369 > 0.20`). Keeping `L=9624.0, W=543.6, delta_c=0.0743` avoids all three boundaries with verified 14/14 neighborhood stability.
3. **FALSIFIED (Iter 25 P2) — "`N_x = 33` (`L_beam = 9600–9650 nm`) with `2-erf + Hermite-Y + end-tap` bridges `N_x = 32` and `N_x = 34` above `SCORE = 1.987`."**
   - Across 5 probes (`e1_nx33_*`, `e1b_nx33_*`, `Calls #10065–#10067, #10078–#10079`), even wavelength-centered `N_x = 33` (`a0=132.02–132.10, L=9624`) saturated at `Q_worst = 13,882–13,909`, `dl_sys = 3.15–4.00 nm`, `SCORE = 1.684–1.854` (`met=false`), far behind `N_x = 34` (`2.583487`, `15,844.2`).
4. **FALSIFIED (Iter 25 P1) — "Adding `dy4 != 0`, 3rd-stage `delta_c3 != 0`, or `cx2 != 0` on converged `N_x = 32` `DFM-1D`, or tuning `N_x = 32` `L_beam` by `±20–200 nm`, breaks `dl_sys >= 6.0 nm`."**
   - Even tiny `dy4 = ±0.08 nm` (`SCORE = 1.9789–1.9803`) or `delta_c3 = ±0.0004` (`1.9487–1.9771`) narrowed `dl_sys`, while `L_beam` shifts of `±20–200 nm` caused end-stub Fabry-Perot drops (`dl_sys = 0.554–4.908 nm`).
5. **FALSIFIED (Iter 25 P1–P2) — "Parametric `W1` envelope tuning (`Hermite-Y` barrier `dy_bar`, axial `erf`, localized `dx_loc`, or `pin_dx1`) simultaneously closes Track 1 `Gamma_GaN >= 0.75`, `cm_drift <= 0.50`, and `Q0/Q1_sys >= 5.0` `in_domain`."**
   - Across 175 Track 1 probes (`Track1_Smooth_W1` + `exp4_t1_pin_check`), axial `erf` expansion (`dx1_c < 0`) boosted `Q_rad` to `10,245.9` but collapsed `Q0/Q1_sys` (`0.55`); stronger `dy_bar = -2.6` fixed `cm_drift = 0.312` at the cost of `dVm_rel = 0.253`; `t=175, mg_dy=15` hit `Gamma_GaN=0.7536` but collapsed `Q0/Q1_sys=0.44`. Track 1 requires all-hole `adjoint_25d` seeded from `best_track1_cross_synth.py` (`0.711221`).
6. **FALSIFIED (Iter 24) — "Discontinuous 1–2 hole `(dx, dy)` shifts in `DFM-1D`, or Regime A `M0=14–17` `MPL-WGM` `disk` variants with `t <= 155 nm`, beat `C2v` `Hermite-Y` `DFM-1D` or clear `Vm <= 5.0` + `dl_sys >= 3.0 nm`."**
   - Abrupt `DFM-1D` core shifts dropped `Q_ideal` `1.5x–7x` (`36k–168k`); Regime A `M0=17` disks remained at `Vm = 5.61–6.15 > 5.0`.
