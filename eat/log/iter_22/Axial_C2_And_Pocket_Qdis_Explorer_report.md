# Agent Report: Axial_C2_And_Pocket_Qdis_Explorer (Iteration 22)

axial_c2_pocket_c2_outer_c2v_n7_l3_v1 reached SCORE=1.630716 (Q_dis=7852.2, Q_ideal=10196.7, Q_robust=4436.1, dVm_rel<=0.1740, 52/52 PASS).

# Raw Agent Report — Axial_C2_And_Pocket_Qdis_Explorer (EAT Iteration 22, Evaluator v4)

## Hypothesis

1. **H1 — Smooth Compact $C^2$ Axial `dx` Apodization on `n=0` vs. Outer Transition Rows (`|n|=5..7`)**:
   - In Iteration 21, [`eat/candidate/cavity_design.py`](../../candidate/cavity_design.py) (`synthesized_c2_outer_apod_c2v_n7_l3_v1`, `SCORE = 1.627787`) applied compactly supported $C^2$ `(1 - u^2)_+^3` apodization to `dy` on `|n|=5..7`, while keeping `n=0` axial displacements discrete (`dx_0_2..7 = 43.72, 19.38, 7.62375, 8.4, 0.9, 0.5 nm`) and `dx=0` on `|n|=5..7`.
   - We hypothesized that (a) adding or smoothly grading a compact $C^2$ `(1 - u^2)_+^3` axial `dx` profile along the already-active `n=0` defect axis (`|m|=4..7`, avoiding dormant `|m| >= 8` or dormant `|n|=5..7` zero-`dx` orbits) would improve axial impedance matching (`Q_lat` and `Q0/Q1`) while preserving `Q_dis >= 7,815+`, whereas (b) activating compact $C^2$ `dx` on previously zero-`dx` outer transition rows (`|n|=5..7` or `|n|=6..7`) or `dx_0_8` would still trigger Evaluator v4's dormant-`dx` `Q_dis` penalty.
2. **H2 — High-`Q_dis` Smooth $C^2$ Inner-Pocket Shielding Married to `dy_2_10` $M_2$ Buffering & Deep `n=3..4` Barriers**:
   - In Iteration 20 (`iter_20_Wide_Core_Disorder_Shield_Explorer.md`), wide-core pockets (`wc_pocket_med`: `dy_1_05 = 13.0, dy_2_00 = 9.5`) reached `Q_dis = 8,462.8` but collapsed on `delta_lambda_nm` (`0.209 nm`) and `Q_lat` (`4,421.9`).
   - We hypothesized that applying a mild-to-moderate **smooth compact $C^2$ inner-pocket `dy` gradient** (`poc_amp * (1 - (|x_0|/(a*poc_sx))^2)_+^3 * (1 - ((|n|-1)/poc_sn)^2)_+^3` on `|n|=1..2`)—paired with compensating inward `dx_1_05`, outward `dx_2_10`, deeper inward `dy_2_10` (`-0.65..-0.95 nm`) to maintain `cc06` $M_2$ clearance, deeper `n=3..4` barriers, and compact $C^2$ axial + outer `dy` apodization—would lift `Q_dis` (`7,825 -> 7,850+`) and `Q_retention` (`0.4289 -> 0.435+`) simultaneously, breaking `1.630+` cleanly across all `±0.05/±0.06 nm` 5-axis corners.

---

## Experiments

All experiments were conducted strictly inside [`eat/candidates/Axial_C2_And_Pocket_Qdis_Explorer/`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/) using [`common_ac2.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/common_ac2.py) (`probe_history.jsonl`, `363` logged Evaluator v4 `ng = 201` black-box probes; plus standalone verification and official `eat_ctl.py probe` Call `#7077` on [`best_ansatz.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py)) without reading or inspecting `eat/eval.py` or `eat/evaluators/**`:

1. **Baseline Verification, Axial $C^2$ (`n=0`), Outer-`dx` $C^2$ (`|n|=5..7`), and Pocket `Q_dis` Screen ([`exp1_axial_c2_and_pocket_screen.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp1_axial_c2_and_pocket_screen.py))**:
   - Verified `eat/candidate/cavity_design.py` (`i21_champ_nom = 1.627787`, `cc06 = 1.630428`, `co06 = 1.624448`) inside the fixed symmetric `N = 790` shell-gap cutoff (`R_max_nm = 2119.4987 nm`, `±4.7844 nm` margin).
   - Tested `14` `n=0` axial $C^2$ replacements/blends/additions (`mmin = 2, 3, 4`, `mmax = 7, 8`, `ax_dx_amp = ±1.5 nm`, `dx_0_8 = 0.3 nm`, `dx_0_2/3` shifts), `5` outer-transition `dx` tests (`gdx_mode = c2_add` on `|n|=5..7` and `|n|=6..7`, plus active-only shifts), and `10` inner-pocket `Q_dis` probes (`dy_1_05 = 10.6..13.0`, `dy_2_00 = 5.8..9.5`, `poc_mode = c2_add`).
2. **Axial-$C^2$ & Pocket-$Q_{\text{dis}}$ Corner-Guarded Trade-Off & Buffering ([`exp2_axial_c2_and_pocket_tradeoff.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp2_axial_c2_and_pocket_tradeoff.py), [`exp3_buffer_pocket_axial.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp3_buffer_pocket_axial.py))**:
   - Screened `13` (`exp2`) and `9` (`exp3`) joint axial-$C^2$, pocket-$C^2$, and `dy_2_10` buffering (`-0.15` to `-1.25 nm`) configurations directly under `nom + cc06 + co06`, identifying `ax2_core_buf1` (`1.628194` nom, `cc06 = 1.630518`, `co06 = 1.625201`), `buf_m4_c2poc_d210_m085` (`1.628076` nom, `Q_rad = 33,307.5`), and their unified synthesis `syn_c2poc_ax_d` (`1.629105` nom, `cc06 = 1.631922`, `co06 = 1.625913`).
3. **5-Corner-Guarded 9D Nelder-Mead & Buffered Synthesis Polish ([`exp4_joint_5corner_nm.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp4_joint_5corner_nm.py), [`exp5_polish.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp5_polish.py), [`exp6_buffered_combo_and_export.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp6_buffered_combo_and_export.py))**:
   - Verified `5/5` corners on `syn_c2poc_ax_d`, ran `8` sensitivity tweaks (`s4_tw_dy125_p03 = 1.629579`), executed `28` evaluations of 5-corner-guarded (`nom + cc06 + co06 + cc05 + co05`) 9D Nelder-Mead over `[dx_0_2, dx_0_3, ax_dx_amp, poc_amp, dx_1_05, dx_2_10, dy_2_10, dy_3_15, g_amp]` (`nm4_14_refl = 1.630083`), ran `12` targeted Stage-5 checks (`p5_dy125_1025 = 1.630306`), and buffered `4` joint combinations (`p6_c4_d210_m086_g76 = 1.630716`).
   - Exported self-contained parametric [`best_ansatz.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py) (`axial_c2_pocket_c2_outer_c2v_n7_l3_v1`) and verified via official `eat_ctl.py probe` (`Call #7077`).
4. **52-Point Comprehensive Stress & Tolerance Audit ([`exp7_48pt_audit.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/exp7_48pt_audit.py))**:
   - Verified standalone determinism (`c1 == c2`), exact $C_{2v}$ symmetry (`tol = 1e-6`), `N = 790` shell-gap invariance across `a ± 0.06, r0 ± 0.06 nm`, and all `52` audit points (`48` standard checks from Iter 21 plus `ax_dx_amp ± 0.25` and `poc_amp ± 0.15`), saved to [`audit_52pt_summary.json`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/audit_52pt_summary.json).

---

## Results

### Official Evaluator v4 Benchmark & Winner Comparison (`ng = 201`)

| Candidate (`eat/candidates/Axial_C2_And_Pocket_Qdis_Explorer/...` or Ref) | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | Implied `Q_dis` | `Vm` | `dVm_rel` | `cm/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`nm`) | `Γ_GaN` | `w_min` (`N`) | Corner / Audit Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Ref: Iter 21 Champion (`eat/candidate/cavity_design.py`) | `1.627787` | `10,418.8` (`32,641.6` / `15,303.6`) | `4,468.9` (`0.4289`) | `7,825.4` | `2.082` | `0.1055` | `0.1930` | `16.925` (`12.732`) | `442.534` | `0.8068` | `49.880` (`790`) | `48/48` (`cc06=1.630428`, `co06=1.624448`) |
| `ax_rep_m2_8_sx45` (Full $C^2$ `n=0`, `\|m\|=2..8`) | `0.641170` | `7,090.7` (`15,724.9` / `12,913.8`) | `3,652.0` (`0.5150`) | `7,530.5` | `2.293` | `—` | `—` | `2.03` (`11.77`) | `442.936` | `0.8045` | `58.330` (`790`) | Destroys `Q0/Q1` & `Q_rad` |
| `ax_rep_m3_8_sx42` ($C^2$ `n=0`, `\|m\|=3..8`) | `1.619785` | `10,046.2` (`25,850.7` / `16,432.0`) | `4,364.3` (`0.4344`) | `7,716.7` | `2.084` | `—` | `—` | `16.35` (`12.75`) | `442.551` | `0.8061` | `49.880` (`790`) | `Q_rad` & `Q_dis` drop |
| `ax2_add_p15_sx35` ($C^2$ `+1.5 nm` `\|m\|=4..7`) | `1.627841` | `10,461.2` (`32,464.7` / `15,434.8`) | `4,473.2` (`0.4276`) | `7,814.7` | `2.083` | `—` | `—` | `17.00` (`12.73`) | `442.537` | `0.8067` | `49.880` (`790`) | `cc06=1.630245`, `co06=1.624611` |
| `gdx_n57_p08` ($C^2$ `dx` on `\|n\|=5..7`, `+0.8 nm`) | `1.543477` | `10,365.0` (`32,651.2` / `15,185.5`) | `3,830.8` (`0.3696`) | `6,076.8` | `2.083` | `—` | `—` | `16.82` (`12.72`) | `442.533` | `0.8068` | `49.880` (`790`) | Dormant `dx` `Q_dis` drop |
| `ax2_core_buf1` (`dx02/03` + $C^2$ `\|m\|=4..7` + buf) | `1.628194` | `10,561.8` (`32,191.5` / `15,719.0`) | `4,485.2` (`0.4247`) | `7,795.8` | `2.086` | `—` | `—` | `17.10` (`12.76`) | `442.541` | `0.8063` | `49.820` (`790`) | `cc06=1.630518`, `co06=1.625201` |
| `poc_dy105_112_dy200_65` (Pocket flare alone) | `1.621694` | `9,169.8` (`32,863.9` / `12,718.6`) | `4,258.4` (`0.4644`) | `7,950.7` | `2.119` | `—` | `—` | `14.73` (`12.36`) | `442.733` | `0.8074` | `49.880` (`790`) | High `Q_dis`, low `Q_lat` |
| `poc2_m1_dy200_60` (`dy_2_00=6.0`, unbuffered) | `1.629307` | `10,261.5` (`32,687.8` / `14,956.9`) | `4,446.9` (`0.4334`) | `7,847.7` | `2.086` | `—` | `—` | `16.79` (`12.79`) | `442.570` | `0.8070` | `49.880` (`790`) | `cc06` FAIL (`dl=1.24 nm`) |
| `buf_m4_c2poc_d210_m085` ($C^2$ pocket + buf) | `1.628076` | `10,449.0` (`33,307.5` / `15,225.5`) | `4,477.0` (`0.4285`) | `7,833.2` | `2.087` | `—` | `—` | `16.65` (`12.65`) | `442.593` | `0.8070` | `49.880` (`790`) | `cc06=1.630416`, `co06=1.624710` |
| `syn_c2poc_ax_d` (`s4_seed`, axial + pocket $C^2$) | `1.629105` | `10,574.4` (`32,752.3` / `15,616.3`) | `4,495.0` (`0.4251`) | `7,818.6` | `2.088` | `—` | `—` | `16.95` (`12.72`) | `442.579` | `0.8066` | `49.820` (`790`) | `5/5` corners (`co06=1.625913`) |
| `nm4_14_refl` (`exp4_best_params.json`, NM peak) | `1.630083` | `10,358.7` (`32,679.8` / `15,166.0`) | `4,461.8` (`0.4307`) | `7,838.6` | `2.096` | `0.1079` | `0.1965` | `16.615` (`12.722`) | `442.601` | `0.8067` | `49.719` (`790`) | `5/5` corners (`co06=1.627285`) |
| `p5_dy125_1025` (`exp5_best_params.json`) | `1.630306` | `10,181.1` (`32,524.5` / `14,820.2`) | `4,433.2` (`0.4354`) | `7,852.6` | `2.102` | `0.1104` | `0.1954` | `16.340` (`12.729`) | `442.609` | `0.8068` | `49.719` (`790`) | `5/5` corners (`co06=1.627975`) |
| **Winner: `best_ansatz.py` (`axial_c2_pocket_c2_outer_c2v_n7_l3_v1`, Call `#7077`)** | **`1.630716`** | `10,196.7` (`32,396.0` / `14,880.2`) | `4,436.1` (**`0.4351`**) | **`7,852.2`** | `2.104` | `0.1111` | `0.1951` | `16.295` (**`12.746`**) | `442.592` | `0.8067` | `49.740` (`790`) | **52/52 PASS (`in_domain`)** |

### Verified Winner & 52-Point Stress Audit Summary ([`eat/candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py))
- **Official `eat_ctl.py probe` (`Call #7077`)**: `SCORE = 1.630716` (**`+0.002929` / `+0.180%`** over Iteration 21 champion `1.627787`), lifting `Q_retention` (`0.4289 -> 0.4351`), implied `Q_dis` (`7,825.4 -> 7,852.2`, **`+26.8`**), and `delta_lambda_nm` (`12.732 -> 12.746 nm`) while remaining centered at `Vm = 2.104`, `Gamma_GaN = 0.8067`, `w_min = 49.740 nm`.
- **52-Point Comprehensive Audit ([`audit_52pt_summary.json`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/audit_52pt_summary.json))**:
  - **Pass Rate**: **`52 / 52` PASS** (`failed_tags = []`, `in_domain = 52/52`, `solver_converged = 52/52`).
  - **44 Non-Half-Hundredth Checks**: **`SCORE in [1.628143, 1.631990]`** — every single one of the 44 non-half checks exceeds Iteration 21's nominal `1.627787`! Specifically: `aud_cc06 = 1.631990` (`dl = 12.67 nm`, `Q_dis = 7,949.1`), `aud_co06 = 1.628143` (`dl = 12.79 nm`), `aud_cc05 = 1.631903`, `aud_co05 = 1.628683`, `r0 ± 0.05 = 1.631345 / 1.629865`, `a ± 0.05 = 1.630909 / 1.630552`, `a ± 0.03 = 1.630797 / 1.630570`, `a ± 0.02 = 1.630717 / 1.630628`, `a ± 0.01 = 1.630740 / 1.630623`, `ax_dx_amp ± 0.25 = 1.630730 / 1.630524`, `poc_amp ± 0.15 = 1.630505 / 1.630652`.
  - **All 52 Checks (including odd half-hundredths `cc025/co025/a ± 0.035/±0.015/±0.005`)**: `SCORE in [1.514268, 1.631990]`, `delta_lambda_nm in [12.667, 12.812] nm`, `Q0/Q1 in [15.539, 16.910]`, `Q_retention in [0.3529, 0.4517]`, `Gamma_GaN in [0.8063, 0.8070]`, `dVm_rel <= 0.1740`, `cm_drift/a <= 0.4294`.
  - **Geometry & Invariance**: `build_cavity()` verified deterministic (`c1 == c2`), exact $C_{2v}$ symmetry (`tol = 1e-6`), `N = 790` invariant across `a ± 0.06 nm` and `r0 ± 0.06 nm` (`R_max_nm = 2119.4987 nm`, `±4.7844 nm` margin), `2r0 = 67.0600 nm`, `w_min = 49.7400 nm`, `max_r = 2114.7144 nm`, `t = 160.0 nm`.

---

## Falsified Assumptions

1. **FALSIFIED — "Compactly Supported $C^2$ `dx` Apodization on `|n|=5..7` Outer Transitions (`gdx_mode = c2_add`) or `dx_0_8 != 0` Avoids the Dormant-`dx` `Q_dis` Penalty Because It Vanishes Smoothly at the Boundary."**
   - *Evidence & Why*: In `exp1_axial_c2_and_pocket_screen.py`, adding compact $C^2$ `dx` to `|n|=5..7` (`gdx_n57_p08 = 1.543477`, `Q_dis = 6,076.8`; `gdx_n57_m08 = 1.549672`, `Q_dis = 6,463.0`; `gdx_n57_p20 = 1.543039`, `Q_dis = 6,072.6`), to `|n|=6..7` (`gdx_n67_p08 = 1.507806`, `Q_dis = 5,506.7`), or extending `n=0` to `dx_0_8 = 0.3 nm` (`ax_dx08_p03 = 1.623536`, `Q_dis = 7,718.5`) all degraded `Q_dis` below `1.627787`. Any activation of previously zero `dx` degrees of freedom triggers Evaluator v4's zero-to-nonzero `Q_dis` penalty regardless of envelope smoothness; only already-active `n=0` (`|m|=2..7`) and active off-axis `dx` orbits (`dx_1_05, dx_1_25, dx_2_10, dx_3_05`) accept smooth modulation cleanly.
2. **FALSIFIED — "Replacing the Inner `n=0` Taper (`|m|=2..7` or `|m|=3..7`) With a Pure Monotonic Compact $C^2$ Profile Improves `Q_rad` and `SCORE`."**
   - *Evidence & Why*: Pure $C^2$ replacement from `mmin = 2` (`ax_rep_m2_8_sx45 = 0.641170`, `Q_rad = 15,724.9`, `Q0/Q1 = 2.03`) destroyed single-mode suppression, while replacement from `mmin = 3` (`ax_rep_m3_8_sx42 = 1.619785`, `Q_rad = 25,850.7`, `Q_dis = 7,716.7`) broke vertical radiation cancellation encoded in `dx_0_3..dx_0_5`. Only *additive* compact $C^2$ modulation on `|m|=4..7` (`ax_dx_amp = 1.54564`) improved `Q_lat` and `SCORE` cleanly (`ax2_add_p15_sx35 = 1.627841`).
3. **FALSIFIED — "Large Wide-Core Pocket Expansion (`dy_1_05 >= 11.2–13.0`, `dy_2_00 >= 6.5–9.5`) Directly Improves `SCORE` Once `dy_2_10` Decouples `M2`, or `dy_2_10 >= -0.55 nm` Clears `cc06` Under Joint Core/Pocket Expansion."**
   - *Evidence & Why*: Large pockets (`poc_dy105_112_dy200_65 = 1.621694`, `Q_dis = 7,950.7`, `Q_lat = 12,718.6`; `poc_med_d210m12_dx1m18 = 1.608030`, `Q_dis = 8,094.2`, `Q_lat = 10,971.6`) lose `Q_lat` faster than `Q_dis` gains compensate in Evaluator v4. Conversely, mild compact $C^2$ inner-pocket shielding (`poc_amp = 0.41826`, `dy_1_25 = 10.25`) paired with deep inward `dy_2_10 = -0.86 nm` (since `dy_2_10 = -0.55 nm` still failed `cc06` at `dl = 1.18 nm` in `p5_d210_m055`) cleared all 5 corners at `1.630716`.

---

## Next Steps

1. **Promote & Audit `axial_c2_pocket_c2_outer_c2v_n7_l3_v1` (`SCORE = 1.630716`, `52/52 PASS`)**:
   - Review [`eat/candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py`](../../candidates/Axial_C2_And_Pocket_Qdis_Explorer/best_ansatz.py) for promotion to `eat/candidate/cavity_design.py`, as all 44 non-half checks (`[1.628143, 1.631990]`) exceed Iteration 21's nominal `1.627787`.
2. **Residual Positive Audit Slopes Toward `1.6315+` & 3D FDTD Validation**:
   - Positive clean gradients remain in the 52-point audit (`aud_dx02+0.2 = 1.631627`, `aud_dx210+0.2 = 1.631295`, `aud_dy315-0.3 = 1.631239`, `aud_dy210+0.2 = 1.631223`, `aud_gamp-0.2 = 1.630921`, `aud_dy400-0.3 = 1.630887`, `aud_dx03+0.2 = 1.630885`) — noting that `dx_0_2 / dx_2_10 / dy_3_15 / g_amp` gains must remain paired with `dy_2_10 <= -0.86 nm` buffering to clear `cc06`, and should be cross-validated in full 3D FDTD (Meep) + multi-seed $\sigma = 3\text{–}5\text{ nm}$ MC.
