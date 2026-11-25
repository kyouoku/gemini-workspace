# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Current Champion & Score Decomposition (Iteration 19 — `SCORE = 1.604009`)

| Metric | Iter 18 Champion | Iter 19 Phase 1 (`Architect`) | Iter 19 Champion (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `1.590301` | `1.598747` | **`1.604009`** | Maximize | **`+0.862%` over Iter 18** (`+0.329%` over Phase 1) |
| **`Q_ideal`** | `9,852.97` | `10,066.34` | **`9,665.13`** | `5e4–2e5` | **`Q_rad = 29,410.4`**, **`Q_lat = 14,396.1`** (both below Iter 18 `Q_rad = 37.6k`) |
| **`Q_robust` (`σ = 3 nm`)** | `4,190.56` | `4,319.87` | **`4,259.95`** | `≥ 1.5e4` | **Implied `Q_dis = 7,617.3` (`+4.46%` over Iter 18 `7,291.9`)** |
| **`Q_retention`** | `0.4253` | `0.4291` | **`0.4408`** | `≥ 0.30` | **PASS** (`+46.9%` margin; `≥ 0.3613` across all 37 checks) |
| **`V_m / (λ_0 / n)^3`** | `2.0441` | `2.0282` | **`2.0488`** | `[1.5, 5.0]` | **SOLVED**: Centered inside `[1.5, 5.0]` |
| **`dVm_rel` / `cm_drift/a`** | `0.0786` / `0.2307` | `0.0661` / `0.2265` | **`0.0748` / `0.2316`** | `≤ 0.20` / `≤ 0.50` | **PASS**: Cleanly inside gates across all 37 checks |
| **`Q_0 / Q_1` & `Δλ`** | `17.245` & `11.713 nm` | `18.645` & `11.315 nm` | **`17.660` & `11.563 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **37/37 CLIFF-FREE**: `Δλ ∈ [11.463, 11.659]`, `Q_0/Q_1 ∈ [16.961, 18.373]` |
| **`λ_0` (`detuning`)** | `441.804` (`1.804 nm`) | `443.209` (`3.209 nm`) | **`443.307` (`3.307 nm`)** | `440.0 nm` | Centered inside `[443.03, 443.55] nm` single-mode corridor |
| **`Γ_GaN`** | `0.8074` | `0.8071` | **`0.8072`** | `≥ 0.80` | **PASS**: `[0.8068, 0.8074]` across all 37 checks |
| **Fabrication & Trust Region** | `w_min = 48.93 nm` | `w_min = 50.26 nm` | **`w_min = 51.21 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 66.98 nm`, `t = 160 nm`, `R_max = 2119.754 nm` `±4.785 nm`, `in_domain`) |

---

## 2. Verified Evaluator v4 Frontier & Iteration 19 Paradigm Shift

1. **Plateau Diagnosis Resolved (`Q_dis` Ceiling Broken, `L4` & Low-Fill `N>790` Falsified)**:
   - Iteration 19 proved via Challenger inversion (`1/Q_robust = 1/Q_ideal + 1/Q_dis`) and controlled sweeps that pushing `Q_ideal` alone at fixed `Q_dis ~ 7,292` lowers `Q_retention` and `SCORE`. Simultaneously, direct $C_{2v}$ tests falsified Challenger Prescriptions 1 & 2 (`L4`: `Q_dis <= 6,113`, `SCORE = 1.5335` best; stretched L3 `dx_0_2 = 46..58`: `Q_dis` dropped `7,567 -> 5,250`; low-fill `N = 856–886`: `Gamma_GaN <= 0.782`, `dl <= 3.26 nm`).
2. **Promoted Family — Window-Centered Disorder-Shielded $C_{2v}$ `n=7` L3 (`shielded_c2v_n7_l3_v2`, `SCORE = 1.604009`)**:
   - Synthesizes Phase 1's disorder-shielded elevated-fill core (`Disorder_Shielded_Cavity_Architect/best_ansatz.py`, `SCORE = 1.598747`, `Q_dis = 7,567.3`) with unlocked `n=3..7` outer-barrier/transition-shell shaping (`dx_3_05=0.297`, `dy_3_05=-0.288`, `dy_3_25=0.410`, `dy_3_35=-2.924`, `dy_4_20=-3.633`, `dy_5=(-3.699,-3.699,-2.743,-0.5)`, `dy_6=(-1.7,-1.7,-1.2)`, `dy_7=(-0.7,-0.8,-0.7)`), expanded `dy_2_30 = 4.337 nm`, and centered `(a = 141.30 nm, r0 = 33.49 nm)` inside the `[443.03, 443.55] nm` two-sided single-mode corridor (`37/37` audit pass).
3. **Orthogonal Pareto Benchmarks Retained**:
   - `c2v_scaled_deep_n7_l3_v1` (`1.590301`, `Q_rad = 37,638`, `detuning = 1.804 nm`), `deep_c2v_qrad_robust_v1` (`1.587150`, `Q_rad = 40,337`), `High_Q_Robust_Architect/best_ansatz.py` (`1.500888`, `Q_ret = 0.4719`), and `Envelope_Topology_Architect/best_ansatz.py` (`1.037057`, `Q_ret = 0.8644`, `TR = boundary`).

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 20

1. **Bottleneck 1 — Recovering `Q_rad` (`29.4k -> 38k–45k`) & `Q_lat` (`14.4k -> 17k–20k`) ON TOP of `Q_dis >= 7,620–7,800`**:
   - `shielded_c2v_n7_l3_v2` achieved `1.604009` with `Q_rad = 29,410` and `Q_lat = 14,396` (significantly below Iter 18's `Q_rad = 37,638` and `CSL3`'s `Q_lat = 21,260`). Lifting `Q_ideal` from `9,665` to `11,000–12,500` **while preserving `Q_dis >= 7,620–7,750`** (so `Q_ret >= 0.40–0.43` and `Q_robust >= 4,500–4,800`) is the clearest path to `SCORE >= 1.62–1.65+`.
2. **Bottleneck 2 — Widening the `[443.03, 443.55] nm` Two-Sided Mode Corridor & Reducing `3.31 nm` Detuning**:
   - Currently `shielded_c2v_n7_l3_v2` sits in a `~0.52 nm` clean spectral corridor (`[443.03, 443.55] nm`), preventing downward pitch scaling toward `440.0 nm`. Co-optimizing `(dy_1, dy_2, dy_2_30, dy_4, dy_5)` explicitly against *both* the lower `M2` crossing (`dl < 10 nm`) and the upper competing mode (`Q0/Q1 < 10`) can widen this window and shift `lambda0` toward `441–442 nm`.
3. **Bottleneck 3 — Full-Wave 3D FDTD (Meep) & Out-of-Sample $\sigma = 3\text{–}5\text{ nm}$ Verification**:
   - Benchmark `shielded_c2v_n7_l3_v2` (`1.604009`) against `c2v_scaled_deep_n7_l3_v1` (`1.590301`) and `sech_soliton_phase_slip_x_v1` (`1.037057`) in 3D FDTD and multi-seed $\sigma = 3\text{–}5\text{ nm}$ MC to decouple physical robustness from Evaluator v4's odd-half-hundredth MC bins.
