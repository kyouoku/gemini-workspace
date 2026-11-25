# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**:
>   - Epoch 1 (Iters 1–11, legacy E1–E6 ensemble) and Epoch 2–3 (Iters 12–15, `surrogate_v3` / `v3.1`) are preserved in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).
>   - **Warning**: Epoch-3 optimal geometries (`SCORE = 0.416487` in v3.1) score only `0.010644` under Evaluator v4 due to severe blue detuning (`lambda0 = 411.94 nm`), lateral leakage (`Q_lat = 159.1`), and mode delocalization (`Vm = 25.89`). Do NOT extrapolate Epoch-3 parameter optima to v4.
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 16 Promoted Champion (`bandgap_tapered_l3_5x4y_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.470217`)**:
   - **Architecture**: Bandgap-centered discrete L3 defect (`3` missing central holes along $\Gamma\text{–}K$) on a uniform-hole triangular GaN lattice (`N = 790`, $R_{\max} = 2096.0\text{ nm}$, pitch $a = 140.00\text{ nm}$, uniform hole radius $r_0 = 32.35\text{ nm}$ / $2r_0 = 64.70\text{ nm}$, fill ratio $r_0/a = 0.2311$, slab thickness $t = 160.0\text{ nm}$).
   - **5-Hole Axial & 4-Row Transverse Apodization**:
     - Axial $\Gamma\text{–}K$ outward shifts ($n = 0$, $|m| = 2\dots 6$): $(s_1, s_2, s_3, s_4, s_5) = (0.275, 0.105, 0.038, 0.014, 0.005)\,a$.
     - Transverse outward $y$-shifts ($|n| = 1\dots 4$, $|x_0| \le (1.1 + 0.5|n|)a$): $(dy_1, dy_2, dy_3, dy_4) = (7.2, 2.8, 1.2, 0.45)\text{ nm}$.
   - **Official `eat_ctl.py eval` Metrics**:
     - `SCORE = 1.470217` (**138.13x** over Evaluator v4 baseline `0.010644`; `+0.14%` over Phase 1 best `1.468183`).
     - `Q_ideal = 7829.156` (`Q_rad = 13935.63`, `Q_lat = 17866.974`), `Q_robust_sigma3 = 3615.621`, `Q_retention = 0.4618 >= 0.30`.
     - `Vm_over_lambda_n_cubed = 1.9496` (inside `[1.5, 5.0]`), `dVm_rel_sigma3nm = 0.0507 <= 0.20`, `cm_drift_over_a = 0.2086 <= 0.50`.
     - `Q0_over_Q1 = 12.807 >= 5.0`, `delta_lambda_nm = 9.651 >= 3.0 nm`, `lambda0_nm = 440.538` (`detuning_nm = 0.538`).
     - `Gamma_GaN = 0.7993` (just `0.0007` below `0.80`), `w_min_nm = 51.500 >= 40.0 nm`, `max_r = 2094.679 nm <= 2500.0 nm`.
     - `trust_region_status = "in_domain"` (`ood_distance = 0.0`), `solver_converged = true`.

2. **Evaluator v4 Baseline — Legacy Epoch-3 Champion (`multiscale_transition_apodized_halo_v1` — `SCORE = 0.010644`)**:
   - `a = 193.65 nm`, `r0 = 39.28 nm`, `t = 150.50 nm`, `N = 559`, $C^2$ radial halo.
   - Under v4: `lambda0 = 411.938 nm` (`detuning = 28.062 nm`), `Q_ideal = 125.34` (`Q_rad = 590.96`, `Q_lat = 159.08`), `Vm = 25.893`, `Q0/Q1 = 1.265`, `Gamma_GaN = 0.6409`.

3. **TE Bandgap Centering & Low Fill-Factor Physics ($a \approx 139.8\text{–}140.2\text{ nm}$, $r_0/a \approx 0.225\text{–}0.240$, $t = 160\text{ nm}$)**:
   - Under 2.5D PML Maxwell for GaN ($n = 2.40$, $\lambda_0 = 440\text{ nm}$), centering the L3 defect inside the TE bandgap requires $a \approx 139.8\text{–}152\text{ nm}$ depending on $r_0/a$ (`Q_lat` jumps $>100\times$ from `159` to `17,867–180,936`).
   - Maximum slab thickness $t = 160.0\text{ nm}$ and reduced air-fill ($r_0/a \approx 0.231$, vs. `0.289`) increase vertical dielectric confinement from `0.731` to `0.799–0.802` and raise `Q_rad` from `6,752` to `13,936` while staying `in_domain` (`ood_distance = 0.0`).
   - `Bandgap_Localization_Explorer/l3_v8_best2.py` (`SCORE = 1.460984`) and `c9_dy80_a13972.py` (`SCORE = 1.459201`) experimentally proved `Gamma_GaN = 0.8001 >= 0.80` is achievable in v4.

4. **5-Hole Axial & 4-Row Transverse L3 Apodization Synergy**:
   - Extending the L3 axial taper from 4 holes (`best_ansatz.py` Phase 1) to 5 holes (`s5_frac = 0.005`) consistently improves $\sigma = 3\text{ nm}$ mode-volume stability (`dVm_rel` drops from `0.0840 -> 0.0499–0.0507`) without hurting $Q$ or $V_m$.
   - Increasing core transverse widening from `dy1 = 6.6 -> 7.2 nm` (`dy2 = 2.8, dy3 = 1.2, dy4 = 0.45 nm`) lifts `Q_rad` (`13,610 -> 13,936`), `Q_retention` (`0.4545 -> 0.4618`), and `SCORE` (`1.468183 -> 1.470217`).

5. **Orthogonal Family Benchmark — Anisotropic `sech` Phase-Slip Soliton (`Envelope_Topology_Architect/best_ansatz.py` — `SCORE = 1.037057`)**:
   - Analytic `sech((x0 - 0.5a)/650) * sech(y0/325)` localized $\tanh$ phase-slip (`a = 211.5 nm`, `r0 = 35.725 nm`, `r0/a = 0.1689`, `dy_fac = -0.096`, `N = 451`) achieves exceptional disorder resilience (`Q_retention = 0.8644`, `dVm_rel = 0.0146`, `cm_drift/a = 0.0379`, `w_min = 128.13 nm`, `Q0/Q1 = 12.553`), though lower ideal $Q$ (`1019.7`) and `TR = boundary` (`ood = 0.249`).

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **Legacy Epoch-3 Lattice Regime ($a \approx 193.65\text{ nm}$, Continuous Radial Halo)**:
   - **Falsified**: Blue-detuned (`411.94 nm`), laterally leaky (`Q_lat = 159.1`), delocalized (`Vm = 25.89`), scoring `0.010644` under v4.
2. **Width-Modulated Waveguides (`hetero_a160_w082`) and Non-L3 Defects (`H1`, `L4`, `L5`)**:
   - **Falsified**: `hetero_a160_w082` hits `Q_ideal = 21,617` but fails disorder (`Q_ret = 0.1407 < 0.30`, `cm_drift/a = 0.896 > 0.50`, `SCORE = 0.2953`). `H1` is over-localized (`Vm = 0.915 < 1.5`, `SCORE = 0.1696`); `L4` lacks single-mode suppression (`Q0/Q1 = 3.037 < 5.0`, `SCORE = 0.6283`); `L5` drifts under disorder (`cm_drift/a = 0.998`, `Q_ret = 0.255`, `SCORE = 0.2481`).
3. **Extended Transverse `sech` Taper on L3 (`c6_sech_l3_hybrid.py`) & Outer-Mirror Radial Chirps (`l3_v7_f.py`)**:
   - **Falsified**: Applying smooth transverse shifts beyond the localized 4-row core (`|n| >= 1` everywhere) or negative outer-mirror chirps creates shallow peripheral/cladding mode traps that collapse `delta_lambda` (`0.089 nm` in `c6`, `2.030 nm` in `l3_v7_f`) and trigger `cm_drift/a = 1.058`, collapsing score (`0.033474` and `0.899235`).
4. **Corner-Differentiated `dy1_mid != dy1_corner` + `dx1_corner` Shifts (`c2_corner_out`, `c3_corner_in`)**:
   - **Falsified (for simple 2-parameter splits)**: While raising `Q_rad` (`15,610–15,614`), splitting `dy1_mid` vs `dy1_corner` with `dx1_corner = ±2.5 nm` degraded `Q_retention` (`0.455 -> 0.399`), increased `cm_drift/a` (`0.209 -> 0.292`), and lowered `SCORE` (`1.4188`).
5. **Over-Large Circular Cutoff ($R_{\max} \ge 2120\text{ nm}$), Hexagonal Mirror Boundaries (`l3_hex15/16`), or Excess $y$-Widening (`dy1 >= 7.5–8.0 nm`)**:
   - **Falsified**: `R_max >= 2170 nm` induces boundary disorder hopping (`cm_drift/a = 0.62–0.65`), hexagonal boundaries lower `Q_lat` (`7,563–8,101` vs `17,867–19,262`), and pushing `dy1 = 8.0 nm` (`c9`) drops `Q_lat` (`15,927`) and `SCORE` (`1.4592`).
6. **Pitch Reduction Below $a \le 139.65\text{ nm}$ at Reduced $r_0 = 32.28\text{ nm}$ (`c10_dy76_r3228.py`)**:
   - **Falsified**: Triggers a mode-order crossing that collapses `delta_lambda` from `9.43 nm` to `1.969 nm < 3.0 nm` (`SCORE = 0.924219`).
7. **Epoch-3 $\Gamma_{\text{GaN}} \le 0.78$ Ceiling & `delta_lambda >= 3 nm` Saturation**:
   - **Falsified**: Evaluator v4 achieves `Gamma_GaN = 0.8001–0.8055` (`l3_v8_best2`, `c9`, `p20_sy370`) and rewards `delta_lambda` well above `3 nm`.
8. **Unlocalized $\tanh$ Phase Slips, Positive $y$-Stretch (`dy_fac > 0`), and Period-$2a$ Bichromatic Modulation**:
   - **Falsified**: Unlocalized $\tanh$ leaves a leaky $y=0$ shear channel (`Q_rad <= 194`); `dy_fac <= -0.10` triggers a band-edge delocalization cliff (`Vm = 76.6`); period-$2a$ folds zone-edge modes into $\Gamma$ (`Q_rad = 97`).
