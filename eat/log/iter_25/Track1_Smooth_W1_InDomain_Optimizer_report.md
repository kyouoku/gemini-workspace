# Agent Report: Track1_Smooth_W1_InDomain_Optimizer (Iteration 25)

Track 1 smooth Gaussian-Hermite transverse barrier (smooth_hermite_w1_modegap_c2v_t1_v1) lifted SCORE=0.702295 (+6.40%), Q_worst=1675.663 (+10.97%), Gamma_GaN=0.7394, in_domain (ood=0.0).

# EAT Iteration 25 — Track 1 Smooth-Envelope `in_domain` Cavity Optimizer Report

- **Role**: `Track1_Smooth_W1_InDomain_Optimizer`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Exported Track 1 Champion**: `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`smooth_hermite_w1_modegap_c2v_t1_v1`, Call #9995 -> `SCORE = 0.702295`, `Q_worst = 1,675.663`, `in_domain`)

---

## Hypothesis

1. **H-t1i25-smooth-hermite-w1-transfer**: Replacing the discrete `|n|==2` row hack (`dy2_loc_nm = -1.7`) in `pinned_w1_modegap_hetero_c2v_t1_v1` (`SCORE = 0.660059`, `Q_worst = 1,510.0`) with a $C^\infty$-smooth Gaussian-Hermite transverse barrier shaping across inner cladding rows (`dy_bar * vb^2 * exp(1 - vb^2) * exp(-0.5*(x0/L_bar)^2)` plus `(1 + hy_n2 * v^2) * exp(-v^2)`), co-optimized with `(a_nm, r0_nm, t_nm, mg_dy_nm, mg_lx_nm)` via automated Nelder-Mead, will keep `trust_region_status = "in_domain"`, lift `Q_worst`, `Q_rad`, `Gamma_GaN`, and `SCORE`, and preserve clean systematic-corner single-mode margins (`Q0/Q1_sys_min >= 5.0`, `delta_lambda_sys_min >= 3.0 nm`).
2. **H-t1i25-axial-erf-expansion-in-w1**: Applying smooth axial `erf` expansion (`dx1_c < 0`, local core pitch stretching $a_x(0) > a$) along the W1 waveguide will lower the waveguide mode-gap edge, boosting `Q_rad`, `Q_lat`, `Gamma_GaN`, and cutting `S_wall` compared to zero axial modulation or axial compression (`dx1_c > 0`).
3. **H-t1i25-joint-gamma-cm-singlemode-closure**: Balancing moderate slab thickening (`t = 171-176 nm`), smooth Gaussian-Hermite transverse barrier compression (`dy_bar < 0`), and gentle axial `erf`/Hermite modulation (`dx1_c < 0`, `hy_x2 > 0`) on the `N = 728` W1 manifold can simultaneously satisfy `Gamma_GaN >= 0.750`, `cm_drift_over_a <= 0.50`, and `Q0/Q1_sys_min >= 5.0` inside `in_domain`.

---

## Experiments

All `172` exploration/optimization probes (`Exp 1`–`Exp 10`) and `1` final `best_ansatz.py` verification (`Call #9995`) were pre-validated against strict fabrication gates (`40 <= N <= 900`, `2r0 >= 60 nm`, `w_min >= 40 nm`, `AR <= 2.80`, `140 <= t <= 180 nm`, `max_r <= 2500 nm`, exact `C2v` symmetry, `infinite_slab`, strictly non-L3) via `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/harness.py` and logged to `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/probe_log.jsonl`.

1. **Exp 1 (`exp1_diagnostic_mechanisms.py`, 14 probes)**: Diagnosed smooth `dy_bar` vs discrete `dy2_loc`, `hy_n2`, axial `erf` compression (`dx1_c = +0.015, +0.030`) vs expansion (`dx1_c = -0.015..-0.030`, uniform and row-localized), axial Hermite `hy_x2 = +-0.30`, and `(r0=33.6-33.8, t=170-172)` shifts.
2. **Exp 2 & Exp 3 (`exp2_erf_exp_balance.py`, `exp3_centered_smooth_w1.py`; 27 probes)**: Traded `mg_dy` (`0.0–12.4 nm`) against axial `erf` expansion (`dx1_c = -0.006..-0.045`), two-stage `erf` (same-sign and opposing core/shoulder), and `a_nm = 141.4–143.4 nm` to keep `lambda0` near `440–444 nm`.
3. **Exp 4 & Exp 5 (`exp4_core_focus_and_gamma.py`, `exp5_1d_sensitivity.py`; 30 probes)**: Evaluated core-focused narrow wells (`mg_lx = 280–340 nm, w1_dy0 = 0.2–0.4`), strong barriers (`dy_bar = -2.6..-5.2`), low-fill `a = 144.2–144.8 nm`, and isolated 1-at-a-time partial sensitivities (`dx1_c = +-0.003`, two-scale `mg_lx + mg_lx2`, `hy_x2 = +-0.12`, `hy_n2`, `dy_bar = -2.6`, `t = 170.0`, `r0 = 33.8`, `w1_dy0 = 0.20, 1.00`).
4. **Exp 6 & Exp 7 (`exp6_zero_outer_shift_and_t_r0.py`, `exp7_zero_net_2erf_and_sweep.py`; 24 probes)**: Tested zero-outer-shift localized axial modulation (`-dx_loc_c * x0 * exp(-0.5*(x0/Lx_loc)^2)`), zero-net-shift two-stage `erf` (`dx1_c * Lx1 + dx2_c * Lx2 = 0`), thicker slabs (`t = 172–178 nm`), and `dy_bar`/`hy_n2` centering.
5. **Exp 8a & Exp 8b (`exp8a_bridge_search.py`, `exp8b_automated_polish.py`; 52 probes)**: Bridged winning smooth levers (`e8a_cm_bar22_ny122_t171` reached `SCORE = 0.686693`), followed by a 10-probe pattern scan and 26-evaluation 7D Nelder-Mead optimization over `(a_nm, r0_nm, t_nm, mg_dy_nm, mg_lx_nm, dy_bar_nm, ny_bar)` reaching `SCORE = 0.692382` (`e8b_nm_08`) and `Q_worst = 1,670.6` (`e8b_nm_18`).
6. **Exp 9 & Exp 10 (`exp9_final_polish_and_audit.py`, `exp10_plateau_center.py`; 25 probes) + Final Export (`Call #9995`)**: Polished `ny_bar`, `dy_bar`, `hy_n2`, `t_nm`, and `a_nm`, ran a 6-point neighborhood stability audit (`a +- 0.03`, `r0 +- 0.03`, `t +- 0.5`), and exported `best_ansatz.py` (`e10_a14345_r3425_t1720_hyn02_ny136`).

---

## Results

| Candidate (`eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/...`) | `SCORE` | `Q_worst` (`Q_rob` / `Q_sys`) | `Q_ideal` (`Q_rad` / `Q_lat`) | `Vm` | `dVm_r` / `dVm_s` | `cm_drift` | `Q0/Q1` (`nom`/`sys`) | `dl` (`nom`/`sys`) | `Gamma_GaN` / `S_wall` | Gate Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Frozen L3 Baseline** (`eat/archive/baseline_l3_iter22.py`) | `0.095727` | `286.6` (`4,483.2`/`286.6`) | `10,495.4` (`33.7k`/`15.2k`) | `2.103` | `0.105`/`1.017` | `0.198` | `16.75`/`5.51` | `12.73`/`9.09` | `0.8066` / `2.1177` | `FAIL(dVm_s)` |
| **Iter 24 Track 1 Ref** (`generated/e1_ref_best_track1.py`) | `0.660059` | `1,510.0` (`1,852.1`/`1,510.0`) | `4,173.0` (`5,481.0`/`17,486.8`) | `4.013` | `0.065`/`0.192` | `0.560` | `6.66`/`6.09` | `6.25`/`6.16` | `0.7349` / `2.9192` | `FAIL(cm, Gam)` |
| **`best_ansatz.py`** (`smooth_hermite_w1_modegap_c2v_t1_v1`, Call #9995) | **`0.702295`** | **`1,675.7`** (`1,907.3`/`1,675.7`) | **`4,352.6`** (`5,667.7`/`18,759.3`) | `4.105` | `0.171`/`0.187` | `0.543` | **`6.69`/`6.36`** | **`6.39`/`6.30`** | `0.7394` / `2.8984` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/aud_a_m003.py` (max `SCORE` probe) | **`0.703689`** | `1,664.6` (`1,897.1`/`1,664.6`) | `4,313.9` (`5,626.5`/`18,492.9`) | `4.095` | `0.191`/`0.194` | `0.540` | `6.82`/`6.44` | `6.38`/`6.29` | `0.7387` / `2.9014` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e9_t1720_a14345_ny135.py` | `0.699642` | `1,666.9` (`1,907.0`/`1,666.9`) | `4,352.5` (`5,666.2`/`18,773.0`) | `4.103` | `0.172`/`0.186` | `0.544` | `6.65`/`6.32` | `6.39`/`6.30` | `0.7394` / `2.8987` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e8b_nm_25.py` (max `Q_rob` smooth plateau) | `0.682031` | `1,536.8` (**`2,123.3`**/`1,536.8`) | `4,356.0` (`5,717.3`/`18,294.7`) | `4.085` | `0.178`/`0.198` | `0.535` | `7.07`/`6.14` | `6.30`/`6.22` | `0.7387` / `2.9023` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e5_bar_m26_ny13.py` (`cm_drift <= 0.50` pocket) | `0.632776` | `1,469.3` (`1,853.9`/`1,469.3`) | `4,164.4` (`5,483.0`/`17,316.3`) | `4.042` | `0.253`/`0.207` | **`0.312`** | `6.51`/`5.92` | `6.26`/`6.17` | `0.7352` / `2.9162` | `FAIL(dVm, Gam)` (`in_domain`) |
| `generated/e1_erf_exp_m020_loc.py` (strong `erf` expansion) | `0.013411` | `432.6` (`2,215.8`/`432.6`) | `7,697.4` (**`10,245.9`**/`30,947.1`) | `3.198` | `0.094`/`1.209` | `0.643` | `4.22`/`0.55` | `8.42`/`2.89` | `0.7475` / `2.8217` | `FAIL(lam, dVm_s, cm, Q01, dls, Gam)` |
| `generated/e6_t175_r344_a1428_mg150.py` (`Gamma >= 0.75`) | `0.003661` | `304.4` (`2,151.4`/`304.4`) | `5,184.8` (`6,205.0`/`31,537.2`) | `3.826` | `0.172`/`2.082` | `1.037` | `5.15`/`0.44` | `7.85`/`4.56` | **`0.7536`** / **`2.7760`** | `FAIL(dVm_s, cm, Q01s)` |

### Key Verified Advances in `best_ansatz.py` (`smooth_hermite_w1_modegap_c2v_t1_v1`)
- **Geometry & Fabrication Gates (100% PASS)**: `slab_shape = "infinite_slab"`, `track = "track1_2d_topo"`, `N = 728`, `a_nm = 143.45`, `r0_nm = 34.25` (`2r0 = 68.50 nm >= 60 nm`), `t_nm = 172.0` (`AR = 2.5109 <= 2.80`), `w_min = 70.406 nm >= 40.0 nm`, `max_r = 2103.740 nm <= 2500.0 nm`, exact `C2v` symmetry, deterministic, `trust_region_status = "in_domain"` (`ood_distance = 0.0`).
- **Performance vs Iter 24 Track 1 & Frozen L3 Baseline**:
  - `SCORE`: `0.660059 -> 0.702295` (`+6.40%` over Iter 24 Track 1; **`7.34x`** frozen L3 `0.095727`).
  - `Q_worst`: `1,510.0 -> 1,675.7` (`+10.97%` over `best_track1.py`, beating `t1e5_pindxm04` `1,649.5` as well; **`5.85x`** frozen L3 `286.6`).
  - `Q_robust_sigma3`: `1,852.1 -> 1,907.3` (and `2,123.3` at neighbor `e8b_nm_25`).
  - `Q_ideal`: `4,173.0 -> 4,352.6` (`Q_rad: 5,481.0 -> 5,667.7`, `Q_lat: 17,486.8 -> 18,759.3`).
  - Systematic-corner single-mode & volume margins: `Q0/Q1_sys_min: 6.093 -> 6.363`, `dl_sys_min: 6.158 -> 6.305 nm`, `dVm_sys_max: 0.1915 -> 0.1873`, `cm_drift: 0.5597 -> 0.5427`, `Gamma_GaN: 0.7349 -> 0.7394`, `S_wall: 2.9192 -> 2.8984`.
  - Smooth neighborhood plateau confirmed (`e9_hyn2_m05_ny135` +/- `0.03 nm` in `a/r0` and +/- `0.5 nm` in `t`: `SCORE = 0.6739–0.7037`, `Q0/Q1_sys_min = 6.07–6.51`, `dl_sys_min = 6.22–6.30 nm`).

---

## Falsified Assumptions

1. **FALSIFIED — "Smooth axial `erf` pitch modulation (`dx1_c != 0`) or zero-outer-shift localized axial modulation (`dx_loc_c != 0`) transfers monotonically to Track 1 W1 without degrading `Q0/Q1_sys_min`."**
   - *Why*: Unlike 1D `DFM-1D` nanobeams (which have a wide `Q0/Q1 = 100.0` single-mode gap), the 2D `N = 728` W1 slab operates in a narrow single-mode spectral window (`dl ~ 6.3 nm`, `Q0/Q1 ~ 6.4`). Axial `erf` compression (`dx1_c > 0`, e.g. `e1_erf_comp_015_uni`: `Q_rad = 4,507`, `Q_lat = 9,432`, `Q0/Q1_sys = 0.26`) weakens confinement, while axial `erf` expansion (`dx1_c = -0.020`, `e1_erf_exp_m020_loc`) strongly boosts `Q_rad = 10,245.9`, `Q_lat = 30,947.1`, `Q_rob = 2,215.8`, and `Gamma_GaN = 0.7475` (`S_wall = 2.8217`) but pulls a competing second mode into the gap (`Q0/Q1_sys = 0.547`, `dVm_s = 1.209`), and even ultra-gentle `dx1_c = -0.0004..-0.003` or `dx_loc_c = -0.0025..-0.008` reduces `Q0/Q1_sys_min` (`2.45–4.80 < 5.0`) or raises `cm_drift` (`0.58–1.25`).
2. **FALSIFIED — "Replacing `mg_dy = 12.4 nm` with pure or dominant axial `erf` expansion + blue-shifted pitch `a <= 142.8 nm` preserves `Q0/Q1_sys_min >= 5.0`."**
   - *Why*: Dropping `a <= 142.8 nm` and `mg_dy <= 11.0 nm` (`e2_pure_erf_m045` through `e3_2erf_m008_m003_a1427`) blue-shifts `lambda0` toward `436–441 nm` near the upper W1 waveguide band edge, dropping `Gamma_GaN` (`0.701–0.739`) and causing systematic-corner delocalization (`dVm_sys_max = 0.53–3.50`, `Q0/Q1_sys_min = 0.14–1.99`).
3. **FALSIFIED — "Low-dimensional smooth W1 envelope tuning alone (`dy_bar`, `hy_n2`, `hy_x2`, `t <= 178 nm`, `r0`, `a`) closes `Gamma_GaN >= 0.750` and `cm_drift <= 0.50` simultaneously while maintaining `Q0/Q1_sys_min >= 5.0`."**
   - *Why*: Strengthening `dy_bar` to `-2.6 nm` (`e5_bar_m26_ny13`) fixes `cm_drift = 0.312 <= 0.50` with `Q0/Q1_sys = 5.92`, yet triggers disorder volume fluctuation (`dVm_rel = 0.253 > 0.20`) and stays at `Gamma_GaN = 0.7352`. Raising `t` to `172.0 nm` (`best_ansatz.py`) lifts `Gamma_GaN` to `0.7394` safely, whereas pushing `t = 175 nm, mg_dy = 15.0 nm` (`e6_t175_r344_a1428_mg150`) achieves `Gamma_GaN = 0.7536 >= 0.750` (`S_wall = 2.7760`) only by triggering a systematic-corner competing mode (`Q0/Q1_sys = 0.438`, `dVm_s = 2.082`).

---

## Next Steps

1. **All-Hole Continuous Coordinate Adjoint / Gradient Optimization (`adjoint_25d` / `grad_probe.py`)**: Seeded directly from `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`SCORE = 0.702295`, `Q_worst = 1,675.7`, `in_domain`), optimize individual symmetric `|n|=1..4` hole orbits `(dx, dy)` with explicit penalty constraints on `Gamma_GaN >= 0.750`, `cm_drift <= 0.50`, and `Q0/Q1_sys_min >= 5.0` to decouple the competing mode from core confinement (and transfer `e1_erf_exp_m020_loc`'s `Q_rad > 10k` physics).
2. **3D FDTD Grounding (`FR-CAL-04`)**: Include `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` in the upcoming Colab GPU / HP Z840 PyMeep 3D FDTD verification batch alongside `t1e5_pindxm04_t168_a1434.py` and `best_track1.py` to test whether the `Gamma_GaN ~ 0.74` / `Q0/Q1` competing-band boundary holds in full 3D Maxwell.
