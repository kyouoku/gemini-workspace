# Agent Report: Deep_C2v_Qrad_Robust_Optimizer (Iteration 18)

Deep_C2v_Qrad_Robust_Optimizer completed: deep_c2v_qrad_robust_v1 reached SCORE=1.587150 (+0.014825 over 1.572325), Q_rad=40336.465 (+22.46%), Q_ideal=9843.271, Q_robust=4166.669 (retention=0.4233), Gamma_GaN=0.8075, 26/26 neighborhood cliff-free.

# EAT Iteration 18 Report — Deep_C2v_Qrad_Robust_Optimizer (Evaluator v4)

## Hypothesis

1. **Unlocking Frozen 2D $C_{2v}$ Orbits & Transition Shells (`n=5, 6`)**:
   In the Iteration 17 champion (`eat/candidate/cavity_design.py`, `SCORE = 1.572325`), many $C_{2v}$-unique degrees of freedom remained frozen at `0.0`—including tangential horizontal displacements (`dx_1_15`, `dx_1_35`, `dx_2_20`, `dx_2_30`, `dx_3_05..25`, `dx_4_10..30`), outer horizontal orbits along rows `n = 1..4` (`1_45`, `2_40`, `3_35`, `4_40`), transition rows `n = 5, 6`, and the axial tail (`dx_0_8..10`). We hypothesized that activating these orbits together with correlated multi-hole reshaping could further cancel light-cone radiation (`Q_rad > 38k`), recover `Q_lat`, and lift `Q_robust` and `SCORE`.
2. **Correlated Multi-Hole Search (Powell + Nelder-Mead) vs. Axis-Aligned Hooke-Jeeves**:
   Because `Q_ideal` (`Q_rad`, `Q_lat`), `Q_retention`, `delta_lambda_nm`, and `detuning_nm` exhibit strong off-axis trade-offs across inner rows (`n=0..2`) and barrier rows (`n=3..6`), we hypothesized that Powell conjugate-direction search followed by cliff-guarded Nelder-Mead simplex optimization on coupled 10D–15D subspaces would discover multi-hole directions inaccessible to single-coordinate sweeps.
3. **Interior Cliff-Buffering & Zero-Step Continuity Auditing**:
   We hypothesized that validating top candidates across both dense parameter perturbations (`±0.005..0.030 nm` in `a, r0`, `±0.3–0.5 nm` in shifts) and `±0.05 nm` zero-threshold checks would separate genuine physical Maxwell improvements from secondary-mode `delta_lambda` cliffs and `0.0`-threshold Monte Carlo discontinuities.

---

## Experiments

All experiments were conducted inside `eat/candidates/Deep_C2v_Qrad_Robust_Optimizer/` and evaluated strictly as a black box via `eat_ctl.py --repo "." probe --candidate ...` under Evaluator v4 (`ng = 201`), after verifying deterministic execution, exact $C_{2v}$ symmetry, and hard fabrication gates (`common.py`):

1. **Phase 1 — 54-Probe Frozen-DOF Sensitivity Screen (`phase1_screen.py`)**:
   Screened `±0.6` to `±2.0 nm` perturbations across 27 previously frozen coordinates (`dx_1_15`, `dx_1_35`, `dx_2_20`, `dx_2_30`, `dx_3_05..25`, `dx_4_10..30`, `dy_1_35`, `dx/dy_1_45`, `dx/dy_2_40`, `dx/dy_3_35`, `dy_4_40`, `dx_0_8..9`, `dy_5_05..25`, `dx_5_15`, `dy_6_00..20`).
2. **Phase 2A/2B/3A/3B — Diagnostics on Axial Tail, Zero-Step Continuity, Zero-Detuning Ridge, & Outer Shells (`phase2_diag.py`, `phase2b_detune_outer.py`, `phase3a_highq_subspace.py`, `phase3b_step_check.py`)**:
   - Tested `±0.05 nm` zero-threshold continuity on `dx_0_10`, `dx_0_11`, `dx_3_15`, `dx_2_20`, `dx_4_20`.
   - Explored `n = 5..10` outer-row perturbations (`p2_outer_n58_*`, `p2b_xtail_n12_*`, `p2b_ytail_n710_*`) and decoupled `(dy_1, dy_2)` core relaxation vs `(a, r0, dy_3, dy_4)` detuning (`p2b_det_rel_*`, `p3a_*`).
3. **Optimizer 1 — Correlated 15D Powell Conjugate-Direction Search (`opt_powell_c2v.py` -> `powell_best.py`)**:
   Ran 2 cycles of Powell line search with quadratic interpolation/extension and conjugate direction updates on a 15D coupled subspace (`dx_3_05`, `dy_2_40`, `dy_1_35`, `dx_1_35`, `dy_3_35`, grouped `dy_5_*`, grouped `dy_6_*`, `dy_1_05..15`, `dy_2_10..20`, `dy_3_15`, `dy_4_10`, `a_nm`, `r0_nm`), keeping `dx_0_8..11 = 0.0` to avoid zero-step artifacts and guarding `delta_lambda_nm >= 9.5 nm`.
4. **Optimizer 2 & 3 — Two-Stage Cliff-Guarded 10D Nelder-Mead Simplex (`opt_nm_deep.py` -> `nm_best.py`, `opt_nm_stage2.py` -> `nm2_best.py`)**:
   - Stage 1 (`opt_nm_deep.py`, 66 probes): 10D Nelder-Mead on `(dx_0_2..4, dx_1_05, dx_1_25, dx_2_10, dy_1_05, dy_2_10, dy_3_15, dy_4_10)` from cliff-buffered `powell_best.py` (`a=140.16, r0=32.62`).
   - Stage 2 (`opt_nm_stage2.py`, 66 probes): Complementary 10D Nelder-Mead on `(dy_1_15, dy_1_25, dy_1_35, dx_1_35, dy_2_00, dy_2_20, dy_2_30, dy_2_40, dy_4_00, dy_5_group)` from `nm_best.py`.
5. **Phase 5 & 6 — Cliff Audit, Interior Buffering, & 26-Point Verification (`phase5a_audit.py`, `phase5b_cliff_buffer.py`, `phase6_full_audit.py`)**:
   - Audited `nm2_best.py` across 18 perturbations (`phase5a_audit.py`), identifying proximity to a secondary-mode `dl` cliff (`7/18` pass).
   - Buffered along the interior cliff-away vector with explicit 4-corner combined worst-case verification and local polish (`phase5b_cliff_buffer.py`) to produce `eat/candidates/Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` (`deep_c2v_qrad_robust_v1`), then verified all fabrication gates and **26/26** dense neighborhood perturbations (`phase6_full_audit.py`) plus direct official probe (Call #2292).

---

## Results

### Optimization Progression & Champion Comparison (Evaluator v4, `ng = 201`)

| Candidate | Path / Tag | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`N`) | Neighborhood Stability |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Iter 17 Champion | `eat/candidate/cavity_design.py` (ref) | `1.572325` | `9835.4` (`32939.4` / `14022.4`) | `4123.6` (`0.4193`) | `2.0151` | `0.0574` | `0.1984` | `17.356` (`11.373`) | `441.496` (`1.496`) | `0.8071` | `49.120` (`790`) | `14/14` (ref; `dx_2_20±0.8` drops `ret` to `0.383`) |
| High-`Q_lat` Zero-Detune | `p2b_det_rel_dy2` | `0.868573` | **`13177.6`** (`34130.2` / **`21465.4`**) | **`4442.6`** (`0.3371`) | — | — | — | — (`1.61`) | **`440.062`** (`0.062`) | `0.8040` | `49.10` (`790`) | `dl = 1.61 nm` (< `3.0` gate) |
| High-`Q_lat` Single-Mode | `p3a_r32.55_a140.2_s1.0` | `1.543161` | **`13123.2`** (`34021.9` / **`21363.8`**) | **`4444.5`** (`0.3387`) | — | — | — | — (`11.76`) | `441.202` (`1.202`) | `0.8042` | `49.40` (`790`) | Trade-off: lower `Q_ret = 0.3387` reduces `SCORE` |
| Powell 15D Best | `powell_best.py` (`pw_c2_d13_ext`) | `1.580965` | `9739.8` (`35929.3` / `13362.0`) | `4151.7` (`0.4263`) | `2.0351` | `0.0815` | `0.2161` | `17.046` (`11.276`) | `441.383` (`1.383`) | `0.8074` | `49.120` (`790`) | Near `a-0.022` / `r0+0.0165` cliff |
| NM Stage 1 Best | `nm_best.py` (`nm_s37_ref`) | `1.586745` | `9998.6` (`37252.9` / `13666.7`) | `4200.1` (`0.4201`) | `2.0335` | `0.0904` | `0.2380` | `17.362` (`11.693`) | `441.496` (`1.496`) | `0.8078` | `49.021` (`790`) | Buffered to `a=140.16, r0=32.62` |
| NM Stage 2 Peak | `nm2_best.py` (`nm2_s36_ref`) | `1.589523` | `9603.6` (`38467.3` / `12798.9`) | `4140.7` (`0.4312`) | `2.0523` | `0.0845` | `0.2354` | `16.743` (`11.678`) | `441.462` (`1.462`) | `0.8080` | `49.021` (`790`) | **7/18** (`11/18` hit `dl~0.83–0.90 nm` cliff) |
| **Verified Interior Champion (`deep_c2v_qrad_robust_v1`)** | **`eat/candidates/Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py`** (**Call #2292**) | **`1.587150`** | **`9843.3`** (**`40336.5`** / `13020.7`) | **`4166.7`** (**`0.4233`**) | `2.0495` | `0.0834` | `0.2347` | `16.980` (**`11.632`**) | `441.508` (`1.508`) | **`0.8075`** | `49.051` (`790`) | **26/26 PASS** (`[1.586316, 1.587709]`, `dl >= 11.526 nm`) |

### Key Verified Findings
1. **Substantial `Q_rad` (+22.5%) and `SCORE` (+0.014825) Gains via Unlocked 2D $C_{2v}$ & `n=5, 6` Transition Shells**:
   - Activating frozen orbits `dx_3_05 = 1.20 nm`, `dy_1_35 = 0.699 nm`, `dy_2_40 = 2.233 nm`, `dy_3_35 = -1.20 nm`, and inward transition shells `dy_5 = (-2.481, -2.481, -1.742) nm`, `dy_6 = (-1.20, -1.20, -0.84) nm` alongside correlated core/barrier reshaping (`dy_1 = (7.108, 6.569, 8.012)`, `dy_2 = (5.692, 4.854, 4.844, 5.649)`, `dy_3_15 = -10.600`, `dy_4 = (-2.516, -5.059, -3.900, +0.300)`, `dx_0_2..7 = (41.886, 15.987, 9.911, 8.170, 0.700, 0.420)`) raises **`Q_rad` from `32,939.4` to `40,336.5`** (`+22.46%`), **`Q_robust` from `4,123.6` to `4,166.7`**, **`Q_retention` from `0.4193` to `0.4233`**, **`delta_lambda` from `11.373` to `11.632 nm`**, and **`SCORE` from `1.572325` to `1.587150`**.
2. **26/26 Dense Neighborhood Stability & Fabrication Gate Compliance**:
   - `best_ansatz.py` passes every hard gate (`det=True`, exact $C_{2v}$, `N=790`, `t=160.0 nm`, `2r0=65.220 nm >= 60.0 nm`, `w_min=49.051 nm >= 40.0 nm`, `max_r=2097.443 nm <= 2500.0 nm`, `in_domain`, `ood_distance=0.0`).
   - Across all 26 neighborhood probes (`r0 ± 0.005, ±0.015, ±0.030 nm`, `a ± 0.010, ±0.030 nm`, `dy_1_05 ± 0.3`, `dy_2_10 ± 0.3`, `dy_3_15 ± 0.5`, `dy_4_00..30 ± 0.5`, `dy_5 ± 0.5`, `dy_6 ± 0.5`, `dx_3_05 ± 0.5`, `dx_2_10 + 0.3`), **`SCORE` stays in `[1.586316, 1.587709]`**, **`delta_lambda` stays in `[11.526, 11.736] nm`**, **`Q_rad` stays in `[40,075.2, 40,589.7]`**, and **`Q_retention` stays in `[0.4145, 0.4325]`**.

---

## Falsified Assumptions

1. **That Maximizing `Q_ideal` and `Q_lat` (`> 21k`) Automatically Maximizes Evaluator v4 `SCORE`**:
   - **Falsified**: Relaxing row `n=2` transverse widening (`dy_2 = 3.5..5.5 nm`) with `a=140.20, r0=32.55` (`p3a_r32.55_a140.2_s1.0`) boosted `Q_ideal` (`9,835 -> 13,123`), `Q_lat` (`14,022 -> 21,364`), `Q_robust` (`4,124 -> 4,445`), and kept `dl = 11.76 nm`, yet **`SCORE` dropped from `1.572325` to `1.543161`** because `Q_retention = Q_robust / Q_ideal` fell from `0.4193` to `0.3387`. Under Evaluator v4, `SCORE` rewards simultaneous `Q_robust` and `Q_retention` rather than `Q_ideal` growth that outpaces disorder resilience.
2. **That `dx_2_20`, `dx_3_15`, `dx_5_15`, and `dx_0_10` Exhibit Smooth Physical Gradients Across `0.0 nm`**:
   - **Falsified (`phase3b_step_check.py`)**: Stepping `dx_3_15` by `±0.05 nm` (`9835 -> 9836 Qi`) dropped `Q_robust` discontinuously from `4,123.6` to `3,443.8` (`-0.05`) and `3,394.2` (`+0.05`), matching `±1.5 nm` (`3,448.6` / `3,390.5`); `dx_2_20 ± 0.05 nm` dropped `Q_robust` to `3,962.9` / `3,762.9` (matching `±0.8 nm`); and `dx_0_10 = -0.05 nm` jumped `Q_robust` from `4,123.6` to `4,144.6` while `Q_ideal` changed by `0.2` (`9835.4 -> 9835.6`). These step jumps at `0.0 -> ±0.05 nm` reflect discrete evaluator/MC perturbation-set sensitivity at exact zero rather than Maxwell physics, so `best_ansatz.py` intentionally keeps `dx_0_8..11 = 0.0` and `dx_2_20 = dx_3_15 = dx_5_15 = 0.0`.
3. **That Nelder-Mead Stage 2 Peak `nm2_best.py` (`SCORE = 1.589523`) Is an Interior Optimum**:
   - **Falsified (`phase5a_audit.py`)**: Only `7/18` neighborhood probes around `nm2_best.py` passed (`11/18` including `r0+0.03`, `a-0.03`, `dy_1_05+0.3`, `dy_2_10+0.3`, `dy_3_15-0.5`, `dy_4_00/10/30-0.5`, `dy_5-0.5`, `dx_2_10+0.3` collapsed `dl` to `0.834–0.898 nm`). Buffering to `best_ansatz.py` (`1.587150`) restored `26/26` stability while lifting `Q_rad` even higher (`38,467 -> 40,336`).
4. **That `p5b_a1.0` Buffer Trajectory Is Monotonically Smooth in `Q_robust` Everywhere (`alpha = 0.7, 1.3`)**:
   - **Falsified (`phase5b_cliff_buffer.py`)**: While `Q_ideal`, `Q_rad`, `Q_lat`, and `lambda0` varied smoothly across `alpha = 0.7, 1.0, 1.3, 1.6`, `Q_robust` dropped to `3,426` (`alpha=0.7`) and `3,464` (`alpha=1.3`) before returning to `4,194` (`alpha=1.0`) and `4,210` (`alpha=1.6`). Therefore, dense local auditing (`26/26` around `best_ansatz.py`) is mandatory to confirm residence inside the smooth `Q_ret ~ 0.423` basin.

---

## Next Steps

1. **Promote `best_ansatz.py` via Verification Lander & Benchmark in 3D FDTD / $\sigma = 5\text{ nm}$ MC**:
   Verify `eat/candidates/Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` (`SCORE = 1.587150`, `Q_rad = 40,336.5`, `26/26` neighborhood verified) for promotion to `eat/candidate/cavity_design.py` and run full-wave 3D FDTD (Meep) + $\sigma = 5.0\text{ nm}$ Monte Carlo validation against `c2v_multi_hole_6ax_l3_v1` (`1.572325`) and `windowed_exp_bloch_l3_v1` (`1.500888`).
2. **Joint `(Q_lat, Q_retention)` Recovery Beyond `Q_lat = 13k -> 25k+` Without `Q_ret` Collapse**:
   Investigate why `p3a_r32.55_a140.2_s1.0` lifts `Q_lat` to `21,364` and `Q_robust` to `4,445` (`dl = 11.76 nm`) while `Q_ret` drops to `0.3387`, and whether explicit minimax optimization of `Q_robust` under $\sigma = 3\text{–}5\text{ nm}$ perturbations can keep `Q_ret >= 0.42` at `Q_ideal > 13,000` (`Q_robust > 5,500`).
