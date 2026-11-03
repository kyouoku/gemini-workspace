# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Epoch Notice**:
> - Full raw logs from Iterations 1–14 are preserved in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md).
> - **Evaluation Epoch 1 (Iterations 1–11)** used the legacy E1–E6 ensemble (`ρ_S ≈ 0.017` vs. 3D FDTD). Claims from Epoch 1 are marked `stale` in [`HYPOTHESES.jsonl`](./HYPOTHESES.jsonl) and MUST NOT be assumed valid without re-testing under the current evaluator.
> - **Evaluation Epoch 2 (Iterations 12–13)** used `eat/eval.py` v3.0 (`ρ_S = 0.90` vs. 3D FDTD).
> - **Evaluation Epoch 3 (Iterations 14+)** activates Evaluator v3.1 with strict mode-splitting checks. Worker roles must write detailed reports to `eat/knowledge/raw/iter_<N>_<Role>.md` and structured claims to `HYPOTHESES.jsonl`.

---

## 1. Verified Empirical Observations (Epoch 3 — Evaluator v3.1 Grounded)

1. **Current Production Champion (`adiabatic_c2_compact_taper_opt_v1`, Iteration 14 — `SCORE: 0.387891`)**:
   - **Geometry** (`eat/candidate/cavity_design.py`): Triangular lattice, `N = 661` uniform circular holes ($R_{\max} \le 2450\text{ nm}$), pitch $a = 193.30\text{ nm}$, uniform radius $r_0 = 39.28\text{ nm}$ ($2r_0 = 78.56\text{ nm} \ge 60\text{ nm}$), slab thickness $t = 150.50\text{ nm}$, core cutoff radius $R_c = 1050.0\text{ nm}$, elliptical scaling $\eta = 1.12$, and $C^2$-smooth cubic radial taper $u(\xi) = A \xi (1 - \xi^2)^3$ with $A = 257.80\text{ nm}$.
   - **Official Eval Metrics**:
     - `SCORE = 0.387891` (**`+123.4%` gain** over Iteration 13 champion `0.173643`)
     - `Vm_over_lambda_n_cubed = 4.9869` (**PASSING**: target is `[1.5, 5.0]`, unlocking $f_{vm} = 1.000$)
     - `Q_ideal = 416.76`, `Q_robust_sigma3 = 296.75`, `Q_retention = 0.7120 ≥ 0.30` (`+137.3%` safety margin)
     - `dVm_rel_sigma3nm = 0.0489 ≤ 0.20`, `cm_drift_over_a = 0.0140 ≤ 0.50` (`+97.2%` safety margin)
     - `Q0_over_Q1 = 7.716 ≥ 5.0` (`+54.3%` above target), `delta_lambda_nm = 14.348 ≥ 3.0 nm` (`+378%` margin)
     - `Gamma_GaN = 0.7689`, `w_min = 86.13 nm ≥ 40.0 nm`, `gate_ok = True`.

2. **Historical Iteration 13 Champion (`confinement_optimized_super_gaussian_v1`, `SCORE: 0.173643`)**:
   - Super-Gaussian ($p = 1.521$, $A = 182\text{ nm}$, $\sigma_d = 502\text{ nm}$, $a = 197.0\text{ nm}$, $N = 241$).
   - Achieved $Q_{\text{ideal}} = 1980.77$, $Q_{\text{robust}} = 1095.15$, but suffered $V_m = 22.9612$ ($-78.2\%$ volume penalty) and preserved mode degeneracy ($Q_0/Q_1 = 1.000$ under mode-splitting checks).

3. **C2-Smooth Boundary Matching Eliminates Light-Cone Scattering**:
   - Upgrading from a $C^1$ cubic taper $(1 - \xi^2)^2$ to a $C^2$ taper $(1 - \xi^2)^3$ ensures $u(R_c) = u'(R_c) = u''(R_c) = 0$.
   - Eliminates Gibbs boundary step discontinuities in the second derivative, suppressing spatial Fourier leakage (`fft_lc_frac = 0.092265`) and boosting $Q_{\text{ideal}}$ from $335.75 \to 416.76$ (+24.1%).

4. **Anisotropic Elliptical Scaling Lifts Spatial Mode Degeneracy**:
   - Hexagonal $C_{6v}$ symmetry pins orthogonal dipole modes at equal frequencies ($Q_0 \approx Q_1 \implies Q_0/Q_1 = 1.0$).
   - Elliptical core coordinate scaling ($\eta = 1.12$, $r_{\text{scaled}} = \sqrt{(x/\eta)^2 + y^2}$) splits the spatial dipoles, elevating $Q_0 / Q_1 = 7.716 \ge 5.0$ and providing wide spectral separation $\Delta\lambda = 14.35\text{ nm} \ge 3.0\text{ nm}$.

5. **Multi-Ring Pinning Eliminates the Order-Statistics Disorder Cliff**:
   - Concentrating peak displacement on a single 12-hole ring causes extreme-value noise ($\Delta u_{\max} \approx +6.7\text{ nm}$ at $\sigma = 3\text{ nm}$) to fall off sharp resonance peaks.
   - Distributing the taper smoothly across rings 1–5 with $u_{\max} = 62.69\text{ nm} < 71.5\text{ nm}$ ensures $Q_{\text{retention}} = 0.7120$ and practically zero centroid drift ($r_{\text{cm}}/a = 0.0140$).

---

## 2. Confirmed Dead Ends & Falsified Assumptions (Epoch 3)

- **Dead End 1 — Isotropic Hexagonal Symmetry ($C_{6v}$) for Micro-Oscillators**:
   - Any purely circular or 6-fold symmetric radial modulation leaves fundamental modes degenerate ($Q_0 / Q_1 = 1.0$), incurring harsh single-mode penalties and capping scores below $0.05$. Spatial symmetry-breaking (e.g. $\eta \approx 1.12$) is mandatory.
- **Dead End 2 — Micro-Tuning the Delocalized $V_m \approx 23$ Super-Gaussian**:
   - The $V_m \approx 23$ basin suffers an inescapable $-78.2\%$ volume penalty ($f_{vm} \le 0.218$). Sweeping knobs $(A, p, \sigma_d)$ in the 3rd decimal place stalled at $0.174$. True breakthroughs required escaping to the $V_m \in [1.5, 5.0]$ basin.
- **Dead End 3 — Higher-Order Polynomial Tapers ($p \ge 4$)**:
   - Increasing taper power to $p=4$ ($(1 - \xi^2)^4$) concentrates the displacement gradient too close to the origin ($\xi \approx 0.33$), causing mode hollowing and volume dilation ($V_m = 5.516 > 5.0$), reducing score to $0.314252$.
- **Dead End 4 — Pursuing $\Gamma_{\text{GaN}} \ge 0.80$ via Slab Micro-Tuning**:
   - Across $t \in [140, 160]\text{ nm}$ and physical hole patterns, vertical GaN confinement is bounded above by $\sim 0.77\text{--}0.79$. Expanding $t > 151\text{ nm}$ linearly increases mode volume $V_m \propto t$, degrading the net score.
