# Agent Report: Track1_Track3_Speciation_Architect (Iteration 24)

Mapped Track 1 (best SCORE=0.660059, Q_worst up to 1649.5, falsified wide-channel W4) and Track 3 (best SCORE=0.764254, S_wall=0.9576, falsified double-sided radial waveguides/Bragg disks in finite disk).

# EAT Iteration 24 — Track 1 & Track 3 Speciation Architect Report

- **Role**: `Track1_Track3_Speciation_Architect`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Exported Track 1 Champion**: `eat/candidates/Track1_Track3_Speciation_Architect/best_track1.py` (`pinned_w1_modegap_hetero_c2v_t1_v1`, Call #9320 -> `SCORE = 0.660059`, `Q_worst = 1,509.998`)
- **Exported Track 3 Champion**: `eat/candidates/Track1_Track3_Speciation_Architect/best_track3.py` (`mpl_wgm_m17_n6_17_17_v1`, Call #9321 -> `SCORE = 0.764254`, `Q_worst = 1,515.269`)
- **Exported Role Overall Champion**: `eat/candidates/Track1_Track3_Speciation_Architect/best_ansatz.py` (`mpl_wgm_m17_n6_17_17_v1`, Call #9322 -> `SCORE = 0.764254`, `Q_worst = 1,515.269`)

---

## Hypothesis

1. **H-t1i24-wide-channel-gamma-vs-singlemode (Track 1 W1 Channel Widening & Slab Thickening)**: Widening the baseline W1 solid waveguide channel (`w1_dy0_nm` from `0.65 nm` to `1.4–8.0 nm`), thickening the slab (`t_nm` from `166.8 nm` to `168–179 nm`, `AR <= 2.80`), and compensating pitch `a_nm` downward (`143.6 -> 135.0–142.8 nm`) to center `lambda0` near `442 nm` will pull modal energy out of `|n|=1` etched sidewalls, lifting `Gamma_GaN >= 0.75`, reducing `S_wall`, and pushing `pi/a` further outside the air light cone to raise `Q_rad`.
2. **H-t1i24-inner-row-dx-pinning (Track 1 Symmetric Inner-Row Tailoring & `mg_ny_decay`)**: Tightening transverse envelope decay (`mg_ny_decay = 1.50–1.75`) and applying inward longitudinal `|n|=1` hole shifts (`pin_dx1 < 0`) plus multi-shell `|n|=2,3` grading will close `cm_drift_over_a <= 0.50` and raise `Q_rad` and `Q_worst` without sacrificing `Q0/Q1_sys_min >= 5.0` or `dVm_rel_sigma3nm <= 0.20`.
3. **H-t3i24-double-sided-and-bragg-disk (Track 3 Double-Sided Radial Waveguide & Concentric Bragg Disks)**: Trapping the WGM inside an annular GaN channel bounded on both sides by staggered `M0` hole rings (with dense outer Bragg cladding `N_out ~ 2*pi*R/135 nm`) or inside a multi-ring concentric Bragg disk (`r_first = 115–172 nm`) will compress `Vm` from `6.02` into `[1.5, 5.0]`, widen `delta_lambda_sys_min >= 3.0 nm`, and balance scattering amplitudes across inner/outer staggered rings to raise `Q_rad`.
4. **H-t3i24-compact-buffer-and-thin-slab (Track 3 Compact Outer Buffer / Thin-`t` `M0=15..17`)**: Shrinking outer dielectric buffer `w_edge` (`177 -> 114–141 nm`) or thinning the slab (`t = 179.5 -> 143–155 nm`) on `M0 = 15–17` `MPL-WGM` disks will compress `Vm <= 5.0` while preserving `Gamma_GaN >= 0.75` and `Q_rad >= 1,500`.

---

## Experiments

All 83 black-box probes (`50` Track 1, `33` Track 3) were pre-validated against strict fabrication gates (`2r0 >= 60 nm`, `w_min >= 40 nm`, `w_edge >= 40 nm` for `disk`, `AR <= 2.80`, `140 <= t <= 180 nm`, `40 <= N <= 900`, `max_r <= 2500 nm`) via `eat/candidates/Track1_Track3_Speciation_Architect/harness.py` and logged to `eat/candidates/Track1_Track3_Speciation_Architect/probe_log.jsonl`.

1. **Track 1 Exp 1 (`t1_exp1_wide_channel.py`, 12 probes)**: Swept `w1_dy0 = 0.65..10.0 nm`, `t = 166.8..179.0 nm`, `a = 135.0..143.6 nm`, `r0 = 34.25..35.5 nm`, `dx_amp = 3.0 nm`, and `pin_dx1 = +/-2.0 nm` (`N = 720–728`).
2. **Track 1 Exp 2 (`t1_exp2_sweetspot.py`, 12 probes)**: Probed the intermediate regime (`w1_dy0 = 0.65..3.5 nm`, `t = 168–172 nm`, `r0 = 33.5–34.25 nm`, `mg_dy = 9.5–12.4 nm`, `mg_ny_decay = 1.55–1.58`, `pin_dy1 = +1.5`, `pin_dx1 = +/-2.0`, `dy3_loc = -2.0`).
3. **Track 1 Exp 3 (`t1_exp3_centered_442nm.py`, 12 probes)**: Anchored on `e16_ny150` (`cm_drift = 0.271`), sweeping `(w1_dy0, t, r0, a)` to hold `lambda0` near `440.5–443.0 nm`, plus shallow-well wide-channel (`w1_dy0 = 4.0, mg_dy = 6–8 nm`).
4. **Track 1 Exp 4 & Exp 5 (`t1_exp4_final_push.py`, `t1_exp5_polish.py`; 14 probes)**: Fine Pareto mapping around `pinned_w1_modegap_hetero_c2v_t1_v1` (`mg_ny_decay = 1.65–1.85`, `mg_lx = 400–430 nm`, `t = 166.8–171.0 nm`, `r0 = 33.7–34.25 nm`, `pin_dx1 = -0.4..-0.8 nm`, `dy3_loc = -0.6..-1.0 nm`).
5. **Track 3 Exp 1 (`t3_exp1_architectures.py`, 10 evaluated / 5 skipped)**: Tested tightened outer buffers (`w_edge = 114–141 nm`) on `M0 = 15, 16, 17`, preliminary double-sided `M0 = 15` (`N = 53`), and hex-lattice PhC core disks (`a = 155 nm`, `N = 120–144`).
6. **Track 3 Exp 2 (`t3_exp2_double_sided_and_bragg.py`, 12 evaluated / 1 skipped)**: Tested staggered double-sided radial waveguides (`M0 = 12, 14`), 7-ring concentric radial Bragg disks (`r_first = 115–160 nm`, `R_disk = 940–1020 nm`, `N = 161–174`), `M0 = 17` radial squeeze (`R2 = 405 nm`, 4-ring `[6,12,17,17]`), `t = 155 nm`, and `p_moire = 2, dr = 4 nm`.
7. **Track 3 Exp 4 & Exp 5 (`t3_exp4_final_push.py`, `t3_exp5_polish.py`; 13 probes)**: Tested dense-Bragg double-sided waveguides (`N = [7,14,14,28,34,40]` / `[7,15,15,30,35,40]`), 10-ring golden-twist Bragg disks (`R_disk = 1550 nm`, `N = 336–342`), thin-`t` `M0 = 17` (`t = 143 nm`), coprime `M0 = 16` (`N = [9,16,16]`), `t = 180.0 nm`, and `M0 = 17` `dl_sys >= 3.0 nm` / `Q_worst` polishing.
8. **Final Verification (`Calls #9320–#9322`)**: Exported `best_track1.py`, `best_track3.py`, and `best_ansatz.py` inside `eat/candidates/Track1_Track3_Speciation_Architect/` and confirmed all three with `eat_ctl.py probe`.

---

## Results

### Track 1 (`track1_2d_topo`, `infinite_slab`, `in_domain`)

| Candidate (`eat/candidates/Track1_Track3_Speciation_Architect/...`) | `SCORE` | `Q_worst` (`Q_rob` / `Q_sys`) | `Q_ideal` (`Q_rad` / `Q_lat`) | `Vm` | `dVm_r` / `dVm_s` | `cm_drift` | `Q0/Q1` (`nom`/`sys`) | `dl` (`nom`/`sys`) | `Gamma_GaN` / `S_wall` | Gate Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`best_track1.py`** (`pinned_w1_modegap_hetero_c2v_t1_v1`, Call #9320) | **`0.660059`** | `1,510.0` (`1,852.1`/`1,510.0`) | `4,173.0` (`5,481.0`/`17,486.8`) | `4.013` | `0.065`/`0.192` | `0.560` | `6.66`/`6.09` | `6.25`/`6.16` | `0.7349` / `2.9192` | `FAIL(cm, Gam)` |
| `generated/t1e5_dy3m06_t168_ny182.py` | `0.653110` | `1,506.2` (`1,867.8`/`1,506.2`) | `4,221.8` (`5,543.0`/`17,712.9`) | `4.035` | `—`/`0.201` | `0.569` | `6.37`/`6.01` | `6.27`/`6.18` | `0.7361` / `2.9134` | `FAIL(dVm_s, cm, Gam)` |
| `generated/t1e5_pindxm04_t168_a1434.py` | `0.634461` | **`1,649.5`** (**`2,004.9`**/`1,649.5`) | `4,297.3` (`5,660.6`/`17,843.6`) | `4.110` | `<=0.20`/`0.162` | `0.593` | `6.03`/`5.70` | `6.29`/`6.20` | `0.7362` / `2.9129` | `FAIL(cm, Gam)` |
| `generated/t1e4_pindx_m08_dy3_m10.py` | `0.596566` | `1,434.0` (**`2,028.9`**/`1,434.0`) | **`4,429.3`** (**`5,991.3`**/`16,989.4`) | `4.154` | `<=0.20`/`0.178` | `0.592` | `5.62`/`5.31` | `6.15`/`6.06` | `0.7363` / `2.9102` | `FAIL(cm, Gam)` |
| `generated/t1e5_e16_lx430_dy2m19.py` | `0.575865` | `1,485.4` (`1,853.9`/`1,485.4`) | `4,150.9` (`5,483.3`/`17,083.2`) | `4.077` | `0.291`/`0.203` | **`0.244`** | `7.57`/`5.95` | `6.28`/`6.04` | `0.7355` / `2.9144` | `FAIL(dVm_r, dVm_s, Gam)` |
| `generated/t1_w4_t176_a1390.py` | `0.028950` | `321.4` (`3,362.2`/`321.4`) | `6,980.4` (**`11,472.5`**/`17,827.5`) | `3.951` | `0.243`/`0.186` | `0.937` | `2.84`/`0.28` | `3.49`/`1.83` | **`0.8125`** / **`2.0501`** | `FAIL(lam, dVm_r, cm, Q01, dls)` |

### Track 3 (`track3_wgm_disk`, `disk`)

| Candidate (`eat/candidates/Track1_Track3_Speciation_Architect/...`) | `SCORE` | `Q_worst` (`Q_rob` / `Q_sys`) | `Q_ideal` (`Q_rad` / `Q_lat`) | `Vm` | `dVm_s` / `cm` | `Q0/Q1` (`nom`/`sys`) | `dl` (`nom`/`sys`) | `Gamma_GaN` / `S_wall` | Gate Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`best_track3.py` / `best_ansatz.py`** (`mpl_wgm_m17_n6_17_17_v1`, Calls #9321/#9322) | **`0.764254`** | **`1,515.3`** (`1,692.2`/`1,515.3`) | **`1,812.6`** (`1,837.5`/`134,084.9`) | `6.017` | `0.013`/`0.007` | `47.28`/`34.53` | `2.68`/`2.54` | **`0.8588`** / **`0.9576`** | `FAIL(Vm, dl, dls)` |
| `generated/t3e4_m17_dl3_r697_r357.py` | `0.754068` | `1,190.1` (`1,377.9`/`1,190.1`) | `1,467.4` (`1,488.1`/`105,222.9`) | `6.061` | `0.016`/`0.009` | `41.54`/`30.41` | `3.10`/`2.97` | `0.8496` / `1.0163` | `FAIL(Vm, dls)` |
| `generated/t3e5_opt_c_bridge.py` | `0.740748` | `1,141.3` (`1,203.2`/`1,141.3`) | `1,271.5` (`1,298.0`/`62,230.0`) | `6.151` | `0.019`/`0.011` | `37.79`/`30.20` | **`3.12`** / **`3.02`** | `0.8461` / `1.0104` | `FAIL(Vm)` |
| `generated/t3e2_m17_t155_r335.py` | `0.703662` | `1,401.2` (`1,504.5`/`1,401.2`) | `1,588.8` (`1,641.9`/`49,144.2`) | `5.771` | `0.018`/`0.008` | `29.74`/`23.53` | `2.34`/`2.24` | `0.8479` / `0.9115` | `FAIL(Vm, dl, dls)` |
| `generated/t3e4_m17_t143_r33.py` | `0.659596` | `1,275.8` (`1,275.8`/`1,283.7`) | `1,338.9` (`1,413.3`/`25,439.5`) | **`5.608`** | `0.013`/`0.007` | `21.01`/`18.63` | `2.30`/`2.12` | `0.8351` / `0.8985` | `FAIL(Vm, dl, dls)` |
| `generated/t3e2_bragg_rf135_ar122_r35.py` | `0.005298` | `24.1` (`56.0`/`24.1`) | `56.6` (`63.9`/`497.0`) | **`2.396`** | `0.461`/`0.395` | `2.86`/`1.37` | `10.82`/`5.37` | `0.4230` / `2.6008` | `FAIL(lam, dVm, Q01, Gam)` |

---

## Falsified Assumptions

1. **FALSIFIED (Track 1) — "Widening the W1 waveguide channel (`w1_dy0 >= +1.4 nm`) with thicker slab (`t >= 171 nm`) and blue-shifted `a_nm` closes `Gamma_GaN >= 0.75` while preserving single-mode corner margins (`Q0/Q1_sys >= 5.0`)."**
   - *Why*: In `t1_exp1`–`t1_exp4`, widening `w1_dy0` to `4.0–10.0 nm` (`t = 176–179 nm, a = 135–139 nm`) did boost `Gamma_GaN` to `0.8120–0.8164`, slash `S_wall` to `2.015–2.050`, and raise `Q_rad` to `7.5k–13.6k` (`t1_w4_t176_a1390`, `t1_w6_t178_a1375`). However, even gentle widening (`w1_dy0 >= 1.1–1.4 nm` at `t >= 170 nm`) pulls a competing second W1 band/mode into the gap (`Q0/Q1` drops from `6.66/6.09` to `1.56–3.95` nominally and `0.17–2.50` at systematic corners) and raises `dVm_rel_sigma3nm` (`0.26–0.34 > 0.20`).
2. **FALSIFIED (Track 1) — "Moderately tightening `mg_ny_decay` (`1.65–1.72`) and `mg_lx` (`400–415 nm`) around `best_track1.py` fixes `cm_drift <= 0.50` without losing `Q0/Q1` or `dVm_rel`."**
   - *Why*: In `t1_exp4` (`t1e4_ny172_lx415`, `t1e4_ny165_lx415`), `cm_drift` stayed `0.577–0.631` while `Q0/Q1` dropped below `5.0` (`4.38–4.66`) and `dVm_rel` rose to `0.205–0.240`. The `cm_drift <= 0.50` pocket at `mg_ny_decay = 1.50` (`e16_ny150`: `cm = 0.271`, `t1e5_e16_lx430_dy2m19`: `cm = 0.244`) still suffers `dVm_rel = 0.291–0.296 > 0.20` and `Gamma_GaN = 0.7355 < 0.75`.
3. **FALSIFIED (Track 3) — "Double-sided radial waveguide disks (`N = [7, M0, M0, 2M0, ...]` or `[7, M0, M0, M0]`) or finite-disk concentric radial Bragg mirrors (`r_first = 115–172 nm`) achieve `Q_lat >= 10,000` and `Gamma_GaN >= 0.75` alongside `Vm <= 5.0`."**
   - *Why*: Unlike an `infinite_slab`, placing outer concentric hole rings inside a finite `disk` (`w_edge = 75–219 nm`) disrupts outer-rim azimuthal TIR without forming a full 2D radial bandgap at `440 nm` in `n = 2.40` GaN. Across `t3e2_ds_*`, `t3e4_dsd_*`, `t3e2_bragg_*`, and `t3e4_cbragg_*`, lateral and vertical leakage dominated (`Q_lat = 377–2,087`, `Q_rad = 43.9–171.3`, `Gamma_GaN = 0.307–0.682`), even when `t3e2_bragg_rf135_ar122_r35` reached `Vm = 2.396` and `dl_sys = 5.37 nm`.
4. **FALSIFIED (Track 3) — "Compacting the outer buffer (`w_edge <= 141 nm`) or thinning the slab (`t = 143–155 nm`) on `M0 = 15–17` `MPL-WGM` disks simultaneously clears `Vm <= 5.0` and `dl_sys >= 3.0 nm`."**
   - *Why*: Reducing `w_edge` from `177 nm` to `114–141 nm` (`t3_a1`, `t3_a2`, `t3_a3`, `t3_a5`) drops `Gamma_GaN` to `0.403–0.765` and collapses `Q_rad` (`31.3–529.5`). Thinning `t` from `179.5 nm` to `143.0 nm` (`t3e4_m17_t143_r33`) compresses `Vm` from `6.017` down to `5.608`, still above `5.0`, while lowering `dl_sys` (`2.544 -> 2.120 nm`) and `Q_worst` (`1,515.3 -> 1,275.8`). Coprime `M0 = 16` (`N = [9,16,16]`, `t3e5_m16_n9_41`) still suffers a systematic-corner mode crossing (`Q0/Q1_sys_min = 0.176`).

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`)**: Validate `best_track1.py` (`SCORE = 0.660059`, `in_domain`), `t1e5_pindxm04_t168_a1434.py` (`Q_worst = 1,649.5`), `best_track3.py` (`SCORE = 0.764254`, `ood_distance = 0.2673`), and `t3e5_opt_c_bridge.py` (`dl_sys = 3.02 nm`) in full 3D FDTD (Colab GPU / Z840 PyMeep) to verify whether Track 1's `w1_dy0 = 1.4–4.0 nm` competing mode and Track 3's `Vm ~ 6.0` / `Q_rad ~ 1.8k` hold in true 3D Maxwell.
2. **Track 3 Regime B (`SiO2` / Sapphire, `t <= 200 nm`) & Asymmetric/2D-Core Disks**: Under Regime A, perimeter-annulus `M0 = 17` WGM (`Gamma = 0.859, S_wall = 0.958`) hits a physical circumferential `Vm ~ 5.6–6.0` floor. Next-iteration Track 3 should evaluate `MPL-WGM` in Regime B (`t <= 200 nm` on sapphire/SiO2 where high `n_eff` shines) and test an asymmetric elliptical/2D-PhC core inside a disk (`a ~ 140 nm`) if `Vm <= 5.0` is required in Regime A.
3. **Track 1 Multi-Hole Adjoint Shaping**: Use all-hole coordinate optimization (`adjoint_25d` / CMA-ES over symmetric `|n|=1..4` `(dx, dy)` orbits) seeded from `t1e5_pindxm04_t168_a1434.py` and `t1e5_e16_lx430_dy2m19.py` to decouple `Gamma_GaN >= 0.75` and `cm_drift <= 0.50` from the `Q0/Q1` competing band.
