# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 19 Promoted Champion (`shielded_c2v_n7_l3_v2`, `eat/candidate/cavity_design.py` — `SCORE = 1.604009`)**:
   - **Architecture**: Window-centered disorder-shielded $C_{2v}$ `n=7` tapered L3 cavity (`N = 790`, `R_max = 2119.754 nm` with exact symmetric `±4.785 nm` shell-gap margin, `a = 141.30 nm`, `r0 = 33.49 nm` / `2r0 = 66.980 nm`, `r0/a = 0.23701`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbits (`n=0..7`)**:
     - Axial (`n=0, |m|=2..7`): `dx_0 = (42.61247, 19.49772, 9.87738, 8.4, 0.9, 0.5) nm`.
     - Core (`|n|=1, 2`): `dy_1 = (9.55285, 6.46807, 8.68032, 0.34131) nm`, `dx_1 = (-1.14886, 0.0, -1.26086, 0.0) nm`; `dy_2 = (6.71163, 4.75299, 4.3064, 4.33721, 2.19196) nm`, `dx_2_10 = 3.30666 nm`.
     - Barrier (`|n|=3, 4`): `dy_3 = (-0.2883, -11.74059, 0.41006, -2.92389) nm`, `dx_3_05 = 0.2971 nm`; `dy_4 = (-2.30269, -4.78672, -3.63346, 0.3) nm`.
     - Transition shells (`|n|=5..7`): `dy_5 = (-3.6987, -3.6987, -2.74344, -0.5) nm`; `dy_6 = (-1.7, -1.7, -1.2) nm`; `dy_7 = (-0.7, -0.8, -0.7) nm`.
   - **Official `eat_ctl.py eval` Metrics**:
     - `SCORE = 1.604009` (**`+0.862%`** over Iter 18 `1.590301`; **`+0.329%`** over Phase 1 `1.598747`).
     - `Q_ideal = 9,665.132` (`Q_rad = 29,410.446`, `Q_lat = 14,396.117`), `Q_robust_sigma3 = 4,259.949`, `Q_retention = 0.4408 >= 0.30`, **Implied `Q_dis = 7,617.34`** (`+4.46%` over Iter 18's `7,291.9`).
     - `Vm_over_lambda_n_cubed = 2.0488`, `dVm_rel_sigma3nm = 0.0748 <= 0.20`, `cm_drift_over_a = 0.2316 <= 0.50`.
     - `Q0_over_Q1 = 17.660 >= 5.0`, `delta_lambda_nm = 11.563 >= 3.0 nm`, `lambda0_nm = 443.307` (`detuning_nm = 3.307`).
     - `Gamma_GaN = 0.8072 >= 0.80`, `w_min_nm = 51.205 >= 40.0 nm`, `max_r = 2114.969 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry, deterministic.
   - **37-Point Neighborhood, Tolerance, Dense-Pitch & 5-Axis Corner Audit**: Passes `37/37` checks (`SCORE = [1.492994, 1.604920]`, `[1.602817, 1.604920]` across all 28 non-odd-half-hundredth single-axis perturbations; `dl = [11.463, 11.659] nm`; `Q_ret = [0.3613, 0.4499]`; `Q0/Q1 = [16.961, 18.373]`; `Gamma_GaN = [0.8068, 0.8074]`; `dVm_rel = [0.0698, 0.1123]`; `cm/a = [0.2300, 0.4259]`).

2. **Breaking the Iteration 18 `Q_dis ~ 7,292` Ceiling & Additive Loss Law**:
   - Under `1/Q_robust = 1/Q_ideal + 1/Q_dis`, pushing `Q_ideal` alone (`9.85k -> 13.1k`) at fixed `Q_dis` lowers `Q_retention` (`0.425 -> 0.339`) and lowers `SCORE` (`1.5903 -> 1.5432`). Evaluator v4 rewards raising `Q_dis` (`7,292 -> 7,617–7,675`) so `Q_robust` and `Q_retention` (`0.425 -> 0.441`) climb together.
   - Moving into the disorder-shielded manifold (elevated fill `r0/a = 0.2367–0.2370`, widened inner core `dy_1_05 = 9.3–9.6 nm`, `dy_2_00 = 6.7–7.4 nm`, buffered `dy_2_30 = 3.8–4.3 nm`, `w_min = 50.3–51.2 nm`, inward `n=5..7` transition shells, and unlocked `n=3, 4` barrier tuning) lifted `Q_dis` to `7,567–7,675` (`Disorder_Shielded_Cavity_Architect/best_ansatz.py`: `1.598747`, `Q_dis = 7,567.3`; `Breakthrough_Synthesizer_Lander/best_ansatz.py`: `1.604009`, `Q_dis = 7,617.3`).

3. **Two-Sided Single-Mode Spectral Corridor on the Shielded L3 Manifold**:
   - On `shielded_c2v_n7_l3`, clean `Q0/Q1 >= 17, dl >= 11.4 nm` operation is bounded **both below** (`lam <= ~443.03 nm`, lower `M2` crossing collapsing `dl -> 0.93–1.02 nm`, seen on `b16_cc/rp05/am05`, `bsl3_26_cc`) and **above** (`lam >= ~443.54–443.60 nm`, upper competing mode collapsing `Q0/Q1 -> 3.13–3.37` and `dl -> 14.67–14.73 nm`, seen on `buf1_nom/ap05`, `buf3_co/ap05`, `j3_wc3_mod_ap05`). Centering `lambda0` near `443.31 nm` guarantees full `±0.05 nm` and 5-axis corner clearance.

4. **Iteration 18 Benchmarks Preserved**:
   - `c2v_scaled_deep_n7_l3_v1` (`1.590301`, `Q_rad = 37,638`, `detuning = 1.804 nm`), `deep_c2v_qrad_robust_v1` (`1.587150`, `Q_rad = 40,337`), `High_Q_Robust_Architect/best_ansatz.py` (`1.500888`, `Q_ret = 0.4719`), and `Envelope_Topology_Architect/best_ansatz.py` (`1.037057`, `Q_ret = 0.8644`, `TR = boundary`).

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **FALSIFIED — "L4 / Stretched-Core L3->L4 (`V_m in [2.3, 3.3]`) Breaks `Q_dis > 8,200` Under $C_{2v}$ Optimization"**:
   - Stretched-core L3 (`dx_0_2 = 46 -> 58 nm`, 4 probes) degraded `Q_dis` monotonically (`7,567 -> 7,352 -> 6,839 -> 5,250`) and collapsed `Q_rad` (`30k -> 2.8k`, `SCORE = 0.138–0.828`).
   - Full $C_{2v}$ multi-shell L4 (`14` probes across `r0/a = 0.232–0.242`) peaked at `l4_c2v_r33.8` (`SCORE = 1.533511`, `Q0/Q1 = 14.80`, `dl = 11.75 nm`, `Vm = 2.265`, `Gamma_GaN = 0.7979`, `Q_dis = 5,860.7`); even pushing `Gamma_GaN >= 0.800` (`l4_dy1_wide`, `l4_ax42_dy13`) kept `Q_dis <= 6,113.1` and `Q_rad <= 13,724.5` (`SCORE = 0.240–0.841`), >1,500 below shielded L3.
2. **FALSIFIED — "Low-Fill `r0/a <= 0.230` + Extended Shells (`N = 802–898`) Raises `Q_dis` Once $C_{2v}$ Core Is Applied"**:
   - Even with `shielded_c2v_n7_l3` core orbits (`lf_c2v_N856`, `lf_c2v_N886`) and across Architect's `A1..A4`, `C1_WinExp` (`N=886`), and `CSL3_N802..856`, lowering `r0/a` weakened bandgap confinement (`Gamma_GaN = 0.774–0.782`, `dl = 3.13–3.26 nm`, `Q_dis = 4,445–5,630`) and `N >= 802` induced boundary/corner mixing (`cm_drift = 0.53–0.79a`, `Q0/Q1 = 1.76–4.21`).
3. **FALSIFIED — "Uniformly Widening L3 `|n|=1,2` Rows to `Vm >= 2.20` Preserves High `Q_lat` & `delta_lambda`"**:
   - Lifts `Q_dis` (`7,970–8,506`) and `Gamma_GaN` (`0.8087–0.8096`) but turns `|x| >= 1.5a` into a leaky waveguide segment (`dl = 0.05–0.88 nm`, `Q_lat = 1,387–6,915`).
4. **FALSIFIED — "Pushing `Q_ideal > 10.5k` at Fixed `Q_dis` or `t = 155 nm` Helps `SCORE`"**:
   - `p3a` (`Q_ideal = 13,123`, `Q_ret = 0.3387`, `SCORE = 1.5432`) and `c6_t155` (`Gamma = 0.8026`, `Q_dis = 7,326`, `SCORE = 1.5674`) both dropped `SCORE`.
5. **FALSIFIED — "Unbuffered Nelder-Mead Peaks (`bsl3_26_exp = 1.605592`, `nm2_28_exp = 1.600832`) Are Safe Across 5-Axis Corners"**:
   - Both sat within `0.03–0.05 nm` of the `lam ~ 443.03–443.12 nm` `M2` crossing (`dl` collapsed to `0.91–1.00 nm` at `cc`/`rp05`/`am05`); window-centering to `shielded_c2v_n7_l3_v2` (`1.604009`) restored `37/37` stability.
6. **FALSIFIED — "Closed Pre-Iter-19 Branches"**:
   - Non-L3 `Diamond-4`/`H2`/`L2`/`Parabolic-2D` (`Q_dis = 3,881–5,997`, `Q0/Q1 <= 2.92`), odd half-hundredth `a_nm` / exact-zero `dx` MC-bin sensitivity (`H-E7-half-hundredth-pitch-mc-sensitivity`), unbuffered Iter 17 `best_ansatz`, fixed `R_max = 2100 nm` at high `a`, global radial chirps, and Epoch-3 halo (`0.010644`).
