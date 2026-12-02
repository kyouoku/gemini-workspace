# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 22 Promoted Champion (`synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.632149`)**:
   - **Architecture**: Three-stream cross-synthesized compact $C^2$ axial + inner-pocket + outer-transition apodized $C_{2v}$ `n=7` L3 cavity (`N = 790`, `R_max = 2119.0308 nm` with exact symmetric `±4.7833 nm` shell-gap margin, `N = 790` invariant across `a ± 0.06, r0 ± 0.06 nm`, `a = 141.25 nm`, `r0 = 33.505 nm` / `2r0 = 67.0100 nm`, `r0/a = 0.23720`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbits & Compact $C^2$ Windows**:
     - Axial (`n=0, |m|=2..7`): `dx_0 = (44.76, 19.18, 7.62375, 8.4, 0.9, 0.5) nm` + additive compact $C^2$ axial modulation (`|m|=4..7`: `ax_dx_amp = 1.72, ax_dx_x0 = 4.0, ax_dx_sx = 3.5`).
     - Core (`|n|=1, 2`): `dy_1 = (10.33144, 6.7965, 10.20918, 0.34131) nm`, `dx_1 = (-1.29188, 0.0, -1.0703, 0.0) nm`; `dy_2 = (5.55, -0.96, 3.44912, 3.0989, 2.45) nm`, `dx_2_10 = 4.06225 nm` + additive compact $C^2$ inner-pocket `dy` shielding (`|n|=1..2`: `poc_amp = 0.48, poc_sx = 2.2, poc_sn = 2.0`).
     - Mode-splitting barriers (`|n|=3, 4`): `dy_3 = (-6.15, -15.60735, -0.55, -4.05869) nm`, `dx_3_05 = 0.56 nm`; `dy_4 = (-4.9, -10.55, -3.36426, -0.4, 0.35) nm`.
     - Compact $C^2$ outer-transition `dy` (`|n|=5..7, |x_0|/a <= 4.6`): `g_amp = -7.39322, g_nc = 4.8, g_sn = 3.20545, g_sx = 4.2`.
   - **Official `eat_ctl.py eval` & Probe (`Call #8260`) Metrics**:
     - `SCORE = 1.632149` (**`+0.004362` / `+0.268%`** over Iter 21 `1.627787`; **`+0.001433`** over Phase 1 best `1.630716`).
     - `Q_ideal = 10,495.478` (`Q_rad = 33,695.476`, `Q_lat = 15,243.541`), `Q_robust_sigma3 = 4,483.229`, `Q_retention = 0.4272 >= 0.30`, Implied `Q_dis = 7,826.29`.
     - `Vm_over_lambda_n_cubed = 2.1032`, `dVm_rel_sigma3nm = 0.1050 <= 0.20`, `cm_drift_over_a = 0.1981 <= 0.50`.
     - `Q0_over_Q1 = 16.749 >= 5.0`, `delta_lambda_nm = 12.732 >= 3.0 nm`, `lambda0_nm = 442.599` (`detuning_nm = 2.599`).
     - `Gamma_GaN = 0.8066 >= 0.80`, `w_min_nm = 48.6600 >= 40.0 nm`, `max_r = 2114.2474 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry (`tol = 1e-6`), deterministic.
   - **54-Point Comprehensive Audit (`54/54 PASS`)**: `SCORE in [1.497471, 1.634303]` overall, **`[1.628773, 1.634303]` across all 46 non-odd-half-hundredth checks** (`cc06 = 1.634303`, `co06 = 1.628773`, `cc05 = 1.634062`, `co05 = 1.629448`, `r0 ± 0.05 = 1.632518 / 1.631383`, `a ± 0.05 = 1.632144 / 1.632031`, `a ± 0.01 = 1.632090 / 1.632076`); `dl in [12.655, 12.804] nm`; `Q0/Q1 in [15.967, 17.333]`; `Q_ret in [0.3362, 0.4439]`; `Gamma_GaN in [0.8062, 0.8069]`; **`dVm_rel <= 0.1701`** (`-0.0220` vs Iter 21 `0.1921`); `cm/a <= 0.4190`.

2. **Iteration 22 Phase 1 Streams & Synthesis Mechanisms**:
   - **Additive $C^2$ Axial `dx` (`|m|=4..7`) & Inner-Pocket `dy` (`|n|=1..2`) (`Axial_C2_And_Pocket_Qdis_Explorer`, `Call #7684 = 1.630716`, `52/52 PASS`)**: Additive compact $C^2$ `dx` on active `n=0` (`|m|=4..7`) and inner-pocket `dy` (`|n|=1..2`) paired with `dx_1_05 = -1.28`, `dx_2_10 = 3.99`, `dy_2_10 = -0.86`, and deep `n=3..4` barriers lifted `Q_dis` (`7,852.2`) cleanly.
   - **Low-Detuning Basin B Co-Scaling & Outward `dx_0_2` (`LowDetuning_BasinB_Optimizer`, `Call #7683 = 1.629647`, `48/48 PASS`)**: Re-centering `(a=141.17, r0=33.485)` and pushing `dx_0_2 = 44.50` lifted `Q_rad` (`33,680.1`) and cut detuning (`2.361 nm`).
   - **Basin A Corner-Guarded $Q_{\text{dis}}$ Orbits & Pitch-Aliasing Diagnosis (`BasinA_Corner_Trajectory_Optimizer`, `Call #7682 = 1.628931`, `50/50 PASS`)**: Identified `dy_2_40`, `dx_3_05`, `dy_4_40`, `g_sx` gains and pinned the `0.1920–0.1993` `dVm_rel` resonance to `a = 141.295 / 141.315 nm`.
   - **Dual `dy_2_10` Corridor & Pitch-Aliasing-Safe Band `[141.215, 141.285] nm` (Phase 2 Verified)**: Pulling `dx_0_3` inward (`19.72 -> 19.18 nm`) simultaneously opens `cc06` (`M2`) and `co06` (`Q0/Q1 ~ 2.7 -> 17.33`) when `dx_0_2` climbs to `44.76 nm`, while centering `a_nm = 141.25 nm` sits strictly between the Basin B `141.175 nm` (`0.2021`) and Basin A `141.295/141.315 nm` (`0.1985–0.1993`) `dVm_rel` resonances.

3. **Harmonic Robustness Identity & Dormant-`dx` Penalty (Evaluated & Confirmed)**:
   - Exact harmonic identity $Q_{\text{robust},\sigma=3}^{-1} = Q_{\text{ideal}}^{-1} + Q_{\text{dis}}^{-1}$ fixes $Q_{\text{retention}} = Q_{\text{dis}} / (Q_{\text{dis}} + Q_{\text{ideal}})$. Activating previously zero `dx` degrees of freedom (`|n|=5..7` even with compact $C^2$ envelopes, `dx_0_8`, or dormant `|n|=1..4` `dx` orbits) triggers severe `Q_dis` drops (`5,507–7,719`).

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **FALSIFIED — "Inward `dy_2_10 <= -0.94 nm` Is Always `co06`-Safe When `cc06` $M_2$ Clears."**
   - With `dx_0_3 = 19.72`, `dy_2_10 = -0.94..-1.10 nm` cleared `cc06` (`dl = 12.68`) yet collapsed `co06` to `Q0/Q1 = 2.71–2.72`; inward `dx_0_3` (`19.18–19.40`) is required to clear both corners simultaneously.
2. **FALSIFIED — "Nominal `a_nm = 141.17 / 141.22 / 141.26 / 141.28 nm` With High `dx_0_2 >= 44.48` Avoids `dVm_rel >= 0.198` Half-Hundredth Spikes."**
   - `a = 141.17` hit `0.2021` at `141.175 nm`, `a = 141.22` hit `0.2055`, `a = 141.26` hit `0.1985` at `141.295 nm`, and `a = 141.28` hit `0.1993/0.1990` at `141.295/141.315 nm`; `a = 141.25 nm` caps `max_dVm = 0.1701`.
3. **FALSIFIED — "Compact $C^2$ `dx` on `|n|=5..7` (`gdx_mode=c2_add`), Full `n=0` $C^2$ Replacement (`mmin=2..3`), Outward `g_nc >= 4.95`, or Unbuffered Stage-3 Stacking Clears Gates."**
   - `|n|=5..7` $C^2$ `dx` collapsed `Q_dis` (`5,507–6,463`); full `n=0` $C^2$ replacement broke `Q0/Q1` (`2.03`) or `Q_rad` (`25,851`); `g_nc >= 4.95` collapsed `cc06` (`dl = 1.27–1.35`); and unbuffered Stage-3 stacking (`c3_combo_a..d`, `1.6333–1.6342`) collapsed `cc06` (`dl = 1.07–1.12`).
4. **FALSIFIED — "Closed Pre-Iter-22 Branches"**:
   - Wide-core pockets (`wc_pocket_med`, `dl = 0.209`), flank pinching (`br_flank_a0.80`, `dl = 1.519`), non-compact outer tails (`cc05` `M2`), `|n|=8` outer tails (`1.6219`), `a <= 140.88 nm` (`M2` wall), axial-only ellipses, non-L3 solid cores (`H0, L1, L2, L4, Diamond-4`), and `t = 155 nm`.
