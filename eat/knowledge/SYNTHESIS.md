# Cross-Team Strategic Synthesis (`SYNTHESIS.md` — Curated, Cap <= 30 KB)

> **Evaluator v4 Active (Epochs 4–7, Iterations 16+ — 2.5D PML Maxwell `ng=201` + 3D Green's Function + Hybrid MC)**:
> Historical Epoch 1–3 synthesis (`Iterations 1–15`, `surrogate_v3.1`) is archived at [`eat/knowledge/raw/legacy_SYNTHESIS_iters_1_to_13.md`](./raw/legacy_SYNTHESIS_iters_1_to_13.md) and [`eat/knowledge/raw/iter_15_Geometry_Lander.md`](./raw/iter_15_Geometry_Lander.md).

---

## 1. Current Champion & Score Decomposition (Iteration 20 — `SCORE = 1.622585`)

| Metric | Iter 19 Champion | Iter 20 Ph1 (`C2v_Spectral_Q`) | Iter 20 Champion (`synthesized_c2v_n7_l3_v1`) | Target / Gate | Bottleneck / Headroom Assessment |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **`SCORE` (Evaluator v4)** | `1.604009` | `1.613690` | **`1.622585`** | Maximize | **`+1.158%` over Iter 19** (`+0.551%` over Phase 1) |
| **`Q_ideal`** | `9,665.13` | `9,882.76` | **`10,053.36`** | `5e4–2e5` | **`Q_rad = 32,867.9` (`+11.8%` vs Iter 19)**, **`Q_lat = 14,483.4`** |
| **`Q_robust` (`σ = 3 nm`)** | `4,259.95` | `4,365.58` | **`4,400.50`** | `≥ 1.5e4` | **Implied `Q_dis = 7,826.1` (`+2.74%` over Iter 19 `7,617.3`)** |
| **`Q_retention`** | `0.4408` | `0.4417` | **`0.4377`** | `≥ 0.30` | **PASS** (`+45.9%` margin; `[0.3527, 0.4471]` across all 48 checks) |
| **`V_m / (λ_0 / n)^3`** | `2.0488` | `2.0594` | **`2.0726`** | `[1.5, 5.0]` | **SOLVED**: Centered inside `[1.5, 5.0]` |
| **`dVm_rel` / `cm_drift/a`** | `0.0748` / `0.2316` | `0.0887` / `0.1972` | **`0.0931` / `0.2001`** | `≤ 0.20` / `≤ 0.50` | **PASS**: `dVm <= 0.1564`, `cm/a <= 0.4489` across all 48 checks |
| **`Q_0 / Q_1` & `Δλ`** | `17.660` & `11.563 nm` | `17.349` & `11.480 nm` | **`16.840` & `12.400 nm`** | `≥ 5.0` & `≥ 3.0 nm` | **48/48 CLIFF-FREE**: `Δλ ∈ [12.293, 12.494]`, `Q_0/Q_1 ∈ [16.334, 17.348]` |
| **`λ_0` (`detuning`)** | `443.307` (`3.307 nm`) | `442.869` (`2.869 nm`) | **`442.741` (`2.741 nm`)** | `440.0 nm` | Cleared `±0.05 nm` & `±0.06 nm` 5-axis corners (`[442.38, 443.11] nm`) |
| **`Γ_GaN`** | `0.8072` | `0.8075` | **`0.8072`** | `≥ 0.80` | **PASS**: `[0.8069, 0.8075]` across all 48 checks |
| **Fabrication & Trust Region** | `w_min = 51.21 nm` | `w_min = 49.04 nm` | **`w_min = 48.634 nm`**, `N = 790` | `w_min ≥ 40 nm`, `2r_0 ≥ 60 nm` | **100% PASS** (`2r_0 = 67.06 nm`, `t = 160 nm`, `R_max = 2119.4987 nm` `±4.7844 nm`, `in_domain`) |

---

## 2. Verified Evaluator v4 Frontier & Iteration 20 Paradigm Shift

1. **Corridor Widening + Deep `n=3..7` Mode-Splitting Barrier Cross-Synthesis (`synthesized_c2v_n7_l3_v1`, `SCORE = 1.622585`)**:
   - Iteration 20 broke the `~0.52 nm` (`[443.03, 443.55] nm`) two-sided spectral corridor that trapped Iteration 19 below `±0.05 nm` 5-axis corner clearance: moving `dy_2_10` inward (`4.75 -> 2.88 -> 2.0187 nm`) decoupled the lower `M2` mode crossing below `442.38 nm`, widening the clean corridor past `>= 0.92 nm` and dropping nominal detuning (`3.307 -> 2.741 nm`).
   - Synthesizing `C2v_Spectral_Q_Optimizer`'s widened core/axial taper (`dx_0_2 = 43.612`, `dx_0_3 = 18.025`, `dx_0_4 = 7.624`, `a = 141.28`, `r0 = 33.53`) with `Wide_Core_Disorder_Shield_Explorer`'s deep alternating-sign `n=3..7` barriers (`dy_3 = (-5.366, -14.611, 0.129, -4.059)`, `dy_4 = (-4.163, -9.743, -2.764, 0.3, 0.5)`, `dy_5 = (-5.564, -5.003, -3.753, -0.5)`) under corner-guarded Nelder-Mead (`nom + cc05 + co05` checked per step, plus `cc06` buffering) lifted `Q_rad` (`29.4k -> 32.87k`, `+11.8%`), `Q_dis` (`7,617 -> 7,826`), `Q_robust` (`4,260 -> 4,401`), and `delta_lambda` (`11.56 -> 12.40 nm`), passing `48/48` audit checks (`non_half SCORE in [1.620470, 1.623235]`).
2. **Boundary & Structural Branches Closed in Iteration 20**:
   - **Anisotropic / Extended Outer Mirrors (`N > 790`, `max_r >= 2143 nm`) & Axial Ellipses (`Rx > 2140, Ry = 2120`)**: Even with full `n=0..7` barriers and unclipped `|n| <= 17` vertical rows (`t2_ellx_2160/2240` + outer `dy` apodization), extending past the `N = 790` shell gap excites the `428.9–431.2 nm` cladding/band-edge mode (`Gamma_GaN = 0.778–0.782`, `SCORE = 0.769–1.156`); trimming inside `R <= 2120 nm` drops `Q_lat` and `Q_dis`.
   - **Pure Continuous Pitch Grading & Non-L3 Solid Cores (`H0`, `L1_Flared`, `L2_Flared`)**: `H0`/`L1`/`L2` fail `Gamma_GaN >= 0.80` (`0.711–0.796`) and `Q_rad` (`<= 13.9k`); pure $C^2$ DoG L3 (`csg_1_p3`) peaks at `1.556626` (`Q_dis = 7,402`); smooth Gaussian outer grading only stays `M2`-clean when restricted strictly to `|n|=5..7` (`g_nmax = 7`, `1.619996`), not `|n|=8,9`.
3. **Retained Orthogonal Pareto Benchmarks**:
   - `Wide_Core_Disorder_Shield_Explorer/best_ansatz.py` (`1.611536`, `Q_ideal = 11,009.6`, `Q_lat = 16,783.8`, **`Q_robust = 4,510.3`**, `Q0/Q1 = 18.921`), `C2v_Spectral_Q_Optimizer/best_ansatz.py` (`1.613690`, `Gamma = 0.8075`), `c2v_scaled_deep_n7_l3_v1` (`1.590301`, `Q_rad = 37,638`), and `Envelope_Topology_Architect/best_ansatz.py` (`1.037057`, `Q_ret = 0.8644`).

---

## 3. Sharpest Bottlenecks & Strategic Directions for Iteration 21

1. **Bottleneck 1 — Simultaneous `Q_rad` (`32.9k -> 38k–45k`) & `Q_lat` (`14.5k -> 17k+`) Push Above `Q_dis >= 7,830–8,000`**:
   - Positive gradients remain immediately around `synthesized_c2v_n7_l3_v1` (`aud_dy505-0.5 = 1.622918`, `aud_dy315-0.5 = 1.622932`, `aud_dx210+0.3 = 1.622731` with `Q_rad = 33,188`, `Q_lat = 14,895`, `Q_rob = 4,436.5`). Corner-guarded joint optimization unlocking `dx_0_3..5`, `dx_1_05`, `dx_1_25`, `dx_2_10`, `dx_3_05`, and `dy_1_15..25` alongside smooth `n=5..7` outer grading can target `SCORE >= 1.626–1.630+`.
2. **Bottleneck 2 — Downward `(a_nm, r0_nm)` Co-Scaling (`detuning: 2.74 -> < 2.0 nm`)**:
   - Lowering `a_nm` alone at `r0/a = 0.2373` hits `M2` (`t1_blue_a1409_r44`, `dl = 1.09 nm`); co-stepping `a_nm` (`141.28 -> 140.4–140.8 nm`) together with reduced `r0/a` (`0.2373 -> 0.2355–0.2365`) and `dy_2_10 <= 2.0 nm` inside a corner-guarded loop is the clean path to `< 2.0 nm` detuning.
3. **Bottleneck 3 — Full-Wave 3D FDTD (Meep) & Out-of-Sample $\sigma = 3\text{–}5\text{ nm}$ Verification**:
   - Benchmark `synthesized_c2v_n7_l3_v1` (`1.622585`), `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`, `Q_robust = 4,510.3`), and `c2v_scaled_deep_n7_l3_v1` (`1.590301`) in 3D FDTD + multi-seed $\sigma = 3\text{–}5\text{ nm}$ MC free of evaluator odd-half-hundredth MC-bin sensitivity.
