# Empirical Learnings & Verified Facts (`LEARNINGS.md` — Curated, Cap <= 40 KB)

> **Archive & Epoch Notice**:
> - Full raw logs from Iterations 1–14 are preserved in [`eat/knowledge/raw/legacy_LEARNINGS_iters_1_to_14.md`](./raw/legacy_LEARNINGS_iters_1_to_14.md).
> - **Evaluation Epoch 1 (Iterations 1–11)** used the legacy E1–E6 ensemble (`ρ_S ≈ 0.017` vs. 3D FDTD). Claims from Epoch 1 are marked `stale` in [`HYPOTHESES.jsonl`](./HYPOTHESES.jsonl) and MUST NOT be assumed valid without re-testing under the current evaluator.
> - **Evaluation Epoch 2 (Iterations 12–13)** used `eat/eval.py` v3.0 (`ρ_S = 0.90` vs. 3D FDTD).
> - **Evaluation Epoch 3 (Iterations 14+)** activates Evaluator v3.1 with strict mode-splitting checks. Worker roles must write detailed reports to `eat/knowledge/raw/iter_<N>_<Role>.md` and structured claims to `HYPOTHESES.jsonl`.

---

## 1. Verified Empirical Observations (Epoch 3 — Evaluator v3.1 Grounded)

1. **Current Production Champion (`multiscale_transition_apodized_halo_v1`, Iteration 15 — `SCORE: 0.416487`)**:
   - **Geometry** (`eat/candidate/cavity_design.py`): Triangular lattice, `N = 661` uniform circular holes ($R_{\max} \le 2450\text{ nm}$), pitch $a = 193.65\text{ nm}$, uniform radius $r_0 = 39.28\text{ nm}$ ($2r_0 = 78.56\text{ nm} \ge 60\text{ nm}$), slab thickness $t = 150.50\text{ nm}$, elliptical scaling $\eta = 1.12$.
   - **Core & Halo Profile**:
     - Core ($r_{\text{sc}} < R_1 = 1050\text{ nm}$): $C^2$ cubic taper $u(\xi) = A_{\text{core}} \xi (1 - \xi^2)^3$ with $A_{\text{core}} = 254.00\text{ nm}$.
     - Exterior Transition Halo ($R_1 \le r_{\text{sc}} < R_2 = 1350\text{ nm}$): $C^2$ sinusoidal apodization $u(\tau) = A_{\text{halo}} \sin^3(\pi \tau)$ with $A_{\text{halo}} = 15.00\text{ nm}$.
   - **Official Eval Metrics**:
     - `SCORE = 0.416487` (**`+7.37%` breakthrough** over Iteration 14 champion `0.387891`)
     - `Vm_over_lambda_n_cubed = 4.9983` (**PASSING**: target is `[1.5, 5.0]`, unlocking $f_{vm} = 1.000$)
     - `Q_ideal = 469.49` (+12.65%), `Q_robust_sigma3 = 329.13` (+10.91%), `Q_retention = 0.7011 ≥ 0.30` (`+133.7%` safety margin)
     - `dVm_rel_sigma3nm = 0.0520 ≤ 0.20`, `cm_drift_over_a = 0.0145 ≤ 0.50` (`+97.1%` safety margin)
     - `Q0_over_Q1 = 6.240 ≥ 5.0` (`+24.8%` above target), `delta_lambda_nm = 15.297 ≥ 3.0 nm` (`+410%` margin)
     - `fft_lc_frac = 0.088669` (reduced from $0.092265$, eliminating out-of-plane radiative loss)
     - `Gamma_GaN = 0.7633`, `w_min = 86.83 nm ≥ 40.0 nm` (`+117.1%` lithographic margin), `gate_ok = True`.

2. **Historical Iteration 14 Champion (`adiabatic_c2_compact_taper_opt_v1`, `SCORE: 0.387891`)**:
   - Single-zone $C^2$ taper ($a = 193.30\text{ nm}$, $A = 257.80\text{ nm}$, $R_c = 1050\text{ nm}$, $\eta = 1.12$).
   - Achieved $Q_{\text{ideal}} = 416.76$, $Q_{\text{robust}} = 296.75$, $V_m = 4.9869$, unlocking the sub-5.0 volume basin, but suffered $9.23\%$ light-cone Fourier leakage (`fft_lc_frac = 0.092265`).

3. **Historical Iteration 13 Champion (`confinement_optimized_super_gaussian_v1`, `SCORE: 0.173643`)**:
   - Super-Gaussian ($p = 1.521$, $A = 182\text{ nm}$, $\sigma_d = 502\text{ nm}$, $a = 197.0\text{ nm}$, $N = 241$).
   - Achieved $Q_{\text{ideal}} = 1980.77$, $Q_{\text{robust}} = 1095.15$, but suffered $V_m = 22.9612$ ($-78.2\%$ volume penalty) and preserved mode degeneracy ($Q_0/Q_1 = 1.000$).

4. **Multi-Scale Transition Halos Bridge Defect-to-Mirror Impedance Mismatch**:
   - An exterior transition halo zone in $r_{\text{sc}} \in [1050, 1350]\text{ nm}$ with $C^2$ continuity ($\sin^3(\pi\tau)$) eliminates boundary step discontinuities in the second derivative at both interfaces.
   - Suppresses out-of-plane Fourier radiation into the leaky light cone (`fft_lc_frac` drops from $0.092265 \to 0.088669$), lifting $Q_{\text{ideal}}$ from $416.76 \to 469.49$ while preserving high disorder retention ($Q_{\text{ret}} = 0.7011$).

5. **Pitch-Halo Synergy and the Single-Mode Boundary**:
   - Incorporating an exterior transition halo allows expanding background lattice pitch from $a = 193.30\text{ nm} \to 193.65\text{ nm}$, enhancing cavity Bragg reflection without sacrificing single-mode operation ($Q_0/Q_1 = 6.240 \ge 5.0$, $\Delta\lambda = 15.30\text{ nm}$).
   - However, pitch expansion beyond $a \ge 193.80\text{ nm}$ causes higher-order modes to intrude into the bandgap, collapsing $Q_0/Q_1 < 5.0$.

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
- **Dead End 5 — Global Negative Displacement Halos ($A_{\text{halo}} < 0$) across $r < R_1$**:
  - Extending negative displacement into the defect core ($r < 1050\text{ nm}$) dilutes the central potential well depth ($u_{\max} \approx 55\text{ nm}$), triggering mode hollowing and inflating $V_m$ to $5.578 > 5.000$ (`SCORE = 0.288960`). Destructive phase profiles must be strictly exterior to the core.
- **Dead End 6 — Lattice Pitch Over-Expansion ($a \ge 193.80\text{ nm}$)**:
  - While expanding $a$ from $193.30 \to 193.65\text{ nm}$ increases cavity reflection, expanding beyond $193.80\text{ nm}$ pulls secondary modes into the bandgap, collapsing $Q_0 / Q_1$ from $6.24 \to 4.65 < 5.00$ and dropping SCORE from $0.416 \to 0.305$.
