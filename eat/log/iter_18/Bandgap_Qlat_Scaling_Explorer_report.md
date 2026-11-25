# Agent Report: Bandgap_Qlat_Scaling_Explorer (Iteration 18)

Bandgap_Qlat_Scaling_Explorer completed: c2v_scaled_n7_l3_v1 reached SCORE=1.584193 (+0.755% over 1.572325), Q_robust=4171.08 (retention=0.4296), Q0/Q1=17.718, delta_lambda=12.032nm, Gamma_GaN=0.8070, 18/18 cliff-free; mapped Q_lat scaling vs r0/a and isolated dy_2_30 as a Q_lat killer.

# EAT Iteration 18 Report — Bandgap_Qlat_Scaling_Explorer (Evaluator v4)

## Hypothesis

1. **Deeper-Bandgap Co-Scaled Fill Ratio (`r0/a`) & Shell-Gap-Centered Pitch (`a_nm`)**:
   - The Iteration 17 promoted champion (`eat/candidate/cavity_design.py`, `c2v_multi_hole_6ax_l3_v1`, `SCORE = 1.572325`, `a = 140.12 nm`, `r0 = 32.65 nm`, `r0/a = 0.233015`) is `70%` limited by in-plane lateral leakage (`Q_lat = 14,022.4` vs `Q_rad = 32,939.4`), leaving `Q_ideal = 9,835.4` and `Q_robust = 4,123.6` (`Q_retention = 0.4193`).
   - We hypothesized that co-scaling `(r0/a, a_nm)` upward along a deeper-bandgap contour (`r0/a = 0.2345..0.260`) while dynamically re-centering `R_max_nm` inside the `N = 790` triangular-lattice radial shell gap would strengthen lateral evanescent decay (`Q_lat > 18k–50k`), while the widened alternating-sign $C_{2v}$ core would preserve `Gamma_GaN >= 0.8000` and allow co-adaptation of `(dx, dy)` to lift `Q_ideal`, `Q_robust`, and `SCORE`.
2. **Eliminating the `440.0 nm` Secondary-Mode Crossing & `dy_2_30` Leakage**:
   - In Iteration 17, lowering `a_nm` toward `lambda0 = 440.0 nm` collapsed `delta_lambda_nm` from `11.37 nm` to `0.67 nm`. We hypothesized that specific outer-core transverse displacements (`dy_2_30`, `dy_1_25`, `dy_3_15`, `dy_4_*`) pull a secondary mode into the `440 nm` window and degrade `Q_lat`, and that isolating/re-optimizing these orbits at higher `r0/a` could unlock both higher `Q_lat` and reduced detuning.
3. **Outer Transition-Shell Impedance Matching (`|n| >= 5` and Axial `|m| >= 8`)**:
   - Inward barrier compression on rows `|n| = 3, 4` (`dy_3_15 = -9.0`, `dy_4_00..30 = -3.15..-0.25`) creates a sharp transverse lattice step against unshifted row `|n| = 5`. We hypothesized that extending smooth inward shifts into transition rows `|n| = 5, 6, 7` (and adding 7th/8th axial $\Gamma\text{–}K$ taper holes `dx_0_8`, `dx_0_9`) would improve impedance matching, widen `delta_lambda_nm`, and raise `Q_retention` and `SCORE` without forming peripheral cladding modes.

---

## Experiments

All experiments were run inside `eat/candidates/Bandgap_Qlat_Scaling_Explorer/` and evaluated strictly as a black box via `eat_ctl.py --repo "." probe --candidate ...` under Evaluator v4 (`ng = 201`), logging full JSON metrics to `eat/candidates/Bandgap_Qlat_Scaling_Explorer/probe_history.jsonl`:

1. **Baseline & Shell-Gap Mapping (`exp0_baseline.py`)**:
   - Verified `BASE_PARAMS` (`SCORE = 1.572325`) and computed exact `N = 790` radial shell gaps across `r0/a = 0.233..0.260`.
2. **Deeper-Bandgap Co-Scaled Contour (`exp1_bandgap_contour.py`, 24 probes)**:
   - Swept `r0/a` from `0.230` to `0.260` along two wavelength branches (`440` and `441.5` estimates) with `N = 790` shell-gap centering (`R_max_nm` scaled with `(a_nm, r0_nm)`) vs fixed `R_max = 2100.0 nm` (`N = 754, 766`), plus `dy_1 * 0.85` co-reduction.
3. **Outer Transition-Shell Impedance Matching (`exp2_outer_impedance.py`, `exp3_cliff_and_n5_probe.py`, 43 probes)**:
   - Tested: (a) smooth row-4 continuation `row5_scale` / `row6_scale`, (b) explicit `|n| = 5, 6` $C_{2v}$ orbit shifts (`dy_5_05..35`, `dy_6_00..20`), (c) 7th/8th axial taper holes (`dx_0_8`, `dx_0_9`), (d) Gaussian radial impedance shifts (`outer_dr_amp`), (e) quadratic boundary chirps (`chirp_amp`), and (f) Gaussian outer-row $y$ shifts (`dy_outer_n_amp` for `|n| >= 5` at `r0 = 1350 nm`).
4. **Mode-Crossing & `Q_lat` Isolation (`exp4_core_vs_fill_bridge.py`, `exp5_isolate_dl_and_qrad.py`, `exp6_warmstart_high_ra.py`, 51 probes)**:
   - Interpolated between Iter 16 (`alpha = 0.0`) and Iter 17 (`alpha = 1.0`) cores at `r0/a = 0.233, 0.239, 0.243` around `440.0 nm`, and added each Iter 17 $C_{2v}$ shift group (`A: axial`, `B: n1_inner`, `C: n1_25`, `D: n2_inner`, `E: n2_30`, `F: n3_in`, `G: n4_in`) individually onto `Iter16` at `r0/a = 0.239`.
5. **Black-Box Hooke-Jeeves Optimization & Cliff-Buffered Synthesis (`exp7a`, `exp8`, `exp9`, `exp10`, `exp11`, `exp12`, `exp13`)**:
   - `exp7a_opt_comb_AB_440.py` (80 probes): Optimized the `dy_2_30 = 0` branch from `r0/a = 0.239`, reaching `SCORE = 1.559494` (`Q_ideal = 10,021.3`, `Q_lat = 18,085.7`, `Q_rad = 22,474.1`, `Q_robust = 4,166.9`, `Gamma_GaN = 0.8045`, `w_min = 51.47 nm`).
   - `exp8_opt_from_n5_and_ra236.py` (83 probes): Scanned `r0/a = 0.2330..0.2375` with `n = 5, 6` matching and ran cliff-guarded coordinate search, reaching `best_8.py` (`SCORE = 1.583586`, `a = 140.81 nm`, `r0 = 33.182 nm`, `r0/a = 0.23565`).
   - `exp10_push_qlat_and_detuning.py` (77 probes): Explored higher `r0/a` and `n = 7` shifts (`dy_7_05..25 = -0.4, -0.5, -0.4`), hitting peak `SCORE = 1.585027` (`best_10.py`, `r0 = 33.232 nm`) on the `delta_lambda` cliff boundary (`r0 + 0.02 nm -> dl = 0.76 nm`).
   - `exp11`–`exp13`: Synthesized cliff-buffered `best_ansatz.py` (`c2v_scaled_n7_l3_v1`, `a = 140.81 nm`, `r0 = 33.195 nm`, `r0/a = 0.23574`, `R_max = 2112.224 nm`), verified exact $C_{2v}$ symmetry, determinism, and hard fabrication gates, and executed an **18-point neighborhood stability audit** plus final official `eat_ctl.py probe` (Call #2245).

---

## Results

### Verified Champion & Trade-Off Comparison (Evaluator v4, `ng = 201`)

| Candidate (`eat/candidates/Bandgap_Qlat_Scaling_Explorer/...`) | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`N`) | `TR` (`ood`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Iter 17 Baseline (`cavity_design.py`, `r/a=0.2330`) | `1.572325` | `9,835.4` (`32,939.4` / `14,022.4`) | `4,123.6` (`0.4193`) | `2.0151` | `0.0574` | `0.1984` | `17.356` (`11.373`) | `441.496` (`1.496`) | `0.8071` | `49.120` (`790`) | `in_domain` (`0.0`) |
| `n5_in_n6_in` (`r/a=0.2330` + `n=5,6` match) | `1.573271` | `9,756.2` (`32,838.9` / `13,879.8`) | `4,112.6` (`0.4215`) | `2.017` | `0.0561` | `0.1989` | `17.14` (`11.48`) | `441.495` (`1.495`) | `0.8071` | `49.120` (`790`) | `in_domain` (`0.0`) |
| `s_2360_140.75` (`r/a=0.2360` + `n=5,6` unopt) | `1.575373` | `10,777.5` (`27,289.8` / `17,811.9`) | `4,300.2` (`0.3990`) | `1.975` | — | `0.195` | — (`11.97`) | `442.068` (`2.068`) | `0.8058` | `48.50` (`790`) | `in_domain` (`0.0`) |
| `s_2375_141.15` (`r/a=0.2375` + `n=5,6` unopt) | `1.573415` | `11,037.6` (`24,648.8` / `19,988.3`) | `4,339.7` (`0.3932`) | `1.956` | — | `0.193` | — (`12.23`) | `442.595` (`2.595`) | `0.8052` | `48.21` (`790`) | `in_domain` (`0.0`) |
| `ra0.242_4415_n790` (`r/a=0.2420`, unopt) | `1.324465` | `11,215.3` (`18,975.7` / `27,423.4`) | `4,347.8` (`0.3877`) | `1.911` | — | `0.379` | — (`15.61`) | `444.477` (`4.477`) | `0.8031` | `47.38` (`790`) | `in_domain` (`0.0`) |
| `best_7a.py` (`no dy_2_30`, `r/a=0.2378`) | `1.559494` | `10,021.3` (`22,474.1` / `18,085.7`) | `4,166.9` (`0.4158`) | `1.9434` | `0.0732` | `0.2153` | `19.633` (`11.306`) | `442.937` (`2.937`) | `0.8045` | `51.469` (`790`) | `in_domain` (`0.0`) |
| `best_8.py` (`r/a=0.23565`, buffered core) | `1.583586` | `9,590.8` (`28,372.5` / `14,488.4`) | `4,150.2` (`0.4327`) | `2.0031` | `0.0609` | `0.2008` | `17.491` (`12.005`) | `442.573` (`2.573`) | `0.8070` | `49.030` (`790`) | `in_domain` (`0.0`) |
| `best_10.py` (unbuffered peak, cliff-edge) | `1.585027` | `9,618.8` (`28,175.6` / `14,604.6`) | `4,157.9` (`0.4323`) | `2.0034` | `0.0594` | `0.1994` | `17.608` (`12.078`) | `442.400` (`2.400`) | `0.8070` | `48.930` (`790`) | `in_domain` (`0.0`) |
| **`best_ansatz.py` (`c2v_scaled_n7_l3_v1`, Call #2245)** | **`1.584193`** | **`9,709.3`** (`28,464.5` / **`14,735.6`**) | **`4,171.1`** (**`0.4296`**) | `2.0007` | `0.0605` | `0.2001` | **`17.718`** (**`12.032`**) | `442.512` (`2.512`) | `0.8070` | `49.004` (`790`) | **`in_domain`** (`0.0`) |

### Key Verified Findings

1. **New Verified Peak Candidate (`eat/candidates/Bandgap_Qlat_Scaling_Explorer/best_ansatz.py`, Call #2245)**:
   - Achieves **`SCORE = 1.584193`** (`+0.011868` / `+0.755%` over Iteration 17 champion `1.572325`), with higher `Q_lat` (`14,735.6` vs `14,022.4`), higher `Q_robust` (`4,171.1` vs `4,123.6`), higher `Q_retention` (`0.4296` vs `0.4193`, `+0.0103`), wider single-mode suppression (`Q0/Q1 = 17.718`, `delta_lambda = 12.032 nm`), `Vm = 2.0007`, `Gamma_GaN = 0.8070 >= 0.80`, `w_min = 49.004 nm >= 40.0 nm`, `2*r0 = 66.390 nm >= 60.0 nm`, `max_r = 2107.456 nm <= 2500.0 nm`, `t = 160.0 nm`, `N = 790`, `in_domain` (`ood_distance = 0.0`), exact $C_{2v}$ symmetry, and verified determinism.
2. **Deeper-Bandgap `Q_lat` Scaling vs `Q_retention` & `Gamma_GaN` Trade-Off**:
   - Co-scaling `(r0/a, a_nm)` with `N = 790` shell-gap centering lifts `Q_lat` monotonically from `9,485` (`r0/a = 0.230`) -> `14,004` (`0.233`) -> `18,214` (`0.236`) -> `22,317` (`0.239`) -> `27,423` (`0.242`) -> `34,758` (`0.246`) -> `42,801` (`0.250`) -> `55,769` (`0.260`), remaining `in_domain` throughout.
   - However, `Gamma_GaN` crosses below `0.8000` at `r0/a >= 0.250` (`0.7985`), and without re-optimizing the core, `Q_rad` drops (`32.9k -> 12.0k`) and `Q_retention` falls (`0.419 -> 0.388` at `0.239–0.242`). Optimizer trajectories (`exp8`, `exp10`) gain more `SCORE` by trading some `Q_lat` (`17.8k -> 14.7k`) for higher `Q_retention` (`0.399 -> 0.430`) and `Gamma_GaN = 0.8070` than by pushing `r0/a >= 0.242`.
3. **Physical Origin of the `Q_lat` Drop & `delta_lambda` Cliff**:
   - Single-group addition experiments (`exp5`) on `Iter16` at `r0/a = 0.239` proved that `dy_2_30 = +5.5 nm` alone collapses `Q_lat` from `29,702.5` to `2,546.6` (`cm_drift/a = 0.886`, `delta_lambda = 0.36 nm`), whereas `dy_3_15 = -9.0 nm` actually **raises** both `Q_lat` (`29,703 -> 31,026`) and `Q_rad` (`9,820 -> 12,982`) and `dy_1_inner` (`dy_1_05=8.025, dy_1_15=5.325`) opens `delta_lambda = 11.03 nm` right at `lambda0 = 440.035 nm`.
4. **Outer Transition-Shell Impedance Matching (`n = 5..7` & `dx_0_8..9`)**:
   - Extending smooth inward $y$-compression into rows `|n| = 5, 6, 7` (`dy_5 = -2.01, -2.51, -1.01, -0.50`, `dy_6 = -0.80, -1.60, -0.70`, `dy_7 = -0.4, -0.5, -0.4`) and adding 7th/8th axial taper holes (`dx_0_8 = 0.251`, `dx_0_9 = 0.100`) consistently widens `delta_lambda` (`11.37 -> 11.48 nm` on baseline; `12.03 nm` on scaled core) and improves `Q_retention` (`+0.0022`).
5. **18-Point Neighborhood Stability Verification on `best_ansatz.py`**:
   - **18/18 PASS** across `r0 ± 0.03 nm` (`1.584412` / `1.583764`), `a ± 0.03 nm` (`1.584141` / `1.584109`), `a ± 0.02 nm` (`1.584109` / `1.584210`), `dy_1_05 ± 0.3` (`1.583371` / `1.583541`), `dy_2_10 ± 0.3` (`1.583901` / `1.583766`), `dy_3_15 ± 0.4` (`1.583977` / `1.584350`), `dy_4_00 - 0.5` (`1.584518`), `dy_4_20 - 0.5` (`1.584254`), `dy_4_30 ± 0.5` (`1.584108` / `1.584267`), and `dx_2_20 ± 0.8` (`1.526091` / `1.564651`), with `min_dl = 11.913 nm` and `cm_drift/a <= 0.259` everywhere.
   - Note: An isolated `Q_robust` sensitivity (`cm_drift/a = 0.407 / 0.442`, `SCORE = 1.538 / 1.481` while `dl = 12.00–12.01 nm` remains intact) was observed at the exact `±0.035 nm` pitch step (`140.775` and `140.845 nm`) on `best_8` (`exp12`), whereas `±0.01`, `±0.02`, `±0.03`, and `±0.05 nm` were all smooth (`1.5835–1.5837`, `cm = 0.200–0.202`).

---

## Falsified Assumptions

1. **That Fixed `R_max = 2100.0 nm` Can Be Kept When Co-Scaling `(r0/a, a_nm)` Upward**:
   - **Falsified**: Increasing `a_nm` to `141.67–142.45 nm` at fixed `R_max = 2100.0 nm` drops `N` from `790` to `766` (`r/a=0.239`, `Q_rad=12,386`, `cm=0.542`, `SCORE=1.2067`) and `754` (`r/a=0.242`, `Q_rad=9,174`, `SCORE=1.1367`). Scaling `R_max` to stay centered inside the `N = 790` shell gap restores `Q_rad = 22,411` and `SCORE = 1.5669` at `r/a = 0.239`.
2. **That Higher `Q_lat` via `r0/a >= 0.242` or `dy_2_30 = 0` Automatically Improves `SCORE` Over `r0/a = 0.2357`**:
   - **Falsified**: Although `r0/a = 0.242–0.250` achieves `Q_lat = 27.4k–42.8k` (`Q_ideal` up to `12,517` when `dy_1,2` are reduced), `Q_retention` drops to `0.354–0.388` and `Gamma_GaN` softens (`0.801–0.798`), scoring `1.324–1.559` vs `1.584193` at `r0/a = 0.23574` (`Gamma_GaN = 0.8070`, `Q_retention = 0.4296`). Similarly, setting `dy_2_30 = 0` (`best_7a.py`) raised `Q_lat` to `18,086` (`Q0/Q1 = 19.63`) but capped `Q_rad = 22,474` and `Gamma_GaN = 0.8045` (`SCORE = 1.5595`).
3. **That Global Outer Radial/Boundary Chirps (`outer_dr_amp`, `chirp_amp`) or Pushing `n = 5` Inward Beyond `~2.5 nm` Safely Improve `Q_lat`**:
   - **Falsified**: Global radial shifts (`outer_dr_1400_±1..2`, `chirp_1200_±1.2..2.5`) either trigger peripheral-mode `delta_lambda` collapses (`0.35–0.80 nm`, `SCORE = 0.484–0.615`) or degrade `Q_retention` (`0.327–0.380`, `SCORE = 1.478–1.507`). Pushing row `n = 5` inward to `dy_5_15 = -4.0 nm` (`n5_15_in4`) or `-3.0 nm` (`n5_in_med`) collapses `delta_lambda` from `11.45 nm` to `0.65 nm` (`SCORE = 0.617–0.618`).
4. **That `best_10.py` (`SCORE = 1.585027`) Is an Interior Peak**:
   - **Falsified**: Increasing `r0` to `33.232 nm` placed `best_10.py` directly on the `delta_lambda` cliff (`r0 + 0.02 nm -> dl = 0.76 nm`, `a - 0.025 nm -> dl = 0.75 nm`, `dy_1_05 + 0.10 nm -> dl = 0.74 nm`). Pulling back to `r0 = 33.195 nm` (`best_ansatz.py`, `SCORE = 1.584193`) restores full `18/18` neighborhood stability (`min_dl = 11.913 nm`).

---

## Next Steps

1. **Phase 2 Promotion & Independent Audit**:
   - Benchmark `eat/candidates/Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (`c2v_scaled_n7_l3_v1`, `SCORE = 1.584193`) against any sibling Iteration 18 disorder-regularized / zero-detuning candidates, and verify `a ± 0.035 nm` `cm_drift` behavior and $\sigma = 5.0\text{ nm}$ / 3D FDTD performance before promoting to `eat/candidate/cavity_design.py`.
2. **Breaking the `Q_lat`–`Q_retention` Pareto Wall & Zero Detuning**:
   - Combine `best_ansatz.py`'s `r0/a = 0.2357` + `n = 5..7` outer transition matching with **explicit minimax disorder regularization** (targeting `Q_retention >= 0.45` and fixing `dx_2_20 ± 0.8 nm` sensitivity) and **joint `(a, r0, dy_1, dy_2_30)` optimization** around `comb_AB`/`best_7a` to eliminate the residual `2.512 nm` red detuning while holding `Gamma_GaN >= 0.806`.
