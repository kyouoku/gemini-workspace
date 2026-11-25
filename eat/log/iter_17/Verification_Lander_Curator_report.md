# Agent Report: Verification_Lander_Curator (Iteration 17)

Verification_Lander_Curator completed: audited Phase 1, fixed R_max=2100nm shell gap and cliff-buffered c2v_multi_hole_6ax_l3_v1, promoted to cavity_design.py with official SCORE=1.572325 (+6.95% over 1.470217, Q_ideal=9835.42, Q_rad=32939.43, Q_robust=4123.61, Gamma_GaN=0.8071 >= 0.80, 14/14 cliff-free), updated LEARNINGS.md and SYNTHESIS.md.

# EAT Iteration 17 Phase 2 Report — Verification_Lander_Curator (Evaluator v4)

## Hypothesis

1. **Independent Audit & Neighborhood Cliff Check**:
   Phase 1 produced two strong L3 breakthroughs under Evaluator v4 (`ng = 201`):
   - `Multi_Hole_C2v_Optimizer/best_ansatz.py` (`SCORE = 1.572275`) and its cliff-buffered sibling `best_ansatz_buffered.py` (`SCORE = 1.568716`).
   - `High_Q_Robust_Architect/best_ansatz.py` (`SCORE = 1.500888`, `Q_retention = 0.4719`, `dVm_rel = 0.0489`).
   However, inspection of `Multi_Hole_C2v_Optimizer/opt_history_polish.jsonl` showed that `best_ansatz.py` (`1.572275`) suffered discontinuous `delta_lambda_nm` collapses (`11.42 nm -> 0.56–0.78 nm`, `SCORE = 0.545–0.652`) under 9 out of 14 sub-nanometer parameter perturbations (`r0 + 0.008 nm`, `a - 0.015 nm`, `dy_4_00 - 0.5 nm`, `dy_4_20 - 0.5 nm`, `dy_4_30 ± 0.5 nm`, `dx_2_20 ± 0.8 nm`, `dx_2_10 - 0.8 nm`, `dx_1_35 - 1.0 nm`). We hypothesized that auditing `best_ansatz_buffered.py` and `High_Q_Robust_Architect/best_ansatz.py` across a broad 14–18 point perturbation neighborhood would distinguish genuine interior optima from knife-edge mode-crossing cliffs.
2. **Shell-Margin-Safe Cutoff & Principled Phase 2 Synthesis**:
   In `best_ansatz_buffered.py`, `R_max = 2096.0 nm` sat only `0.119 nm` above the outermost `N = 790` hole (`max_r = 2095.881 nm`), while the 791st hole begins at `2105.368 nm` (a `9.49 nm` radial shell gap). We hypothesized that:
   - Centering `R_max = 2100.0 nm` inside `[2095.88, 2105.37] nm` preserves the exact `N = 790` lattice while eliminating boundary hole-drop artifacts under `a + 0.03 nm` pitch shifts.
   - Synthesizing the 6th axial $\Gamma\text{–}K$ taper hole (`dx_0_7 = 0.42 nm`, `~0.003a`, from `High_Q_Robust_Architect`) onto `best_ansatz_buffered.py` and re-optimizing `(a, r0, dy_1_25, dy_2_00, dy_2_10, dy_3_15, dy_4_00..30)` with an explicit `delta_lambda >= 10.5 nm` cliff guard would surpass even `1.572275` while maintaining full 14-point neighborhood stability.

---

## Experiments

All experiments were performed inside `eat/candidates/Verification_Lander_Curator/` and queried strictly as a black box via `eat_ctl.py probe --candidate` (and `eat_ctl.py eval` after final promotion):

1. **Phase 1 Finalist Independent Probe & Fabrication Gate Audit (`audit_finalists.py`)**:
   - Independently probed `Multi_Hole_C2v_Optimizer/best_ansatz.py` (Call #1233), `Multi_Hole_C2v_Optimizer/best_ansatz_buffered.py` (Call #1234), `High_Q_Robust_Architect/best_ansatz.py` (Call #1235), and Iter 16 `eat/candidate/cavity_design.py` (Call #1236).
   - Verified determinism (`build_cavity()` twice), exact $C_{2v}$ symmetry, unique hole coordinates, uniform circular radius, $2r_0 \ge 60\text{ nm}$, $w_{\min} \ge 40\text{ nm}$, $R_{\max} \le 2500\text{ nm}$, $t \in [140, 160]\text{ nm}$, and $N \in [40, 900]$.
2. **Neighborhood Stability Audit (`audit_stability.py`, 18 probes)**:
   - Tested `Multi_Hole_C2v_Optimizer/best_ansatz_buffered.py` across 14 local perturbations (`r0 ± 0.03 nm`, `a ± 0.03 nm`, `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`, `dx_2_10 - 0.8`, `dx_2_20 ± 0.8`, `dy_2_00 + 0.8`, `dy_2_10 + 0.8`, `dx_0_2 + 0.8`) and `High_Q_Robust_Architect/best_ansatz.py` across 4 perturbations (`r0 ± 0.03 nm`, `a ± 0.03 nm`).
   - Computed the radial shell gap around `N = 790` (`check_shell_margin.py`) to diagnose the `buf_a+0.03` drop.
3. **Principled Phase 2 Synthesis & Cliff-Guarded Refinement (`synthesize_v2.py` 24 probes, `synthesize_v3.py` 27 probes, `synthesize_v4.py` 18 probes)**:
   - Tested `R_max = 2100.0 nm`, `dx_0_7 = 0.42–0.75 nm`, `n = 5` row shifts (`dy_5_05..25`), detuning alignment (`a = 139.96–140.12 nm`, `r0 = 32.605–32.65 nm`), and core/barrier refinements (`dy_1_25`, `dy_2_00`, `dy_2_10`, `dy_3_15`, `dy_4_00..30`).
   - Verified the final synthesized candidate `eat/candidates/Verification_Lander_Curator/best_ansatz.py` (`c2v_multi_hole_6ax_l3_v1`) across a full 14-point neighborhood audit (`r0 ± 0.03`, `a ± 0.03`, `dy_1_05 ± 0.3`, `dy_2_10 ± 0.3`, `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`, `dx_2_20 ± 0.8`) before promoting it to `eat/candidate/cavity_design.py` and verifying with `eat_ctl.py eval`.

---

## Results

### Independent Audit & Promoted Champion Comparison (Evaluator v4, `ng = 201`)

| Candidate | Path / Call | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`N`) | Neighborhood Stability |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Iter 16 Champion | `cavity_design.py` (ref) | `1.470217` | `7829.2` (`13935.6` / `17867.0`) | `3615.6` (`0.4618`) | `1.9496` | `0.0507` | `0.2086` | `12.807` (`9.651`) | `440.538` (`0.538`) | `0.7993` | `51.500` (`790`) | Stable (below `0.80` Γ gate) |
| `HighQ_Robust_best` | `High_Q_Robust_Architect/best_ansatz.py` (#1235) | `1.500888` | `7495.4` (`13660.8` / `16607.5`) | `3537.3` (**`0.4719`**) | `2.0678` | **`0.0489`** | **`0.1952`** | `12.371` (`10.524`) | `441.228` (`1.228`) | `0.8001` | `50.475` (`790`) | **4/4** (`1.5006–1.5012`) |
| `MultiHole_buffered` | `Multi_Hole_C2v_Optimizer/best_ansatz_buffered.py` (#1234) | `1.568716` | `9762.5` (`33612.9` / `13758.4`) | `4093.5` (`0.4193`) | `2.0188` | `0.0603` | `0.2036` | `17.084` (`11.259`) | `441.516` (`1.516`) | `0.8071` | `49.206` (`790`) | **14/14** (`dl >= 11.18`, `a+0.03` shell drop `1.488`) |
| `MultiHole_best` | `Multi_Hole_C2v_Optimizer/best_ansatz.py` (#1233) | `1.572275` | `9399.0` (`32247.5` / `13265.3`) | `4051.2` (`0.4310`) | `2.0265` | `0.0594` | **`0.1911`** | `16.593` (**`11.419`**) | `441.303` (`1.303`) | **`0.8072`** | `49.089` (`790`) | **5/14** (9/14 crash to `0.545–0.652`, `dl~0.6 nm`) |
| **Promoted Iter 17 Champion (`c2v_multi_hole_6ax_l3_v1`)** | **`eat/candidates/Verification_Lander_Curator/best_ansatz.py`** (#1324) & **`eat/candidate/cavity_design.py`** (`eval`) | **`1.572325`** | **`9835.4`** (`32939.4` / `14022.4`) | **`4123.6`** (`0.4193`) | `2.0151` | `0.0574` | `0.1984` | **`17.356`** (`11.373`) | `441.496` (`1.496`) | **`0.8071`** | `49.120` (`790`) | **14/14** (`dl >= 11.25`, 12/14 in `1.5718–1.5727`, min `1.5224`) |

### Key Verified Findings
1. **Official Promotion Verified (`eat_ctl.py eval`)**:
   - `eat/candidate/cavity_design.py` achieves **`SCORE = 1.572325`** (`+6.95%` / `+0.102108` over Iter 16 champion `1.470217`), strictly beating every Phase 1 candidate including the unbuffered `1.572275` peak, while passing every hard fabrication gate (`det=True`, exact $C_{2v}$, `N = 790`, `t = 160.0 nm`, `2*r0 = 65.300 nm >= 60.0 nm`, `w_min = 49.120 nm >= 40.0 nm`, `max_r = 2096.746 nm <= 2500.0 nm`, `in_domain`, `ood_distance = 0.0`).
2. **6-Hole Axial Synthesis & Shell-Gap Centering**:
   - Adding `dx_0_7 = 0.42 nm` (`0.003a`) to `best_ansatz_buffered.py` improved `SCORE` (`1.568716 -> 1.569661`), `Q_robust` (`4093.5 -> 4099.8`), `Q_retention` (`0.4193 -> 0.4202`), and `cm_drift/a` (`0.2036 -> 0.1998`).
   - Moving `R_max` from `2096.0 nm` (`0.119 nm` margin) to `2100.0 nm` (centered in the `[2096.6, 2106.1] nm` shell gap at `a = 140.12, r0 = 32.65`) eliminated the `a + 0.03 nm` hole-drop artifact (`1.488266 -> 1.572326`).
3. **14-Point Cliff-Immunity Verification on Promoted Champion**:
   - `r0 ± 0.03 nm`: `1.572479` / `1.571998` (`dl = 11.406` / `11.339 nm`)
   - `a ± 0.03 nm`: `1.572326` / `1.572312` (`dl = 11.368` / `11.378 nm`)
   - `dy_1_05 ± 0.3 nm`: `1.572009` / `1.571848` (`dl = 11.254` / `11.499 nm`)
   - `dy_2_10 ± 0.3 nm`: `1.572246` / `1.571900` (`dl = 11.358` / `11.385 nm`)
   - `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`: `1.572676`, `1.572346`, `1.572233`, `1.572360` (`dl = 11.371–11.386 nm`)
   - `dx_2_20 ± 0.8 nm`: `1.522404` / `1.552123` (`dl = 11.471` / `11.290 nm`)

---

## Falsified Assumptions

1. **That `Multi_Hole_C2v_Optimizer/best_ansatz.py` (`SCORE = 1.572275`) Is Safe to Promote Directly**:
   - **Falsified**: Auditing `opt_history_polish.jsonl` confirmed that `9/14` sub-nanometer perturbations around `best_ansatz.py` (`r0 + 0.008 nm`, `a - 0.015 nm`, `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`, `dx_2_10 - 0.8`, `dx_2_20 ± 0.8`, `dx_1_35 - 1.0`) collapse `delta_lambda_nm` from `11.42 nm` to `0.558–0.777 nm` (`SCORE = 0.545–0.652`). Promoting the unbuffered peak would expose the champion to severe fabrication cliff fragility.
2. **That `buf_a+0.03` (`SCORE = 1.488266`) on `best_ansatz_buffered.py` Was a Bandgap/Mode-Crossing Cliff**:
   - **Falsified**: `check_shell_margin.py` proved that at `a = 140.066, r0 = 32.58`, `r[789] = 2095.881 nm` while `R_max = 2096.0 nm`, so `+0.03 nm` in `a` pushed outer holes past `2096.0 nm` and deleted them from the `N = 790` shell. Setting `R_max = 2100.0 nm` restored full pitch stability (`1.572326` at `a + 0.03`, `1.572312` at `a - 0.03`).
3. **That Pushing Toward Zero Detuning (`a = 140.00 -> 139.96 nm`) on the Widened $C_{2v}$ Core Preserves Single-Mode FSR**:
   - **Falsified**: In `synthesize_v2.py`, stepping `a = 140.066 -> 140.00` (`lambda0 = 441.128 nm`) and `139.96` (`lambda0 = 440.978 nm`) on the widened `C2v` core immediately triggered the secondary-mode crossing (`delta_lambda = 0.673` / `0.669 nm`, `SCORE = 0.625` / `0.624`), confirming that `lambda0 ~ 441.4–441.6 nm` is required to keep `delta_lambda >= 11 nm` unless `dy_1` is co-reduced.

---

## Next Steps

1. **Close the Remaining `Q_lat` & `Q_robust` Gap (`Q_ideal: 9.8k -> 50k`, `Q_robust: 4.1k -> 15k`)**:
   - In `c2v_multi_hole_6ax_l3_v1`, `Q_rad = 32,939.4` is now `2.35x` larger than `Q_lat = 14,022.4`. Because `Q_ideal` (`9,835.4`) and `Q_robust` (`4,123.6`, `Q_ret = 0.4193`) are bottlenecked by lateral leakage (`Q_lat`) and `n = 2` longitudinal sensitivity (`dx_2_20 ± 0.8` drops `Q_ret` to `0.3825`), Iteration 18 should target **outer-shell $C_{2v}$ Bragg impedance matching ($|n| \ge 5$ or $|m| \ge 7$)** and **disorder-regularized multi-hole optimization** (explicitly optimizing worst-case `Q_robust` and `Q_retention >= 0.45` across `dx_2_20`, `dy_2_10` perturbations).
2. **Co-Optimized Zero-Detuning Branch (`lambda0 -> 440.00 nm`)**:
   - Simultaneously co-optimize `(a, r0)` with `dy_1_05, dy_1_15` (moderate `dy_1` reduction blue-shifts the cavity without pulling the secondary edge mode into `440 nm`) to recover the residual `1.496 nm` detuning penalty while keeping `delta_lambda >= 10 nm`.
3. **Full-Wave 3D FDTD (Meep) & $\sigma = 5\text{ nm}$ Verification**:
   - Benchmark `eat/candidate/cavity_design.py` (`c2v_multi_hole_6ax_l3_v1`), `High_Q_Robust_Architect/best_ansatz.py` (`windowed_exp_bloch_l3_v1`), and the orthogonal `Envelope_Topology_Architect/best_ansatz.py` (`sech_soliton_phase_slip_x_v1`) under full-wave 3D FDTD and $\sigma = 5.0\text{ nm}$ Monte Carlo disorder.
