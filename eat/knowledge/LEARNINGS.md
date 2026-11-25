# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Evaluator Epoch Notice**:
> - **Evaluator v4 Active (Epochs 4–7, Iterations 16+)**: First-principles 2.5D PML Maxwell eigensolver (`ng = 201`) + 3D Green's function radiation + hybrid Monte Carlo disorder (`sigma = 3 nm`) + trust-region/convergence checks.
> - **Historical Epochs 1–3 (Iterations 1–15, Unverified for v4)**: Archived in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md). Epoch-3 optimal geometries (`0.416487` in v3.1) score `0.010644` under v4.
> - Structured hypotheses with `eval_epoch` tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Verified Empirical Observations (Evaluator v4 Grounded)

1. **Iteration 17 Promoted Champion (`c2v_multi_hole_6ax_l3_v1`, `eat/candidate/cavity_design.py` — `SCORE = 1.572325`)**:
   - **Architecture**: Cliff-buffered 6-hole axial & alternating-sign $C_{2v}$ multi-hole tapered L3 cavity (`N = 790`, `R_max = 2100.0 nm`, `a = 140.12 nm`, `r0 = 32.65 nm` / `2r0 = 65.30 nm`, `r0/a = 0.2330`, `t = 160.0 nm`).
   - **Multi-Shell $C_{2v}$ Orbit & 6-Hole Axial Displacements**:
     - Axial $\Gamma\text{–}K$ (`n = 0, |m| = 2..7`): `(dx_0_2..7) = (41.8, 16.1, 10.345, 7.67, 0.7, 0.42) nm`.
     - Core widening (`|n| = 1, 2`): `dy_1 = (8.025, 5.325, 7.9, 0.0) nm`, `dx_1 = (-0.61875, 0.0, -1.975, 0.0) nm`; `dy_2 = (5.4, 5.85, 7.92, 5.5) nm`, `dx_2 = (0.0, 2.7, 0.0, 0.0) nm`.
     - Alternating-sign transverse barrier compression (`|n| = 3, 4`): `dy_3 = (1.2, -9.0, 1.5) nm`; `dy_4 = (-3.15, -4.5, -3.95, -0.25) nm`.
   - **Official `eat_ctl.py eval` Metrics**:
     - `SCORE = 1.572325` (**`147.72x`** over v4 baseline `0.010644`; **`+6.95%`** over Iter 16 `1.470217`).
     - `Q_ideal = 9,835.415` (`Q_rad = 32,939.432`, `Q_lat = 14,022.366`), `Q_robust_sigma3 = 4,123.610`, `Q_retention = 0.4193 >= 0.30`.
     - `Vm_over_lambda_n_cubed = 2.0151` (in `[1.5, 5.0]`), `dVm_rel_sigma3nm = 0.0574 <= 0.20`, `cm_drift_over_a = 0.1984 <= 0.50`.
     - `Q0_over_Q1 = 17.356 >= 5.0`, `delta_lambda_nm = 11.373 >= 3.0 nm`, `lambda0_nm = 441.496` (`detuning_nm = 1.496`).
     - `Gamma_GaN = 0.8071 >= 0.80` (**cleared target gate**), `w_min_nm = 49.120 >= 40.0 nm`, `max_r = 2096.746 nm <= 2500.0 nm`, `in_domain` (`ood = 0.0`), `solver_converged = true`.
   - **14-Point Neighborhood Audit**: All 14 perturbations (`r0 ± 0.03`, `a ± 0.03`, `dy_1_05 ± 0.3`, `dy_2_10 ± 0.3`, `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`, `dx_2_20 ± 0.8`) preserve `delta_lambda >= 11.254 nm` and `SCORE = 1.522404–1.572676` (12/14 in `1.5718–1.5727`).

2. **Individual $C_{2v}$ 2D Orbit Breaking & Alternating Transverse Barrier Physics**:
   - Activating previously unshifted core orbits (`(2.5a, y1)` at `dx=-1.975, dy=7.90`; `n=2` `dx_2_10=+2.70`, `dy_2_00..30=5.4..7.92`) and pulling outer core rows $n=3,4$ inward (`dy_3_15 = -9.0`, `dy_4_00..20 = -3.15..-4.5`) raises `Q_rad` by `2.36x` (`13,936 -> 32,939`), boosts `Q0/Q1` (`12.81 -> 17.36`), widens `delta_lambda` (`9.65 -> 11.37 nm`), and lifts `Gamma_GaN` above `0.80` (`0.8071`).

3. **Shell-Gap Cutoff Centering (`R_max = 2100.0 nm`) & 6-Hole Axial Synthesis**:
   - At `a = 140.07–140.12 nm`, `r0 = 32.58–32.65 nm`, the `N = 790` outer shell ends at `2095.88–2096.75 nm` and the `N = 791+` shell begins at `2105.37–2106.10 nm` (`9.49 nm` radial shell gap). Using `R_max = 2096.0 nm` caused `+0.03 nm` pitch shifts to delete outer holes (`SCORE` dropped `1.5687 -> 1.4883`); centering at `R_max = 2100.0 nm` eliminates this artifact (`1.572326` at `a + 0.03`).
   - Adding a 6th axial taper hole (`dx_0_7 = 0.42 nm`, `~0.003a`) lifts `SCORE` (`1.568716 -> 1.569661`), `Q_robust`, and `Q_retention`.

4. **Windowed Exponential Bloch-Tail L3–L5 Hybrid (`High_Q_Robust_Architect/best_ansatz.py` — `SCORE = 1.500888`)**:
   - Replaces hard 4-row box truncation with `exp(-|x0|/665) * exp(-(x0/1230)^4)` across 5 rows (`|n|=1..5`) + 6-hole continuous axial taper (`s1..6 = 0.318..0.003a`, `a = 140.20 nm`, `r0 = 32.525 nm`, `t = 160 nm`).
   - Achieves top L3 disorder retention (`Q_retention = 0.4719`), lowest `dVm_rel` (`0.0489`), `cm_drift/a = 0.1952`, `Gamma_GaN = 0.8001`, and smooth neighborhood stability (`1.5006–1.5012` across `r0/a ± 0.03 nm`), though lower `Q_ideal` (`7,495.4`) and `Q_robust` (`3,537.3`).

5. **Orthogonal Family Benchmark — Anisotropic `sech` Phase-Slip Soliton (`Envelope_Topology_Architect/best_ansatz.py` — `SCORE = 1.037057`)**:
   - `a = 211.5 nm`, `r0 = 35.725 nm` (`r0/a = 0.1689`), `N = 451`: `Q_retention = 0.8644`, `dVm_rel = 0.0146`, `cm_drift/a = 0.0379`, `w_min = 128.13 nm`, `Q0/Q1 = 12.553`, `Q_ideal = 1,019.7`, `TR = boundary` (`ood = 0.249`).

---

## 2. Falsified Assumptions & Dead Ends (Evaluator v4)

1. **Unbuffered `Multi_Hole_C2v_Optimizer/best_ansatz.py` (`SCORE = 1.572275`) Is Safe to Promote Directly**:
   - **Falsified**: `9/14` sub-nanometer perturbations around the unbuffered peak (`r0 + 0.008`, `a - 0.015`, `dy_4_00 - 0.5`, `dy_4_20 - 0.5`, `dy_4_30 ± 0.5`, `dx_2_10 - 0.8`, `dx_2_20 ± 0.8`, `dx_1_35 - 1.0`) collapsed `delta_lambda` from `11.42 nm` to `0.558–0.777 nm` (`SCORE = 0.545–0.652`). Buffering `dy_3_15, dy_4_*` and `R_max = 2100.0` eliminated all 9 cliffs while beating the peak (`1.572325`).
2. **Zero-Detuning Pitch Downscaling (`a <= 140.00 nm`) on the Widened $C_{2v}$ Core Preserves Single-Mode FSR**:
   - **Falsified**: Lowering `a` to `140.00 nm` (`lam = 441.13`) or `139.96 nm` (`lam = 440.98`) without reducing `dy_1` crosses a secondary mode, collapsing `delta_lambda` to `0.669–0.673 nm` (`SCORE = 0.624–0.625`).
3. **Anisotropic Outer-Mirror Envelopes (Ellipses, Stadiums, Superellipses, Hexagons, `R_max >= 2105 nm`) Improve `Q_lat`**:
   - **Falsified (18 probes)**: Extending `max_r` past `~2100 nm` or distorting the circular `N = 790` shell boundary consistently lowers `Q_lat` (`18,001 -> 4,550–16,457`) or collapses `delta_lambda` (`< 2.1 nm`) due to PhC-to-slab edge-mode coupling.
4. **Unwindowed Exponential Bloch-Tail Decay at `L_x >= 560 nm` or `|n|=1,2` Smooth `dx` Shifts**:
   - **Falsified**: Without quartic outer cutoff `exp(-(x0/X_cut)^4)` (`X_cut = 1150–1230 nm`), `L_x >= 560 nm` forms a peripheral cladding mode (`Q_lat = 994`, `cm_drift/a = 1.206`, `SCORE = 0.0068`). Adding smooth `dx` to `|n|=1,2` rows in the continuous exponential family hurts `Q_retention` (`0.447 -> 0.399`).
5. **In-Domain Pinned `L5`/`L7`/`W0.92`, Coupled Photonic Molecules (`L1-L1`/`L2-L2`), H0 Shifted Pockets, & In-Domain `tanh * sech` Solitons**:
   - **Falsified**: `L5/L7/W0.92` and photonic molecules suffer `delta_lambda <= 2.75 nm` or `Q0/Q1 <= 3.14` and `cm_drift/a >= 0.77`. H0 shifted cavities have `cm_drift/a ~ 0.05` and `Q_ideal ~ 10.3k` but fail `Vm >= 1.50` (`1.18–1.45`) and `Gamma_GaN >= 0.80` (`0.674–0.699`). In-domain `tanh * sech` solitons (`r0/a >= 0.20`) excite multi-mode longitudinal pockets (`Q0/Q1 <= 1.52`, `delta_lambda <= 2.39 nm`).
6. **Legacy Epoch-3 Regime (`a = 193.65 nm`), Corner-Split `dy1` + `dx1_corner = ±2.5 nm`, & Period-`2a` Bichromatic Modulation**:
   - **Falsified**: Epoch-3 radial halo scores `0.010644` under v4; 2-parameter corner splits drop `Q_retention` (`0.455 -> 0.399`); period-`2a` folds zone-edge modes into $\Gamma$ (`Q_rad = 97`).
