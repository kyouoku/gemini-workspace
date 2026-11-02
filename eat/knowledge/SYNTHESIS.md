# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Epoch 2 Active (`surrogate_v3`, FDTD rank correlation `ρ_S = 0.90`)**:
> Prior legacy-ensemble synthesis (`Iterations 1–13`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md). Structured hypotheses with epoch tags live in [`eat/knowledge/HYPOTHESES.jsonl`](./HYPOTHESES.jsonl).

---

## 1. Current Champion & Score Decomposition (Iteration 13 — `SCORE = 0.173643`)

| Metric | Champion Value (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :--- |
| **`SCORE` (Epoch 2)** | **`0.173643`** | Maximize | Stalled in micro-tuning (`+0.43%` in iter 13) |
| **`V_m / (λ_0 / n)^3`** | **`22.9612`** | **`[1.5, 5.0]`** | **#1 Bottleneck**: `f_vm ≈ 5.0 / 22.96 = 0.218` (`-78%` penalty) and blocks the `1.25×` all-targets milestone bonus |
| **`Q_ideal` / `Q_robust` (`σ = 3 nm`)** | `1980.8` / `1095.2` | `Q_ret ≥ 0.30` (`0.553`) | Moderate; limited by disorder cliff when `max(u_r)` is pushed higher |
| **`r_cm / a` (centroid drift)** | `0.3941` | `≤ 0.50` | Passing, but close to `0.40`; deep core pinning (`p ≈ 1.5136`) lowers drift to `0.3045` |
| **`Q_0 / Q_1` & `Δλ`** | `26.41` & `13.63 nm` | `≥ 5.0` & `≥ 3.0 nm` | Wide margin (`5.3×` and `4.5×` above targets) |
| **`Γ_GaN`** | `0.7526` | `≥ 0.80` | Capped at `≤ 0.7568` under Epoch 2 model (`f_γ ≈ 0.886` fixed factor) |
| **Fabrication Gates** | `w_min = 98.36 nm`, `2r_0 = 78.4 nm`, `N = 241` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm`, `D ≤ 5 μm` | Passing with `> 95%` margin |

---

## 2. Why the Run Plateaued & Strategic Directions for Next Iterations

1. **Stop Micro-Tuning the `V_m ≈ 23` Super-Gaussian Local Optimum**:
   - The current family trades `V_m` (`≈ 23`, losing `~78%` of volume reward) for `Q_ideal ≈ 2000`. Sweeping `(A, p, σ_d, r_0)` in the third decimal place cannot fix the `V_m` regime.
   - Per `eat/task.md` Rule 5, **evaluator source files (`eat/eval.py`, `eat/evaluators/**`) are black-box**: do not fit formulas to surrogate constants; test physical geometry hypotheses via `eat_ctl.py probe --candidate <path>`.

2. **High-Leverage Direction A — Reconciling True Mode Localization (`V_m ∈ [1.5, 5.0]`) with High `Q`**:
   - Iteration 12 proved that a `C^1`-compact core taper (`u ≡ 0` outside `R_c`, quadratic small-`r` suppression) achieves `V_m = 3.62 ∈ [1.5, 5.0]` and `r_cm / a = 0.204`, which multiplies `f_vm` by **`~4.8×`**.
   - Open question for **Architect + Cross-Model Challenger (Argon)**: What smooth, fabrication-safe radial/anisotropic lattice modulation keeps `V_m ≤ 5.0` while suppressing k-space light-cone radiation (`|k_∥| < k_0`)?

3. **High-Leverage Direction B — Disorder-Immune Multi-Ring Core Pinning**:
   - Extreme-value disorder sensitivity arises when peak radial shift is concentrated on a single ring of 12 holes. Spreading the adiabatic transition across multiple rings or using a flat-top / gentler radial derivative reduces worst-seed `Δ max(u_r)` variance and stabilizes `Q_robust` and `r_cm / a`.

4. **High-Leverage Direction C — 3D FDTD Ground-Truth Checkpoint & Muse Theory Oracle**:
   - Before trusting surrogate gains beyond `0.174`, run the Iteration 13 champion (`eat/candidate/cavity_design.py`) and the compact-`V_m` candidate (`eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py`) through the 3D FDTD validation harness (`sim_runs/20261030-07-eat-fdtd-validation-harness/`).
   - Use `eat_ctl.py spawn-muse-task` at campaign boundaries to have the async Muse (Argon chat) lane derive physical upper bounds on `Q / V_m` for uniform-hole GaN (`n = 2.40`, `λ_0 = 440 nm`) cavities.
