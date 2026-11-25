# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md). Epoch-3 scores (`0.416487`) score only `0.010644` under v4.

---

## 1. Current Champion & Score Decomposition (Iteration 17 — `SCORE = 1.572325`)

| Metric | v4 Baseline (Epoch-3) | Iter 16 Champion | Iter 17 Champion (`cavity_design.py`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `0.010644` | `1.470217` | **`1.572325`** | Maximize | **`147.72x` over v4 baseline** (`+6.95%` over Iter 16) |
| **`Q_ideal`** | `125.34` | `7,829.16` | **`9,835.42`** | `5e4–2e5` | **`Q_rad` = `32,939.4` (`2.36x`)**; now **`Q_lat`-limited (`14,022.4`)** |
| **`Q_robust` (`σ = 3 nm`)** | `123.87` | `3,615.62` | **`4,123.61`** | `≥ 1.5e4` | **`+14.1%` over Iter 16**; still `3.64x` shy of `1.5e4` target |
| **`Q_retention`** | `0.9882` | `0.4618` | **`0.4193`** | `≥ 0.30` | **PASS** (`+39.8%` margin; trade-off vs `0.4719` in `HighQ_Robust`) |
| **`V_m / (λ_0 / n)^3`** | `25.8932` | `1.9496` | **`2.0151`** | **`[1.5, 5.0]`** | **SOLVED**: Centered inside window with safe margin |
| **`dVm_rel` / `cm_drift/a`** | `0.0242` / `0.1442` | `0.0507` / `0.2086` | **`0.0574`** / **`0.1984`** | `≤ 0.20` / `≤ 0.50` | **PASS**: Tighter centroid pinning (`-4.9%` drift vs Iter 16) |
| **`Q_0 / Q_1` & `Δλ`** | `1.265` & `4.781 nm` | `12.807` & `9.651 nm` | **`17.356`** & **`11.373 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **SOLVED**: `+35.5%` mode suppression; `14/14` cliff-free (`Δλ ≥ 11.25 nm`) |
| **`λ_0` (`detuning`)** | `411.94 nm` (`28.06 nm`) | `440.54 nm` (`0.54 nm`) | **`441.496 nm`** (`1.496 nm`) | `440.0 nm` | **HEADROOM**: Residual `1.50 nm` red detuning (held above `441.2 nm` crossing) |
| **`Γ_GaN`** | `0.6409` | `0.7993` | **`0.8071`** | `≥ 0.80` | **SOLVED**: Cleared `≥ 0.80` gate (`+0.0078` over Iter 16) |
| **Fabrication & Trust Region** | `w_min = 86.8 nm`, `N = 559` | `w_min = 51.50 nm`, `N = 790` | **`w_min = 49.12 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 65.30 nm`, `t = 160 nm`, `max_r = 2096.75 nm`, `in_domain`) |

---

## 2. Verified Evaluator v4 Architecture & Pareto Frontier Map (Epoch 7)

1. **Promoted Family — Cliff-Buffered 6-Axial-Hole $C_{2v}$ Multi-Hole L3 (`c2v_multi_hole_6ax_l3_v1`, `SCORE = 1.572325`)**:
   - Synthesizes `Multi_Hole_C2v_Optimizer`'s independent $(dx, dy)$ $C_{2v}$ orbit optimization and alternating-sign transverse barrier compression ($n=1,2$ outward `dy = +5.33..+8.03 nm`; $n=3,4$ inward `dy_3_15 = -9.00 nm`, `dy_4_00..30 = -3.15, -4.50, -3.95, -0.25 nm`) with `High_Q_Robust_Architect`'s 6th axial taper hole (`dx_0_7 = 0.42 nm`) and shell-gap-centered cutoff (`R_max = 2100.0 nm` inside `[2096.6, 2106.1] nm`).
   - Raises `Q_rad` (`13,936 -> 32,939`), clears `Gamma_GaN = 0.8071 >= 0.80`, pushes `Q0/Q1` to `17.356`, and passes **14/14** neighborhood perturbation checks (`Δλ >= 11.25 nm`, `SCORE = 1.5224–1.5727`).
2. **Smooth-Envelope High-Retention L3–L5 Hybrid (`High_Q_Robust_Architect/best_ansatz.py`, `SCORE = 1.500888`)**:
   - Windowed exponential Bloch-tail `exp(-|x0|/665) * exp(-(x0/1230)^4)` across 5 rows + 6-hole axial taper (`s1 = 0.318a..s6 = 0.003a`) achieves higher disorder retention (`Q_retention = 0.4719`), tighter volume stability (`dVm_rel = 0.0489`), higher `Q_lat` (`16,607.5`), and ultra-smooth sensitivity (`1.5006–1.5012` across `r0/a ± 0.03 nm`), though lower `Q_rad` (`13,660.8`) and `Q_robust` (`3,537.3`).
3. **Orthogonal Topological Phase-Slip Soliton (`Envelope_Topology_Architect/best_ansatz.py`, `SCORE = 1.037057`)**:
   - Anisotropic `sech` localized $\tanh$ phase-slip (`a = 211.5 nm`, `r0/a = 0.1689`, `N = 451`) remains the stability ceiling (`Q_retention = 0.8644`, `dVm_rel = 0.0146`, `cm_drift/a = 0.0379`, `w_min = 128.13 nm`), albeit at `Q_ideal = 1,019.7` and `TR = boundary` (`ood = 0.249`).
4. **Closed Orthogonal Branches Under Evaluator v4**:
   - In-domain pinned `L5`/`L7`/`W0.92` heterostructures, symmetric photonic molecules (`L1-L1`, `L2-L2`), H0 zero-missing-hole shifted pockets, and in-domain `tanh * sech` solitons all fail either single-mode splitting (`Q0/Q1 <= 3.14` or `Δλ <= 2.75 nm`), centroid pinning (`cm_drift/a >= 0.77`), or `Vm >= 1.5` / `Gamma_GaN >= 0.80` simultaneously.
   - Anisotropic outer envelopes (ellipses, stadiums, superellipses, larger `R_max`) degrade `Q_lat` (`18,001 -> 4,550–16,457`) or `Δλ` (`< 2.1 nm`) due to PhC-to-slab outer boundary coupling.

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 18

1. **Bottleneck 1 — `Q_lat` Co-Limitation (`Q_lat = 14,022` vs `Q_rad = 32,939`)**:
   - `Q_ideal` (`9,835`) is now `70%` limited by in-plane lateral leakage (`Q_lat = 14,022`, down from `17,867–19,262` in Iter 16 due to $n=2..4$ mirror perturbations).
   - *Action*: Explore **outer-mirror $C_{2v}$ impedance matching** (rows $|n| \ge 5$ or $|m| \ge 7$) and **joint `(Q_lat, Q_rad)` multi-hole optimization** to restore `Q_lat >= 25,000–40,000` alongside `Q_rad >= 35,000`, pushing `Q_ideal > 18,000–25,000` and `Q_robust > 7,500`.
2. **Bottleneck 2 — Disorder Retention & `dx_2_20` Sensitivity (`Q_ret = 0.4193 -> 0.47+`)**:
   - Neighborhood audit revealed `dx_2_20 ± 0.8 nm` is the sharpest robustness sensitivity (`Q_ret` drops `0.4193 -> 0.3825`, `cm_drift/a` rises `0.1984 -> 0.2694`).
   - *Action*: Incorporate explicit **worst-case neighborhood / $\sigma = 3\text{ nm}$–$5\text{ nm}$ minimax regularization** across inner $n=1,2$ orbits (`dx_2_20`, `dy_2_10`, `dy_1_05`) to lift `Q_retention >= 0.46` at `Q_ideal > 12,000`.
3. **Bottleneck 3 — Zero-Detuning Mode-Crossing Avoidance (`1.496 nm -> 0.0 nm`) & 3D FDTD Ground Truth**:
   - Co-optimize `(a, r0)` jointly with moderate `dy_1_05, dy_1_15` reduction to shift the secondary mode away from `440.0 nm` and eliminate the `1.50 nm` red-detuning penalty without hitting the `Δλ ~ 0.67 nm` crossing.
   - Benchmark the promoted `c2v_multi_hole_6ax_l3_v1`, `windowed_exp_bloch_l3_v1`, and `sech_soliton_phase_slip_x_v1` in **full-wave 3D FDTD (Meep)** and $\sigma = 5.0\text{ nm}$ Monte Carlo disorder.
