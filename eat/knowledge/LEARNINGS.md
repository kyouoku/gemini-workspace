# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md). Epoch-3 optimal geometries (`0.416487` in v3.1) score `0.010644` under v4.
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 18 Promoted Champion (`c2v_scaled_deep_n7_l3_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.590301`)**:
   - **Architecture**: Cross-synthesized deep $C_{2v}$ co-scaled `n=7` tapered L3 cavity (`N = 790`, `R_max = 2105.549 nm` with exact symmetric `±4.754 nm` shell-gap margin, `a = 140.386 nm`, `r0 = 32.7801 nm` / `2r0 = 65.5602 nm`, `r0/a = 0.23350`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbits (`n=0..7`)**:
     - Axial $\Gamma\text{–}K$ (`n = 0, |m| = 2..7`): `(dx_0_2..7) = (41.885637, 15.987005, 9.911125, 8.17, 0.7, 0.42) nm`.
     - Unlocked 2D core (`|n| = 1, 2`): `dy_1 = (7.30849, 6.56947, 8.012446, 0.699107) nm`, `dx_1 = (-0.917384, 0.0, -1.435268, 0.0) nm`; `dy_2 = (5.692498, 5.053654, 4.844086, 5.648926, 2.232714) nm`, `dx_2 = (0.0, 3.078807, 0.0, 0.0, 0.0) nm`.
     - Alternating transverse barrier (`|n| = 3, 4`): `dy_3 = (1.2, -11.249858, 1.5, -1.2) nm`, `dx_3_05 = 1.2 nm`; `dy_4 = (-2.515799, -5.058992, -3.9, 0.3) nm`.
     - Smooth outer transition shells (`|n| = 5..7`): `dy_5 = (-2.481166, -2.481166, -1.741816, -0.5) nm`; `dy_6 = (-1.2, -1.2, -0.84) nm`; `dy_7 = (-0.4, -0.5, -0.4) nm`.
   - **Official `eat_ctl.py eval` Metrics**:
     - `SCORE = 1.590301` (**`149.41x`** over v4 baseline `0.010644`; **`+1.143%`** over Iter 17 `1.572325`).
     - `Q_ideal = 9,852.971` (`Q_rad = 37,637.855`, `Q_lat = 13,346.994`), `Q_robust_sigma3 = 4,190.564`, `Q_retention = 0.4253 >= 0.30`.
     - `Vm_over_lambda_n_cubed = 2.0441` (in `[1.5, 5.0]`), `dVm_rel_sigma3nm = 0.0786 <= 0.20`, `cm_drift_over_a = 0.2307 <= 0.50`.
     - `Q0_over_Q1 = 17.245 >= 5.0`, `delta_lambda_nm = 11.713 >= 3.0 nm`, `lambda0_nm = 441.804` (`detuning_nm = 1.804`).
     - `Gamma_GaN = 0.8074 >= 0.80`, `w_min_nm = 48.927 >= 40.0 nm`, `max_r = 2100.795 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`, exact $C_{2v}$ symmetry, deterministic.
   - **41-Point Neighborhood, Tolerance & 5-Axis Corner Audit**: Passes `41/41` perturbations (`min delta_lambda = 11.605 nm`, `min Q0/Q1 = 16.57`, `min Gamma_GaN = 0.8069`, `min Q_ret = 0.3442`, `SCORE = [1.474077, 1.590994]`, and `[1.589430, 1.590994]` on `34/36` single-axis checks including `r0 ± 0.05 nm`, `a ± 0.05 nm`, `dy_* ± 0.3..0.5 nm`, `dx_3_05 ± 0.5 nm`, plus 5-axis `corner_cliff = 1.518382` and `corner_opp = 1.496500`).

2. **Deep $C_{2v}$ Correlated Powell + Cliff-Buffered Nelder-Mead Breakthrough (`Deep_C2v_Qrad_Robust_Optimizer/best_ansatz.py` — `SCORE = 1.587150`)**:
   - Activating frozen 2D orbits (`dx_3_05=1.20`, `dy_1_35=0.699`, `dy_2_40=2.233`, `dy_3_35=-1.20`) and `n=5, 6` transition rows at `a = 140.17 nm`, `r0 = 32.61 nm` boosts `Q_rad` by `+22.5%` (`32,939 -> 40,336.5`), `Q_robust` (`4,124 -> 4,166.7`), and `delta_lambda` (`11.37 -> 11.63 nm`), passing `42/42` combined single-axis (`26/26`) and stress/5-axis corner (`16/16`: `corner_cliff = 1.553187`, `corner_opp = 1.532441`) checks.

3. **Deeper-Bandgap `(r0/a, a)` Co-Scaling & `n=7` Matching (`Bandgap_Qlat_Scaling_Explorer/best_ansatz.py` — `SCORE = 1.584193`)**:
   - Co-scaling `(r0/a, a)` with `N = 790` shell-gap centering lifts `Q_lat` monotonically from `9,485` (`r0/a=0.230`) to `14,736` (`0.23574`, `best_ansatz.py`), `18,086` (`0.2378`, `best_7a.py`), `27,423` (`0.242`), and `55,769` (`0.260`), remaining `in_domain`.
   - Adding `n=7` (`dy_7 = -0.4, -0.5, -0.4`, `dy_5_35 = -0.5`) widens `delta_lambda` and strengthens 5-axis `corner_opp` robustness (`1.4623 -> 1.4911` on `ra=0.2335`).
   - Isolating Iter 17 $C_{2v}$ groups showed `dy_2_30 = +5.5 nm` alone drives the `Q_lat` drop (`29,703 -> 2,547` at `r0/a=0.239`), whereas `dy_3_15 = -9.0 nm` raises both `Q_lat` (`29,703 -> 31,026`) and `Q_rad` (`9,820 -> 12,982`).

4. **Shell-Gap Cutoff Centering (`N = 790`) & Earlier Pareto Benchmarks**:
   - Centering `R_max` midway inside the `~9.5 nm` radial shell gap (`R_max = 2105.549 nm` for `a=140.386, r0=32.7801` -> `±4.754 nm` margin) prevents boundary hole-drop artifacts under `±0.05 nm` pitch tolerances.
   - `High_Q_Robust_Architect/best_ansatz.py` (`SCORE = 1.500888`, `Q_ret = 0.4719`, `dVm_rel = 0.0489`, `Q_lat = 16,607.5`) and `Envelope_Topology_Architect/best_ansatz.py` (`SCORE = 1.037057`, `Q_ret = 0.8644`, `cm_drift/a = 0.0379`, `w_min = 128.13 nm`, `TR = boundary`) remain the top orthogonal stability benchmarks.

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **That Passing 18/18 Single-Axis Checks Guarantees Multi-Axis Corner Safety (`Bandgap_Qlat_Scaling_Explorer/best_ansatz.py`)**:
   - **Falsified (Iter 18 Phase 2)**: Although `Bandgap_Qlat/best_ansatz.py` (`r0/a = 0.23574`, `SCORE = 1.584193`) passed 18/18 single-axis checks, the combined 5-axis corner `band_corner_cliff` (`r0+0.025, a-0.025, dy_1_05+0.25, dy_2_10+0.25, dy_3_15-0.35`) collapsed `delta_lambda` from `12.032 nm` to `0.698 nm` (`SCORE = 0.615442`). Unbuffered peaks `best_10.py` (`1.585027`) and `nm2_best.py` (`1.589523`, only `7/18` pass) were similarly cliff-bound.
2. **That Maximizing `Q_ideal` and `Q_lat` (`> 21k`) Automatically Maximizes Evaluator v4 `SCORE`**:
   - **Falsified (Iter 18)**: `p3a_r32.55_a140.2_s1.0` lifted `Q_ideal` (`9,835 -> 13,123`), `Q_lat` (`14,022 -> 21,364`), and `Q_robust` (`4,124 -> 4,445`) with `dl = 11.76 nm`, yet `SCORE` dropped (`1.5723 -> 1.5432`) because `Q_retention` fell (`0.4193 -> 0.3387`). Pushing `r0/a >= 0.242` similarly drops `Gamma_GaN` below `0.800` (`0.7985` at `0.250`) and lowers `Q_retention` (`0.354–0.388`).
3. **That `Q_robust` Is Smooth Across Exact-Zero `dx` Steps and Odd Half-Hundredth `a_nm` Increments**:
   - **Falsified (Iter 18)**: Stepping exact-zero orbits (`dx_3_15`, `dx_2_20`, `dx_0_10`) by `±0.05 nm` triggers discrete `Q_robust` jumps (`4,123.6 -> 3,443.8/3,394.2`), and odd half-hundredth pitch shifts (`da = ±0.005, ±0.015, ±0.035 nm`) trigger discrete `Q_robust` dips (`4,190 -> 3,391–3,672`, `SCORE = 1.472–1.518`) on both `Deep_C2v` and `c2v_scaled_deep_n7_l3_v1` while `Q_ideal` and `delta_lambda` remain smooth.
4. **That Extending `dx_0_8..9` Onto `Deep_C2v`, Fixed `R_max = 2100 nm` at Higher `a_nm`, or Global Outer Radial Chirps Help**:
   - **Falsified (Iter 18)**: Adding `dx_0_8..9` onto `Deep_C2v` lowered `SCORE` (`1.587150 -> 1.585587`); fixed `R_max = 2100 nm` at `a >= 141.67 nm` drops `N` (`790 -> 766/754`, `SCORE = 1.137–1.207`); global radial chirps (`outer_dr_amp`, `chirp_amp`) collapse `delta_lambda` (`0.35–0.80 nm`) or `Q_retention` (`0.327–0.380`).
5. **Closed Pre-Iter-18 Branches (Verified Invalid / Inferior Under v4)**:
   - Unbuffered Iter 17 `Multi_Hole_C2v_Optimizer/best_ansatz.py` (`9/14` cliff collapses), uncompensated pitch downscaling (`a <= 140.0 nm` on widened core), anisotropic outer envelopes (`ellipses/stadiums/hexagons/R_max >= 2105 nm`), unwindowed `exp(-|x0|/560)` (`SCORE = 0.0068`), pinned `L5/L7/W0.92` & photonic molecules (`dl <= 2.75 nm`, `cm >= 0.77`), `H0` shifted pockets (`Vm <= 1.45`, `Gamma <= 0.699`), in-domain `tanh*sech` solitons (`Q0/Q1 <= 1.52`), corner-split `dx1` (`Q_ret = 0.399`), period-`2a` modulation (`Q_rad = 97`), and Epoch-3 halo (`0.010644`).
