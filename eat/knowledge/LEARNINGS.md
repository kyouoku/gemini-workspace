# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 20 Promoted Champion (`synthesized_c2v_n7_l3_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.622585`)**:
   - **Architecture**: Cross-synthesized barrier-shielded & corridor-widened $C_{2v}$ `n=7` tapered L3 cavity (`N = 790`, `R_max = 2119.4987 nm` with exact symmetric `±4.7844 nm` shell-gap margin, `N = 790` invariant across `a ± 0.05, r0 ± 0.05 nm`, `a = 141.28 nm`, `r0 = 33.53 nm` / `2r0 = 67.0600 nm`, `r0/a = 0.23733`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbits (`n=0..7`)**:
     - Axial (`n=0, |m|=2..7`): `dx_0 = (43.61187, 18.02546, 7.62375, 8.4, 0.9, 0.5) nm`.
     - Core (`|n|=1, 2`): `dy_1 = (10.33144, 6.74029, 9.25737, 0.34131) nm`, `dx_1 = (-1.02015, 0.0, -1.16879, 0.0) nm`; `dy_2 = (5.6542, 2.0187, 3.97935, 3.69319, 2.19196) nm`, `dx_2_10 = 3.27067 nm`.
     - Deep mode-splitting barriers (`|n|=3, 4`): `dy_3 = (-5.36604, -14.61069, 0.12926, -4.05869) nm`, `dx_3_05 = 0.49089 nm`; `dy_4 = (-4.16342, -9.74298, -2.76426, 0.3, 0.5) nm`.
     - Outer transition shells (`|n|=5..7`): `dy_5 = (-5.56394, -5.00348, -3.75261, -0.5) nm`; `dy_6 = (-2.1, -1.89134, -1.34212, -1.0) nm`; `dy_7 = (-0.93475, -1.35, -0.85475) nm`.
   - **Official `eat_ctl.py eval` & Probe (`Call #4735`) Metrics**:
     - `SCORE = 1.622585` (**`+1.158%`** over Iter 19 `1.604009`; **`+0.551%`** over Phase 1 `1.613690`).
     - `Q_ideal = 10,053.36` (`Q_rad = 32,867.942`, `Q_lat = 14,483.424`), `Q_robust_sigma3 = 4,400.495`, `Q_retention = 0.4377 >= 0.30`, **Implied `Q_dis = 7,826.08`**.
     - `Vm_over_lambda_n_cubed = 2.0726`, `dVm_rel_sigma3nm = 0.0931 <= 0.20`, `cm_drift_over_a = 0.2001 <= 0.50`.
     - `Q0_over_Q1 = 16.840 >= 5.0`, `delta_lambda_nm = 12.400 >= 3.0 nm`, `lambda0_nm = 442.741` (`detuning_nm = 2.741`).
     - `Gamma_GaN = 0.8072 >= 0.80`, `w_min_nm = 48.6336 >= 40.0 nm`, `max_r = 2114.7144 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry (`tol = 1e-6`), deterministic.
   - **48-Point Comprehensive Audit (`48/48 PASS`)**: `SCORE in [1.503396, 1.623235]` overall, **`[1.620470, 1.623235]` across all 40 non-odd-half-hundredth checks** (`cc05 = 1.622038`, `co05 = 1.620944`, `cc06 = 1.621814`, `co06 = 1.620470`, `r0 ± 0.05 = 1.623235 / 1.621473`, `a ± 0.05 = 1.622400 / 1.622780`); `dl in [12.293, 12.494] nm`; `Q0/Q1 in [16.334, 17.348]`; `Q_ret in [0.3527, 0.4471]`; `Gamma_GaN in [0.8069, 0.8075]`; `dVm_rel <= 0.1564`; `cm/a <= 0.4489`.

2. **Phase 1 Pareto Benchmarks & Cross-Synthesis Mechanism**:
   - **Corridor-Widening via `dy_2_10` (`C2v_Spectral_Q_Optimizer`, `best_ansatz.py = 1.613690`)**: Moving `dy_2_10` inward (`4.75 -> 2.88 -> 2.0187 nm`) pushes the interior competing `M2` mode below `442.38 nm`, opening a `>= 0.92 nm` corridor that clears both `±0.05 nm` and `±0.06 nm` 5-axis corners.
   - **Deep Mode-Splitting `n=3..7` Barrier Cross-Synthesis (`Wide_Core_Disorder_Shield_Explorer`, `best_ansatz.py = 1.611536`, `Q_robust = 4,510.3`, `Q_lat = 16,783.8`, `Q0/Q1 = 18.921`)**: Transplanting `wide_core`'s deep `dy_3_05 = -5.8`, `dy_3_15 = -13.7`, `dy_4_00 = -4.614`, `dy_4_10 = -9.955` barriers onto `m1_d288` (`syn_wc_bar = 1.618512`, `tri_bar_wc_out = 1.618938`) captured `~11.8%` higher `Q_rad`, `+0.82 nm` higher `dl`, and `Q_dis >= 7,818` without `wide_core`'s `dx_1_05 = -2.9123` `Q_dis` drop (`7,820 -> 7,566`).
   - **Smooth 2D Gaussian Outer Grading (`Anisotropic_Mirror_And_Grading_Explorer`, `best_ansatz.py = 1.605305`)**: Restricting smooth Gaussian outer grading strictly to `|n|=5..7` (`g_nmax = 7`, `tri_bar_g55_n57 = 1.619996`, `dl = 12.45 nm`, `Q_dis = 7,844.1`) avoids the `|n|=8,9` `M2` collapse (`dl = 1.13 nm` when `g_nmax = 9`).
   - **Corner-Guarded Optimization Requirement**: Unbuffered Nelder-Mead (`nm1a_31 = 1.624338`) and `cc25`-unchecked wide-core peaks (`nm1_22_ref = 1.612363`) pass nominal checks yet collapse to `dl = 0.84–1.16 nm` on `cc05`/`cc25`; checking `cc05` + `co05` inside every optimization step prevents false-peak drift.

3. **Two-Sided Single-Mode Corridor Mechanics & MC-Bin Artifacts**:
   - Lower wall (`M2` collapse, `dl -> 0.74–1.27 nm`) tracks `r0/a`, core widening (`dy_1_05`, `dy_2_00`, `dy_2_10`), and deep `dy_3_15` / `|n|=8,9` shifts; upper wall (`M1` cladding mode, `Q0/Q1 -> 1.84–3.64, dl -> 14.1–14.9 nm`) triggers at `lam0 >= ~443.54 nm` or `N >= 802`.
   - Evaluator v4 odd half-hundredth `a_nm` (`±0.005, ±0.015, ±0.025, ±0.035 nm`) and `0.0 -> ±0.05 nm` zero-valued `dx` perturbations (`dx_1_15`, `dx_1_35`, `dx_4_20`, `dx_5_05`) trigger discrete `~1,350–2,400` `Q_dis` drops while ideal optical metrics remain smooth.

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **FALSIFIED — "Axial-Only ($\Gamma\text{–}K$) Elliptical Extension (`Rx = 2160–2240 nm`, `Ry = 2120 nm` Preserving `|n| <= 17`) with Full `n=0..7` Barriers and Outer-Row Apodization Suppresses `Q_lat` Leakage Without Exciting the `~430 nm` Cladding Mode"**:
   - Across `Anisotropic_Mirror_And_Grading_Explorer` (`17` probes, `max_r >= 2143.5 nm`) and `Synthesis_Auditor_Lander` (`t2_ellx_2160_2120`, `t2_ellx_2240_2120`, `t2_ellx_2240_apody_p15/m15` on `m1_d288`), every extension past the `N=790` shell gap jumped `lambda0` to `428.9–431.2 nm` (`Gamma_GaN = 0.764–0.784`, `SCORE = 0.652–1.156`), while trimming inside `R <= 2120 nm` (`N = 716–766`) cut `Q_lat` and `Q_dis` (`0.815–1.449`).
2. **FALSIFIED — "Non-L3 Solid Cores (`H0`, `L1_Flared`, `L2_Flared`, `L4`, `Diamond-4`) or Pure Continuous Pitch-Graded Cavities Outperform `n=7` L3 on `Q_dis` and `Gamma_GaN >= 0.80`"**:
   - `H0` (`0.786`), `L1_Flared` (`1.296`, `Gamma = 0.783`), `L2_Flared` (`1.169`, `Gamma = 0.796`), `L4` (`1.534`, `Gamma = 0.798`), `Diamond-4` (`Q0/Q1 <= 2.92`), 0/1/2-hole $\operatorname{sech}^2$ (`0.131–1.297`), and pure $C^2$ DoG L3 (`1.557`, `Q_dis = 7,402`) all trail `n=7` L3 (`1.622585`).
3. **FALSIFIED — "Unbuffered Single-Point Peaks (`nm1a_31 = 1.624338`) Can Be Made Corner-Safe by `(a_nm, r0_nm)` Re-Centering Alone, or Downward `a_nm` Scaling at Fixed `r0/a = 0.2373` Reduces Detuning"**:
   - Re-centering `nm1a_31` (`buf_a32_r52`, `buf_a34_r51`) kept `cc05` collapsed (`dl = 1.17 nm`), and scaling `a_nm` down at `r0/a = 0.2373` (`t1_blue_a1409_r44`, `t1_blue_a1406_r36`) immediately hit `M2` (`dl = 1.02–1.09 nm`).
4. **FALSIFIED — "Closed Pre-Iter-20 Branches"**:
   - Stretched-core L3 (`dx_0_2 = 46–58`), low-fill `r0/a <= 0.230` (`N = 802–898`), uniformly widened `|n|=1,2` rows (`Vm >= 2.20`), pushing `Q_ideal > 10.5k` at fixed `Q_dis`, `t = 155 nm`, `L >= 560 nm` continuous tapers, and Epoch-3 halo (`0.010644`).
