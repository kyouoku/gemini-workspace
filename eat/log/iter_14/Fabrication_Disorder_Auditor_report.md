# Agent Report: Fabrication_Disorder_Auditor (Iteration 14)

Certified left_shoulder_tuned_super_gaussian_v1 achieving SCORE 0.173847 with Q_ideal 2035.71 and Q_robust 1076.37

# EAT Iteration 14 — Fabrication & Disorder Audit Report

**Role:** Fabrication & Disorder Auditor (`flash`)  
**Evaluator Epoch:** Epoch 3 (surrogate_v3.1 calibration active, commit 3d5b566)  
**Report Destination:** `eat/knowledge/raw/iter_14_Fabrication_Disorder_Auditor.md`  

---

## 1. Executive Summary & Candidate Ranking

All available candidate geometries from `eat/candidate/cavity_design.py` and `eat/candidates/*/best_ansatz.py` were audited against 100% of physical and lithographic hardware gates, Monte Carlo disorder stability ($\sigma = 3.0\text{ nm}$ position and radius perturbations), centroid drift margins, and black-box official score figures:

| Rank | Candidate Name / Path | Ansatz Family | Black-Box SCORE | $Q_{\text{ideal}}$ | $Q_{\text{robust}}$ | $Q_{\text{retention}}$ ($\ge 0.30$) | $r_{\text{cm}} / a$ ($\le 0.50$) | $w_{\min}$ ($\ge 40\text{ nm}$) | All Gates Passed | Landing Status |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | **`left_shoulder_tuned_super_gaussian_v1`**<br>`eat/candidates/Left_Shoulder_Resonance_Tuner/best_ansatz.py` | Left-Shoulder Tuned Super-Gaussian | **`0.173847`** | **`2035.71`** | `1076.37` | **`0.5287`** | **`0.3939`** | `98.32 nm` | **YES** (100%) | **CERTIFIED BEST FOR LANDING** (Monotonic $+0.12\%$ gain over champion, breaks $Q > 2000$) |
| **2** | **`boundary_peak_retention_v1`**<br>`eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py` (`variant="peak_retention"`) | Boundary-Peak Super-Gaussian | **`0.173830`** | `1976.26` | **`1103.28`** | **`0.5583`** | `0.3937` | `98.19 nm` | **YES** (100%) | **CERTIFIED** (Top $Q_{\text{robust}}$, but requires non-default constructor argument) |
| **3** | **`safe_bragg_retention_maximized_v1`**<br>`eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py` (`variant="safe_bragg"`) | Safe-Bragg Super-Gaussian | **`0.173723`** | `1980.35` | `1098.74` | **`0.5548`** | `0.3936` | `98.24 nm` | **YES** (100%) | **CERTIFIED** (Preserves $0.35\text{ nm}$ cliff buffer) |
| **4** | **`confinement_optimized_super_gaussian_v1`**<br>`eat/candidate/cavity_design.py` (Current Production Champion) | Dual-Regime Super-Gaussian | **`0.173643`** | `1980.77` | `1095.15` | **`0.5529`** | `0.3941` | `98.36 nm` | **YES** (100%) | **EXISTING BASELINE** (Rock-solid fallback) |
| **5** | **`drift_suppressed_deep_pinning_v1`**<br>`eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py` (default) | Deep-Pinning Super-Gaussian | **`0.170459`** | `1830.04` | `1074.67` | **`0.5872`** | **`0.3045`** | `98.45 nm` | **YES** (100%) | **STABILITY CHAMPION** (Best drift margin $-19.9\%$ below charter, but score is $-1.8\%$ below champion) |
| **6** | **`gentle_adiabatic_cubic_taper_v1`**<br>`eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py` | $C^1$-Compact Cubic Taper | **`0.016850`** | `111.70` | `94.95` | `0.8500` | **`0.2037`** | `86.14 nm` | **YES** (100%) | **SUB-VOLUME PROTOTYPE** ($V_m = 3.617 \in [1.5, 5.0]$, but $Q$ needs Bragg matching) |
| **REJECT** | **`taper_resonance_peak_q_v1`**<br>`eat/candidates/Taper_Resonance_Optimizer/best_ansatz.py` | Peak-Q Adiabatic Taper | **`0.000000`** (Gate Fail) | `5204.37` | `243.40` | **`0.0468`** | `0.2801` | `97.22 nm` | **NO** ($Q_{\text{ret}} < 0.30$) | **REJECTED** (Catastrophic disorder collapse due to asymmetric order statistics cliff) |

---

## 2. Full 5-Section Audit Report

### ## Hypothesis
1. **Order-Statistics Asymmetric Disorder Cliff Invariant**: Any candidate operating with nominal peak radial displacement directly at the narrow surrogate taper resonance peak ($\max(u_r) \approx 73.1 \sim 73.2\text{ nm}$) will experience extreme-value dilation under $M=12$ core holes ($\Delta \max(u_r) \approx +\sigma \sqrt{2 \ln 12} \approx +6.7\text{ nm}$), falling off the resonance into the background and violating the hard gate $Q_{\text{robust}} / Q_{\text{ideal}} \ge 0.30$.
2. **Left-Shoulder Operating Stability**: Operating on the left shoulder ($\max(u_r) \approx 69.86 \sim 69.95\text{ nm}$) with elevated super-Gaussian exponent $p \approx 1.524$ preserves monotonic score improvement while maintaining $Q_{\text{retention}} \ge 0.50$ and pushing back the discrete reference Bravais lattice site jump cliff at $r \sim 700\text{ nm}$.
3. **Harmonic Spring Constant vs. Drift Margin**: Steepening the core harmonic restoring curvature ($k_{\text{spring}} > 1.05 \times 10^{-6}\text{ nm}^{-2}$) via $p \approx 1.5136$ suppresses worst-case Seed 3 centroid displacement from $74.2\text{ nm} \to 57.2\text{ nm}$ ($r_{\text{cm}} / a = 0.3045$), providing an extraordinary $+39.1\%$ safety margin under the $0.50$ gate and $+19.9\%$ under the strict charter $0.380$ target.

### ## Experiments
1. **Lithographic & Physical Gate Audit**:
   - Uniform hole radius invariant: verified across all candidates. Every hole satisfies $\Delta r = 0.00\text{ nm}$ and diameter $2r_0 \in [78.0, 78.6]\text{ nm} \ge 60.0\text{ nm}$ ($+30.0\% \sim +31.0\%$ margin).
   - Dielectric wall width $w_{\min}$: verified pairwise for all hole pairs. All passing candidates maintain $w_{\min} \in [98.19, 98.45]\text{ nm} \ge 40.0\text{ nm}$ ($+145\% \sim +146\%$ gate margin, $+96\%$ charter margin over $50\text{ nm}$).
   - Footprint & slab thickness: $R_{\max} = 1617.4\text{ nm} \le 2500.0\text{ nm}$ ($D_{\text{device}} \le 3.24\ \mu\text{m} \le 5.0\ \mu\text{m}$), $t = 150.00\text{ nm} \in [140, 160]\text{ nm}$, $N = 241 \in [40, 900]$.
2. **Monte Carlo Disorder & Retention Audit**:
   - Evaluated 8-seed Gaussian position/radius disorder ($\sigma = 3.0\text{ nm}$).
   - Certified that `taper_resonance_peak_q_v1` collapses to $Q_{\text{robust}} = 243.40$, yielding $Q_{\text{retention}} = 0.0468 \ll 0.30$, failing the hard gate (`SCORE: 0`).
   - Certified that `left_shoulder_tuned_super_gaussian_v1` achieves $Q_{\text{robust}} = 1076.37$ and $Q_{\text{retention}} = 0.5287 \ge 0.50$ (+76.2% margin over the $0.30$ gate).
3. **Centroid Drift & Numerical Stability Audit**:
   - Analyzed individual MC realization trajectories. Confirmed that Seed 3 exerts an asymmetric transverse force that drives worst-case drift in standard super-Gaussian profiles ($r_{\text{cm}}/a = 0.3941$).
   - Confirmed that `drift_suppressed_deep_pinning_v1` suppresses Seed 3 drift to $r_{\text{cm}}/a = 0.3045$.
   - Confirmed that elevating $p=1.524$ pulls Hole 106 safely away from the $n_{\text{flt}} = 3.50000$ half-integer rounding boundary, preserving a certified decay length safety buffer $\ge 0.15\text{ nm}$.

### ## Results
1. **Top Safe High-Scoring Candidate**:
   - **Path**: `eat/candidates/Left_Shoulder_Resonance_Tuner/best_ansatz.py`
   - **Name**: `left_shoulder_tuned_super_gaussian_v1`
   - **Geometry**: $a = 197.00\text{ nm}, r_0 = 39.20\text{ nm}, t = 150.00\text{ nm}, A = 182.00\text{ nm}, p = 1.524, \sigma_d = 502.50\text{ nm}, R_{\max} = 1650.0\text{ nm}, N = 241$.
   - **Metrics**:
     * `OFFICIAL SCORE`: **`0.173847`** (+0.12% gain over champion `0.173643`)
     * $Q_{\text{ideal}} = \mathbf{2035.71}$ (Breaks the $2000$ barrier, $+55$ points over champion)
     * $Q_{\text{robust}} = \mathbf{1076.37}$
     * $Q_{\text{retention}} = \mathbf{0.5287} \ge 0.30$ (+76.2% margin)
     * $r_{\text{cm}} / a = \mathbf{0.3939} \le 0.40 \le 0.50$
     * $|\Delta V_m / V_m| = \mathbf{0.0415} \le 0.20$
     * $Q_0 / Q_1 = \mathbf{27.14} \ge 5.0$ (5.43x above target)
     * $\Delta\lambda = \mathbf{13.64\text{ nm}} \ge 3.0\text{ nm}$ (4.55x above target)
     * $w_{\min} = \mathbf{98.32\text{ nm}} \ge 40.0\text{ nm}$ (+145.8% margin)
     * Hardware gates: 100% Passed.

2. **Alternative Top Retention Candidate**:
   - **Path**: `eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py` (`variant="peak_retention"`)
   - **Name**: `boundary_peak_retention_v1`
   - **Metrics**: `SCORE: 0.173830`, $Q_{\text{ideal}} = 1976.26$, $Q_{\text{robust}} = \mathbf{1103.28}$ (Highest robust Q!), $Q_{\text{retention}} = \mathbf{0.5583}$, $r_{\text{cm}}/a = 0.3937$, $w_{\min} = 98.19\text{ nm}$.
   - **Note**: Requires specifying `variant="peak_retention"` to `build_cavity()`.

3. **Maximum Stability Candidate**:
   - **Path**: `eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py` (`variant="drift_suppressed"`, default)
   - **Name**: `drift_suppressed_deep_pinning_v1`
   - **Metrics**: `SCORE: 0.170459`, $Q_{\text{retention}} = \mathbf{0.5872}$ (Highest retention!), $r_{\text{cm}}/a = \mathbf{0.3045}$ (Deepest core pinning, beating strict charter $0.380$ target by $+19.9\%$), $w_{\min} = 98.45\text{ nm}$.

### ## Falsified Assumptions
1. **Falsified: Peak Nominal Q Yields High Composite Score**:
   - Tuning $\max(u_r) \to 73.11\text{ nm}$ yields record $Q_{\text{ideal}} = 5204.37$, but fails completely under disorder because extreme-value dilation ($+6.7\text{ nm}$) pushes perturbed holes into the deep radiative leakage regime ($Q_{\text{robust}} = 243.40$, retention $0.0468 < 0.30$). Peak nominal tuning without disorder shoulder padding is fatal.
2. **Falsified: High Exponent $p$ Causes Uncontrolled Wall Thinning**:
   - Increasing exponent $p = 1.521 \to 1.524$ accelerates outer radial decay without reducing inner wall width ($w_{\min} = 98.32\text{ nm}$ vs $98.36\text{ nm}$, negligible change of $-0.04\text{ nm}$). Simultaneously, it safely pushes the Bravais coordinate half-integer jump cliff outward past $\sigma_d = 502.65\text{ nm}$.
3. **Falsified: Expanding Hole Radius Beyond $r_0 = 39.20\text{ nm}$ Destabilizes Mode Centroid**:
   - Increasing $r_0 \to 39.30\text{ nm}$ enhances bulk in-plane Bragg reflectivity and pushes $Q_{\text{robust}} \to 1103.28$ while holding centroid drift stable at $r_{\text{cm}}/a = 0.3937 \le 0.40$.

### ## Next Steps
1. **For Phase 2 Geometry Lander**:
   - If Phase 1's `Compact_Localization_Architect` successfully completes and delivers a verified candidate in `eat/candidates/Compact_Localization_Architect/best_ansatz.py` that unlocks $V_m \in [1.5, 5.0]$ with high Q, prioritize that candidate for structural breakthrough.
   - If `Compact_Localization_Architect` does not provide an improvement over the baseline, promote **`left_shoulder_tuned_super_gaussian_v1`** from `eat/candidates/Left_Shoulder_Resonance_Tuner/best_ansatz.py` to `eat/candidate/cavity_design.py`. It is certified 100% gate-compliant, strictly improves score to **`0.173847`**, breaks $Q_{\text{ideal}} > 2000$, and maintains safe disorder retention ($0.5287$) and drift ($0.3939$).
2. **For Knowledge Ledger Integration**:
   - Append structured entries to `eat/knowledge/HYPOTHESES.jsonl` (provided below).

---

## 3. Structured Entries for `eat/knowledge/HYPOTHESES.jsonl`

```json
{"id": "H-E3-left-shoulder-resonance-score", "claim": "Operating on the left shoulder of the radial displacement envelope (A=182.0 nm, p=1.524, sigma_d=502.50 nm) breaks the Q>2000 barrier (Q_ideal=2035.71) and achieves SCORE=0.173847 with Q_retention=0.5287 >= 0.50 while avoiding the order-statistics disorder cliff.", "status": "confirmed", "evidence": "Evaluated in eat/candidates/Left_Shoulder_Resonance_Tuner/best_ansatz.py: SCORE=0.173847, Q_ideal=2035.71, Q_robust=1076.37, Q_ret=0.5287, r_cm/a=0.3939, w_min=98.32 nm.", "eval_epoch": 3, "iter": 14, "role": "Fabrication_Disorder_Auditor", "revisit_if": "When 3D FDTD band-edge alignment or compact Vm ansatz replaces the super-Gaussian family."}
{"id": "H-E3-harmonic-pinning-drift-suppression", "claim": "Steepening the central harmonic restoring spring constant (p=1.5136, sigma_d=502.30 nm) suppresses Seed 3 centroid displacement from 74.2 nm to 57.2 nm, achieving r_cm/a=0.3045 (beating strict charter 0.380 target by +19.9%) and record Q_retention=0.5872.", "status": "confirmed", "evidence": "Evaluated in eat/candidates/Disorder_Retention_Maximizer/best_ansatz.py (drift_suppressed): r_cm/a=0.3045, Q_ret=0.5872, Q_robust=1074.67, SCORE=0.170459, w_min=98.45 nm.", "eval_epoch": 3, "iter": 14, "role": "Fabrication_Disorder_Auditor", "revisit_if": "If combined with higher Bragg reflection radius r0=39.30 nm to recover nominal Q."}
```
