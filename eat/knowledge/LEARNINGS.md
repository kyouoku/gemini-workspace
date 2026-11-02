# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Epoch Notice**:
> - Full raw logs from Iterations 1–14 are preserved in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md).
> - **Evaluation Epoch 1 (Iterations 1–11)** used the legacy E1–E6 ensemble (`ρ_S ≈ 0.017` vs. 3D FDTD). Claims from Epoch 1 are marked `stale` in [`HYPOTHESES.jsonl`](./HYPOTHESES.jsonl) and MUST NOT be assumed valid without re-testing under the current evaluator.
> - **Evaluation Epoch 2 (Iterations 12+)** uses `eat/eval.py` v3.0 (`ρ_S = 0.90` vs. 3D FDTD). Worker roles must write detailed reports to `eat/knowledge/raw/iter_<N>_<Role>.md` and structured claims to `HYPOTHESES.jsonl`.

---

## 1. Verified Empirical Observations (Epoch 2 — Evaluator v3.0)

1. **Epoch 1 → Epoch 2 Transition (Why Multi-Conduit Designs Delocalize)**:
   - The Iteration 11 legacy champion (`dual_axis_orthogonal_conduit_ay820_v1`, Epoch 1 `SCORE = 0.717344`) scores **`0.020392`** under Epoch 2 (`Q_ideal = 1040.3`, `Q_robust = 191.0`, `Q_retention = 0.1836 < 0.30`, `V_m = 22.53`, `r_cm / a = 5.02 >> 0.50`).
   - *Physical cause*: Deep inward peripheral conduits (`A_out ≈ -96 nm` at `r ≈ 1450 nm`) create a peripheral hole-rarefaction trough whose effective potential well is deeper than the core well, causing the fundamental mode to hop to the periphery under `σ = 3 nm` disorder.

2. **Current Production Champion (`confinement_optimized_super_gaussian_v1`, Iteration 13 — `SCORE: 0.173643`)**:
   - **Geometry** (`eat/candidate/cavity_design.py`): Uniform hexagonal lattice with central hole retained, `N = 241` circular holes (`R_max ≤ 1650 nm`), pitch `a = 197.00 nm`, uniform hole radius `r_0 = 39.20 nm` (`2r_0 = 78.40 nm ≥ 60 nm`), slab thickness `t = 150.00 nm`, and radial super-Gaussian shift `u_r(r) = A (r/σ_d) exp(-(r/σ_d)^p)` with `A = 182.00 nm`, `p = 1.521`, `σ_d = 502.00 nm` (`max(u_r) = 69.86 nm`).
   - **Official Eval Metrics**:
     - `Q_ideal = 1980.77`, `Q_robust_sigma3 = 1095.15`, `Q_retention = 0.5529 ≥ 0.30`
     - `Vm_over_lambda_n_cubed = 22.9612` (**penalized**: target is `[1.5, 5.0]`)
     - `dVm_rel_sigma3nm = 0.0415 ≤ 0.20`, `cm_drift_over_a = 0.3941 ≤ 0.50`
     - `Q0_over_Q1 = 26.41 ≥ 5.0`, `delta_lambda_nm = 13.63 ≥ 3.0`, `Gamma_GaN = 0.7526`
     - Fabrication gates: `gate_ok = True`, `w_min = 98.36 nm ≥ 40.0 nm`.

3. **Order-Statistics Disorder Sensitivity Around Sharp Resonance Peaks**:
   - When `M = 12` core holes straddle the radial-displacement maximum, `σ = 3.0 nm` Gaussian position disorder shifts the sample maximum upward by `E[Δ max(u_r)] ≈ σ √(2 ln 12) ≈ +6.7 nm`.
   - Candidates tuned directly to a narrow nominal Q peak (`max(u_r) ≈ 73.1 nm`, `Q_ideal ≈ 5204`) suffer catastrophic disorder collapse (`Q_robust ≈ 243`, `Q_retention = 0.047 < 0.30`). Operating on the lower-displacement shoulder (`max(u_r) ≈ 69.8–69.9 nm`) keeps perturbed realizations stable (`Q_retention ≈ 0.53–0.59`).

4. **Compact Cubic Taper Achieves True Mode-Volume Localization (`V_m ∈ [1.5, 5.0]`)**:
   - A `C^1`-compact cubic radial taper `u(ξ) = A ξ (1 - ξ^2)^2` for `ξ = r / R_c < 1` (`u ≡ 0` for `r ≥ R_c = 1100 nm`) avoids core perturbation hollowing and locks the mode volume at **`V_m = 3.617 (λ_0/n)^3 ∈ [1.5, 5.0]`** with `r_cm / a = 0.2037` and `w_min = 86.14 nm` (`eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py`), though `Q_ideal` was only `111.7` at `a = 193.8 nm`.

---

## 2. Confirmed Dead Ends & Falsified Assumptions (Epoch 2)

- **Dead End 1 — Pursuing `Γ_GaN ≥ 0.80` via `(t, r_0)` micro-tuning**:
  - Across `t ∈ [140, 160] nm` and physical hole patterns (`r_0 ≥ 30 nm`), `Γ_GaN` in Epoch 2 is bounded above by **`0.7568 < 0.80`**. Increasing `t` above `150.0 nm` slightly raises vertical confinement (`75.4%` at `t = 151.2 nm`) but expands `V_m ∝ t`, reducing net score. Keep `t = 150.0 nm`.
- **Dead End 2 — Uncompensated Outer Footprint Expansion (`R_max > 1650 nm`, `N > 241`)**:
  - Adding uncompensated outer rings beyond `R_max = 1650 nm` exposes a peripheral patch-smoothing density drop that acts as a competing trap under disorder (`r_cm / a` jumps from `0.39` to `0.60` at `N = 253`).
- **Dead End 3 — Local Knob Micro-Tuning of `(A, p, σ_d, r_0)` Around the `V_m ≈ 23` Super-Gaussian**:
  - Iterations 12 → 14 swept the same 4 knobs and gained only `+0.43%` (`0.172899 → 0.173643`, with an unlanded `0.173847` in iter 14 scratch), while leaving `V_m = 22.96` (`4.6×` above the `[1.5, 5.0]` target window). Further micro-sweeps of this local optimum have near-zero ceiling.
