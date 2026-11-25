# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md). Epoch-3 scores (`0.416487`) are unverified under v4 and score `0.010644` when evaluated with first-principles Maxwell physics.

---

## 1. Current Champion & Score Decomposition (Iteration 16 — `SCORE = 1.470217`)

| Metric | v4 Baseline (Epoch-3 Champion) | Iter 16 Champion (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `0.010644` | **`1.470217`** | Maximize | **`138.13x` breakthrough** (`+0.14%` over Phase 1 `1.468183`) |
| **`Q_ideal`** | `125.34` | **`7,829.16`** | `5e4–2e5` | **`62.5x` gain**; co-limited by `Q_rad` (`13,936`) & `Q_lat` (`17,867`) |
| **`Q_robust` (`σ = 3 nm`)** | `123.87` | **`3,615.62`** | `≥ 1.5e4` | **`29.2x` gain**; primary v4 bottleneck (`Q_ret = 0.4618`) |
| **`Q_retention`** | `0.9882` | **`0.4618`** | `≥ 0.30` | **PASS** (`+53.9%` margin above gate; sensitive to high-$Q$ core shifts) |
| **`V_m / (λ_0 / n)^3`** | `25.8932` | **`1.9496`** | **`[1.5, 5.0]`** | **SOLVED**: Locked inside target window (`13.3x` tighter) |
| **`dVm_rel` / `cm_drift/a`** | `0.0242` / `0.1442` | **`0.0507`** / **`0.2086`** | `≤ 0.20` / `≤ 0.50` | **PASS**: 5-hole taper cut `dVm_rel` by `-40%` vs 4-hole (`0.0840`) |
| **`Q_0 / Q_1` & `Δλ`** | `1.265` & `4.781 nm` | **`12.807`** & **`9.651 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **SOLVED**: Strong $C_{2v}$ L3 symmetry-breaking (`+156%` / `+222%`) |
| **`λ_0` (`detuning`)** | `411.94 nm` (`28.06 nm`) | **`440.54 nm`** (`0.54 nm`) | `440.0 nm` | **SOLVED**: Centered inside TE photonic bandgap |
| **`Γ_GaN`** | `0.6409` | **`0.7993`** | `≥ 0.80` | **NEAR GATE**: `0.0007` shy (`0.8001` reached by `l3_v8_best2` / `c9`) |
| **Fabrication & Trust Region** | `w_min = 86.8 nm`, `N = 559` | **`w_min = 51.50 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 64.70 nm`, `t = 160 nm`, `in_domain`, `ood=0`) |

---

## 2. Strategic Breakthroughs & Verified Evaluator v4 Architecture Map

1. **TE-Bandgap-Centered Discrete L3 Defect (Primary Family — `SCORE = 1.470217`)**:
   - Replacing continuous radial shifts at $a = 193.65\text{ nm}$ with a discrete 3-missing-hole L3 defect at $a = 140.00\text{ nm}$, $r_0 = 32.35\text{ nm}$ ($r_0/a = 0.2311$), $t = 160.0\text{ nm}$ aligns the cavity mode with the GaN TE photonic bandgap ($\lambda_0 = 440.54\text{ nm}$), lifting `Q_lat` by $112\times$ (`159 -> 17,867`) and locking $V_m = 1.950 \in [1.5, 5.0]$.
   - **5-Hole Axial & 4-Row Transverse Apodization**: Smooth axial shifts $(0.275, 0.105, 0.038, 0.014, 0.005)a$ paired with compact 4-row transverse widening $(7.2, 2.8, 1.2, 0.45)\text{ nm}$ (strictly truncated to $|x_0| \le (1.1 + 0.5|n|)a$) suppress light-cone radiation (`Q_rad = 13,936`) while avoiding peripheral cladding mode traps.

2. **Anisotropic `sech` Topological Phase-Slip Soliton (Orthogonal High-Retention Family — `SCORE = 1.037057`)**:
   - `Envelope_Topology_Architect/best_ansatz.py` ($a = 211.5\text{ nm}$, $r_0/a = 0.1689$, $A = 112\text{ nm}$, $w_x = 415\text{ nm}$, $\sigma_x = 650\text{ nm}$, $\sigma_y = 325\text{ nm}$, `dy_fac = -0.096`) demonstrates superior $\sigma = 3\text{ nm}$ disorder retention (`Q_retention = 0.8644`, `dVm_rel = 0.0146`, `cm_drift/a = 0.0379`) and wide wall margins (`w_min = 128.13 nm`), providing an independent high-stability baseline despite lower `Q_ideal = 1,019.7` and `TR = boundary` (`ood = 0.249`).

3. **Critical Design Boundaries Under Evaluator v4**:
   - **Tight Spatial Core Cutoff Is Mandatory**: Extended transverse/outer-mirror chirps (`c6_sech_l3_hybrid`, `l3_v7_f`) induce shallow peripheral modes that collapse `delta_lambda < 2.1 nm` and trigger `cm_drift/a > 1.0`.
   - **Shell-Matched Outer Radius ($R_{\max} \approx 2096\text{ nm}$)**: Preserves `Q_lat ~ 18k–19k` and `cm_drift/a ~ 0.21`, whereas $R_{\max} \ge 2170\text{ nm}$ or hexagonal boundaries either trigger disorder drift or reduce `Q_lat`.

---

## 3. Top Bottlenecks & Strategic Directions for Iteration 17

1. **Bottleneck 1 — Simultaneous `Q_rad` + `Q_lat` Scaling (`7.8k -> 20k+`) Without Losing `Q_retention`**:
   - Current champion is co-limited by `Q_rad = 13,936` and `Q_lat = 17,867`, with `Q_robust = 3,616` (`Q_ret = 0.4618`).
   - *Action*: Perform smooth joint optimization of the 5–6 axial hole shifts ($s_1\dots s_6$), outer mirror hole count ($N = 790 \to 860\text{–}890$ via carefully apodized outer shells rather than sharp truncation at $R_{\max}=2170$), and subtle $y$-taper curvature to break `Q_ideal > 15,000` and `Q_robust > 6,000` while maintaining `Q_ret >= 0.45`.
2. **Bottleneck 2 — Crossing `Gamma_GaN >= 0.8000` While Holding `detuning < 0.2 nm` & `SCORE > 1.50`**:
   - Champion sits at `Gamma_GaN = 0.7993` (`0.0007` below target) and `lambda0 = 440.538 nm`. Fine-tuning $(a, r_0)$ around $(139.85\text{–}139.95, 32.25\text{–}32.33)$ with `dy1 ~ 7.2 nm`—avoiding the `a <= 139.65` mode-crossing cliff (`c10`)—can simultaneously clear `Gamma_GaN >= 0.8000` and `detuning -> 0.0 nm`.
3. **Bottleneck 3 — Multi-Objective Robustness & 3D FDTD Ground-Truth Verification**:
   - Test $\sigma = 5\text{ nm}$ resilience and cross-validate both `bandgap_tapered_l3_5x4y_v1` and `sech_soliton_phase_slip_x_v1` in full-wave 3D FDTD (Meep) to verify out-of-plane `Q_rad` and `Q_lat` scaling.
