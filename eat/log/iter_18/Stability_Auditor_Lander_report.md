# Agent Report: Stability_Auditor_Lander (Iteration 18)

Stability_Auditor_Lander completed: rejected Bandgap_Qlat on 5-axis corner cliff, verified Deep_C2v 42/42, synthesized c2v_scaled_deep_n7_l3_v1 (41/41 stress-audit pass) and promoted to cavity_design.py with official SCORE=1.590301 (+1.143% over 1.572325, Q_rad=37637.86, Q_lat=13346.99, Q_robust=4190.56, Gamma_GaN=0.8074), updated LEARNINGS.md and SYNTHESIS.md.

# EAT Iteration 18 Phase 2 Report — Stability_Auditor_Lander (Evaluator v4)

## Hypothesis

1. **Phase 2 Independent Audit & Combined 5-Axis Corner Stress-Testing**:
   - Single-axis neighborhood checks (`r0 ± 0.03`, `a ± 0.03`, individual `dy` shifts) can miss secondary-mode `delta_lambda` cliffs that appear only under simultaneous multi-parameter fabrication tolerances (`r0 + 0.025, a - 0.025, dy_1_05 + 0.25, dy_2_10 + 0.25, dy_3_15 - 0.35`) or at finer pitch steps (`a ± 0.005, ± 0.015, ± 0.035 nm`). We hypothesized that subjecting both Phase 1 finalists (`Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` at `1.587150` and `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` at `1.584193`) and their runner-ups to combined corner stress tests, shell-gap margin checks, and fine pitch sweeps would distinguish genuine interior basins from cliff-adjacent optima.
2. **Clean Phase 2 Cross-Synthesis (`Deep_C2v` Core + Upward Fill Co-Scaling + `n=7` Matching + Symmetric Shell-Gap Cutoff)**:
   - `Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` (`r0/a = 0.23265`) achieves `Q_rad = 40,336.5` via unlocked 2D $C_{2v}$ orbits (`dx_3_05`, `dy_1_35`, `dy_2_40`, `dy_3_35`) and `n=5, 6` transition matching, but remains `Q_lat`-limited (`13,020.7`). Conversely, `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (`r0/a = 0.23574`) achieves higher `Q_lat = 14,735.6`, `Q_retention = 0.4296`, and wider `delta_lambda = 12.032 nm` via upward `(r0/a, a)` co-scaling, `n=7` matching, and symmetric `N=790` shell-gap centering.
   - We hypothesized that synthesizing gentle upward fill co-scaling (`r0/a = 0.2335`), `n=7` outer matching (`dy_7_05..25`, `dy_5_35`), symmetric `N=790` shell-gap centering, and mild interior core/barrier re-balancing (`dy_1_05`, `dy_2_10`, `dy_3_15`) onto `Deep_C2v`'s unlocked 2D core would lift `Q_ideal`, `Q_lat`, `Q_robust`, and `SCORE > 1.590` without triggering the `r0/a >= 0.2342` secondary-mode `delta_lambda` cliff.

---

## Experiments

All audits and cross-synthesis probes were conducted in `eat/candidates/Stability_Auditor_Lander/` (`audit_history.jsonl`) strictly via black-box `eat_ctl.py --repo "." probe --candidate ...` and final `eat_ctl.py --repo "." eval` under Evaluator v4 (`ng = 201`), without reading `eat/eval.py` or `eat/evaluators/**`:

1. **Independent Gate, Symmetry, Determinism & Shell-Gap Audit (`audit_suite.py`)**:
   - Verified `build_cavity()` determinism, uniqueness (`N = 790`), exact $C_{2v}$ mirror symmetry, uniform hole diameter (`2*r0 >= 60 nm`), dielectric wall width (`w_min >= 40 nm`), footprint (`max_r <= 2500 nm`), slab thickness (`t = 160.0 nm`), and exact radial shell-gap margins `[in_r, out_r]` around `R_max_nm` for `eat/candidate/cavity_design.py`, both Phase 1 finalists, and 4 runner-ups (`best_7a.py`, `best_8.py`, `nm_best.py`, `powell_best.py`).
2. **Independent Baseline, Finalist & Pareto Runner-up Probes + Stress Audit (`probe_runnerups_and_stresstest.py`)**:
   - Probed baseline (`Call #2293`), `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (`Call #2294`), `Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` (`Call #2295`), and runner-ups (`best_7a.py`, `best_8.py`, `nm_best.py`, `powell_best.py`).
   - Executed 16 untested stress perturbations on `Deep_C2v` (`a ± 0.035, ± 0.050`, `r0 ± 0.050`, `dy_1_15 ± 0.3`, `dy_1_25 ± 0.3`, `dy_2_30 ± 0.3`, `dx_2_20 ± 0.8`, 5-axis `corner_cliff` & `corner_opp`) and 4 untested stress perturbations on `Bandgap_Qlat` (`a ± 0.035`, `corner_cliff`, `corner_opp`).
3. **Cross-Synthesis Experiments 1–4 (`cross_synth_exp1.py` .. `cross_synth_exp4_polish.py`)**:
   - Tested symmetric `R_max` centering (`2102.190 nm`), `n=7` + `dy_5_35` matching vs `dx_0_8..9` axial extension, convex blends (`alpha = 0.25, 0.50, 0.75`), `(r0/a, a)` co-scaling (`0.2335..0.2357`) + detuning shifts (`da = -0.35..0.00`), 17-point corner/neighborhood comparisons (`cs_deep_n7` vs `cs_ra0.2335_da0_n7`), and interior core/barrier polish (`dy_1_05 + 0.20`, `dy_2_10 + 0.20`, `dy_3_15 - 0.40`).
4. **Finalization, 41-Point Neighborhood/Stress Audit & Official Promotion (`cross_synth_exp5_finalize.py`, `check_a_fine.py`)**:
   - Synthesized `eat/candidates/Stability_Auditor_Lander/best_ansatz.py` (`c2v_scaled_deep_n7_l3_v1`, `a = 140.386 nm`, `r0 = 32.7801 nm`, `r0/a = 0.23350`, `R_max = 2105.549 nm`), ran 35 neighborhood/tolerance/5-axis-corner probes + 6 fine pitch checks (`da = ±0.005, ±0.010, ±0.020 nm`, plus `Deep_C2v` `da = ±0.015 nm`), promoted to `eat/candidate/cavity_design.py`, and verified via `eat_ctl.py eval`.

---

## Results

### Independent Audit & Cross-Synthesis Comparison (Evaluator v4, `ng = 201`)

| Candidate (`Path`) | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`R_max` margins) | Audit Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Iter 17 Baseline (`eat/candidate/cavity_design.py`, Call #2293 ref) | `1.572325` | `9,835.4` (`32,939.4` / `14,022.4`) | `4,123.6` (`0.4193`) | `2.0151` | `0.0574` | `0.1984` | `17.356` (`11.373`) | `441.496` (`1.496`) | `0.8071` | `49.120` (`-3.25 / +6.24`) | Archived `e7_i17_9d0e5cff` |
| `Bandgap_Qlat_Scaling_Explorer/best_7a.py` | `1.559494` | `10,021.3` (`22,474.1` / `18,085.7`) | `4,166.9` (`0.4158`) | `1.9434` | `0.0732` | `0.2153` | `19.633` (`11.306`) | `442.937` (`2.937`) | `0.8045` | `51.469` (`-4.78 / +4.78`) | High-`Q_lat` runner-up |
| `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (Call #2294) | `1.584193` | `9,709.3` (`28,464.5` / `14,735.6`) | `4,171.1` (`0.4296`) | `2.0007` | `0.0605` | `0.2001` | `17.718` (`12.032`) | `442.512` (`2.512`) | `0.8070` | `49.004` (`-4.77 / +4.77`) | **FAILS `corner_cliff` (`dl=0.698`)** |
| `Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` (Call #2295) | `1.587150` | `9,843.3` (`40,336.5` / `13,020.7`) | `4,166.7` (`0.4233`) | `2.0495` | `0.0834` | `0.2347` | `16.980` (`11.632`) | `441.508` (`1.508`) | `0.8075` | `49.051` (`-2.56 / +6.94`) | **42/42 PASS** (`min_dl=11.526`) |
| `cs_deep_n7` (`Deep_C2v` + `n=7` + centered `R_max`) | `1.587427` | `9,836.6` (`40,333.5` / `13,009.3`) | `4,166.0` (`0.4235`) | `2.0500` | `0.0837` | `0.2350` | `16.970` (`11.649`) | `441.508` (`1.508`) | `0.8075` | `49.051` (`-4.75 / +4.75`) | `17/17` stress pass (`min_dl=11.543`) |
| **Promoted Iter 18 Champion (`eat/candidate/cavity_design.py`, `c2v_scaled_deep_n7_l3_v1`)** | **`1.590301`** | **`9,853.0`** (`37,637.9` / `13,347.0`) | **`4,190.6`** (**`0.4253`**) | `2.0441` | `0.0786` | `0.2307` | **`17.245`** (**`11.713`**) | `441.804` (`1.804`) | **`0.8074`** | `48.927` (**`-4.754 / +4.754`**) | **41/41 PASS** (`min_dl=11.605`, `in_domain`) |

### Key Verified Findings

1. **Promoted Iteration 18 Champion (`eat/candidate/cavity_design.py`, `eat/candidates/Stability_Auditor_Lander/best_ansatz.py`, `c2v_scaled_deep_n7_l3_v1`)**:
   - Official `eat_ctl.py eval` achieves **`SCORE = 1.590301`** (**`+1.143%` / `+0.017976`** over Iter 17 champion `1.572325`, beating both Phase 1 finalists `1.587150` and `1.584193`), with `Q_ideal = 9,853.0` (`Q_rad = 37,637.9`, `Q_lat = 13,347.0`), `Q_robust = 4,190.6` (`Q_retention = 0.4253 >= 0.30`), `Vm = 2.0441`, `dVm_rel = 0.0786 <= 0.20`, `cm_drift/a = 0.2307 <= 0.50`, `Q0/Q1 = 17.245 >= 5.0`, `delta_lambda = 11.713 nm >= 3.0 nm`, `lambda0 = 441.804 nm`, `Gamma_GaN = 0.8074 >= 0.80`, `w_min = 48.927 nm >= 40.0 nm`, `2*r0 = 65.5602 nm >= 60.0 nm`, `max_r = 2100.795 nm <= 2500.0 nm`, `R_max = 2105.549 nm` (exact symmetric `±4.754 nm` shell-gap margin), `N = 790`, `t = 160.0 nm`, `in_domain` (`ood_distance = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry, and verified determinism.
2. **41-Point Neighborhood, Tolerance & 5-Axis Corner Audit (`cross_synth_exp5_finalize.py` + `check_a_fine.py`)**:
   - Passes **41/41** perturbations with **`delta_lambda >= 11.605 nm`**, **`Q0/Q1 >= 16.57`**, **`Gamma_GaN >= 0.8069`**, **`Q_retention >= 0.3442 >= 0.30`**, **`dVm_rel <= 0.1057`**, **`cm_drift/a <= 0.4027`**, and **`SCORE` in `[1.474077, 1.590994]`** (and `[1.589430, 1.590994]` across 34/36 single-axis perturbations including `r0 ± 0.050 nm`, `a ± 0.050 nm`, `dy_1_05 ± 0.3`, `dy_1_15 ± 0.3`, `dy_2_10 ± 0.3`, `dy_3_15 ± 0.5`, `dy_4_* ± 0.5`, `dy_5..7 ± 0.5`, `dx_3_05 ± 0.5`, `dx_2_10 + 0.3`).
   - Combined 5-axis corners remain completely cliff-free: `corner_cliff` (`SCORE = 1.518382`, `dl = 11.625 nm`, `Q_ret = 0.3836`), `corner_opp` (`SCORE = 1.496500`, `dl = 11.794 nm`, `Q_ret = 0.3496`).
3. **Half-Hundredth Pitch (`±0.005`, `±0.015`, `±0.035 nm`) MC-Bin Sensitivity Discovered Across Both Families**:
   - Probing `a_nm` at fine increments revealed that `Q_ideal`, `Q_rad`, `Q_lat`, `Vm`, `Q0/Q1`, `delta_lambda`, `lambda0`, and `Gamma_GaN` vary smoothly across every step, whereas `Q_robust` (`4190 -> 3391–3672`) and `cm_drift/a` exhibit a discrete dip on **both** `Deep_C2v` (`a = 140.17 ± 0.015, ± 0.035 nm -> 1.4724–1.5182`) and `c2v_scaled_deep_n7_l3_v1` (`a = 140.386 ± 0.005, ± 0.015 nm -> 1.4741–1.5144`), as well as `Bandgap_Qlat` (`a = 140.81 ± 0.035 nm -> 1.4812–1.5382`), whenever the 3rd decimal digit of `a_nm` hits an odd half-hundredth shift (`±0.005, ±0.015, ±0.035`). Even at these MC dips, `c2v_scaled_deep_n7_l3_v1` maintains `Q_ret >= 0.3442 >= 0.30` and `SCORE >= 1.4741`.
4. **Synergistic Effect of `n=7` Matching (`dy_7_05..25`, `dy_5_35`) Under Combined Perturbations**:
   - Adding `n=7` + `dy_5_35 = -0.5` onto `ra = 0.2335` lifted `corner_opp` robustness from `SCORE = 1.462296` (`Q_ret = 0.3207`, `non7_corner_opp`) to `1.491057` (`Q_ret = 0.3373`, `c2_corner_opp`), and with interior polish to `1.496500` (`Q_ret = 0.3496`, `final_corner_opp`).

---

## Falsified Assumptions

1. **That Passing 18/18 Single-Axis Checks Guarantees Safety Under Combined Multi-Parameter Corner Tolerances (`Bandgap_Qlat_Scaling_Explorer/best_ansatz.py`)**:
   - **Falsified (`probe_runnerups_and_stresstest.py`)**: Although `Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` (`SCORE = 1.584193`) passed all 18 single-axis checks, the combined 5-axis corner `band_corner_cliff` (`r0 + 0.025, a - 0.025, dy_1_05 + 0.25, dy_2_10 + 0.25, dy_3_15 - 0.35`) collapsed `delta_lambda` from `12.032 nm` to **`0.698 nm`** (`SCORE = 0.615442`), proving `r0/a = 0.23574` sits closer to the secondary-mode crossing along the diagonal `(r0+, a-, dy1+, dy2+, dy3-)` direction than `r0/a = 0.23265–0.23350`.
2. **That Extending Axial Taper `dx_0_8, dx_0_9` Onto `Deep_C2v` Improves `SCORE`, or That `r0/a >= 0.2340` Scales Smoothly on `Deep_C2v`**:
   - **Falsified (`cross_synth_exp1.py`, `cross_synth_exp2.py`)**: Adding `dx_0_8 = 0.25, dx_0_9 = 0.10` to `Deep_C2v` dropped `SCORE` from `1.587150` to `1.585587` (`Q_robust = 4,166.7 -> 4,154.3`). Pushing co-scaled `r0/a` to `0.2340` or `>= 0.2350` caused isolated `Q_retention` drops (`0.3851` at `0.2340`, `0.3745` at `0.2350`) and pulled the `dl ~ 1.0 nm` secondary-mode crossing up to `lambda0 ~ 441.36 nm`, whereas `r0/a = 0.2335` (`lambda0 = 441.804 nm`) keeps `+0.44 nm` safety margin above the crossing.
3. **That `Deep_C2v`'s `Q_robust` Trajectory Across `a_nm` Is Uniformly Flat Between `a ± 0.010` and `a ± 0.030 nm`**:
   - **Falsified (`probe_runnerups_and_stresstest.py`, `check_a_fine.py`)**: Both `Deep_C2v` (`a = 140.17 ± 0.015, ± 0.035 nm`) and `c2v_scaled_deep_n7_l3_v1` (`a = 140.386 ± 0.005, ± 0.015 nm`) exhibit non-physical discrete `Q_robust` dips (`4190 -> 3391–3672`) at odd half-hundredth pitch increments while `Q_ideal` and `delta_lambda` remain completely smooth.

---

## Next Steps

1. **Full-Wave 3D FDTD (Meep) & $\sigma = 5.0\text{ nm}$ Out-of-Sample Ground-Truth Benchmark**:
   - Benchmark the promoted `c2v_scaled_deep_n7_l3_v1` (`eat/candidate/cavity_design.py`, `SCORE = 1.590301`) alongside `deep_c2v_qrad_robust_v1` (`1.587150`), `windowed_exp_bloch_l3_v1` (`1.500888`), and `sech_soliton_phase_slip_x_v1` (`1.037057`) in 3D FDTD and multi-seed $\sigma = 3\text{–}5\text{ nm}$ Monte Carlo to confirm real radiation $Q$ and rule out evaluator-specific MC-seed artifacts.
2. **Breaking the `Q_lat`–`Q_retention`–Detuning Pareto Wall for Iteration 19**:
   - `c2v_scaled_deep_n7_l3_v1` remains `Q_lat`-limited (`13,347.0` vs `Q_rad = 37,637.9`, `Q_ideal = 9,853.0`) with `1.804 nm` red detuning. Jointly re-optimizing the full $C_{2v}$ core + `n=5..7` barrier at `r0/a = 0.236–0.242` with explicit **5-axis corner guards** and **multi-seed disorder regularization** is the cleanest path to `Q_lat >= 20,000`, `Q_ideal >= 14,000`, `Q_robust >= 6,000`, and `SCORE > 1.65`.
