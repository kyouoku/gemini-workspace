# Agent Report: Multi_Hole_C2v_Optimizer (Iteration 17)

Multi_Hole_C2v_Optimizer completed: 30-DOF C2v optimization reached SCORE=1.572275 (best_ansatz.py, Q_rad=32247.46, Q_ideal=9398.97, Q_robust=4051.22, Gamma_GaN=0.8072) and cliff-buffered sibling best_ansatz_buffered.py reached SCORE=1.568716 (Q_ideal=9762.46, Q_robust=4093.45).

# EAT Iteration 17 Report — Multi_Hole_C2v_Optimizer (Evaluator v4)

## Hypothesis

1. **Automated Symmetry-Preserving ($C_{2v}$) 2D Multi-Hole Optimization**:
   The Iteration 16 champion (`eat/candidate/cavity_design.py`, `SCORE = 1.470217`) relied on uniform constant $y$-row shifts (`dy1..4 = 7.2, 2.8, 1.2, 0.45 nm`) and 1D axial shifts (`s1..5`), leaving `Q_ideal = 7,829.2` co-limited by `Q_rad = 13,935.6` and `Q_lat = 17,867.0`, and sitting just below the dielectric confinement target (`Gamma_GaN = 0.7993 < 0.8000`). We hypothesized that parameterizing independent $(dx, dy)$ displacements of every $C_{2v}$-unique inner hole orbit across rows $n = 0\dots 4$ (including previously unshifted orbits such as `(±2.5a, ±sqrt(3)/2 a)`) and optimizing them directly against Evaluator v4 via black-box Hooke-Jeeves coordinate-pattern search with line acceleration would cancel light-cone Fourier components ($|\mathbf{k}_\parallel| < k_0$), raise `Q_rad` and `Q_ideal`, push `Gamma_GaN >= 0.8000`, and increase `SCORE` while keeping healthy fabrication margins (`w_min >= 40.0 nm`, `2r0 >= 60.0 nm`, `in_domain`).
2. **Anisotropic / Directional Outer-Mirror Envelopes**:
   Because the Iteration 16 geometry used a circular cutoff at `R_max = 2096.0 nm` (`N = 790 < 900` limit, `2094.7 nm < 2500.0 nm` footprint limit), we hypothesized that elliptical, stadium, elongated-hexagonal, or superellipse outer-mirror envelopes (`Rx != Ry` or higher exponent `p > 2`) could pad the mirror along the leaky axis and raise `Q_lat > 20,000` without triggering the `cm_drift/a > 0.50` disorder-drift instability observed at circular `R_max >= 2170 nm`.
3. **Mode-Separation Cliff Avoidance**:
   Because multi-hole core widening and higher fill-ratio (`r0/a`) can bring a higher-order/edge mode close to the fundamental L3 mode, we hypothesized that mapping the local neighborhood around peak candidates (`±0.03 nm` in `a, r0` and `±0.5–1.0 nm` in outer core shifts) would distinguish genuine interior optima from knife-edge `delta_lambda` boundaries.

---

## Experiments

All candidates were developed strictly inside `eat/candidates/Multi_Hole_C2v_Optimizer/` and evaluated strictly as a black box via `eat_ctl.py --repo "." probe --candidate ...` under Evaluator v4 (`ng = 201`). Geometric determinism, exact $C_{2v}$ symmetry, and hard fabrication gates were independently verified via `eat/candidates/Multi_Hole_C2v_Optimizer/verify_gates.py`.

1. **Stage 1 — Anisotropic Outer-Mirror Envelope Ablations (`run_envelope_ablations.py`, `run_envelope_ablations2.py`, `run_env_on_best.py`, `test_super.py`)**:
   - Probed 18 outer-envelope variations across both the Iter 16 core and the Stage 2 optimized core:
     - Elliptical $x$-elongated (`Rx in [2125, 2400]`, `Ry in [1850, 2100]`, `N = 766..888`) and $y$-elongated (`Rx = 1850..2096`, `Ry = 2125..2400`).
     - Stadium envelopes (`b_stad_x140_R2020`, `b_stad_x210_R1960`), elongated hexagonal (`b_hex_16_2300`), and superellipses (`p = 2.2, 2.5, 3.0` at `Rx = 2096..2180`).
     - Micro-radius circular scans (`R_max = 2080, 2096, 2099, 2105, 2140, 2220 nm`).
2. **Stage 2 — 17-Parameter $C_{2v}$ Hooke-Jeeves Search (`optimize_c2v.py`, 55 probes)**:
   - Parameterized 15 $C_{2v}$-unique orbits across rows $n = 0, 1, 2$ plus `(a_nm, r0_nm)` on the clean `R_max = 2096.0 nm` (`N = 790`) shell, gating pre-probe geometries at `w_min >= 42.0 nm`.
   - Improved `SCORE` from `1.470217` (Iter 16 champion) to `1.522625`, boosting `Q_rad` from `13,935.6` to `29,549.9` and clearing `Gamma_GaN = 0.8059 >= 0.8000`.
3. **Stage 3 — 30-Parameter Multi-Shell $C_{2v}$ Search with Line Acceleration (`optimize_c2v_stage3.py`, 90 probes)**:
   - Expanded $C_{2v}$ parameterization to rows $n = 3$ (`(0.5a, y3)`, `(1.5a, y3)`, `(2.5a, y3)`) and $n = 4$ (`(0, y4)`, `(1a, y4)`, `(2a, y4)`, `(3a, y4)`), plus `(3.5a, y1)` and `(3.0a, y2)`, with `w_min >= 43.0 nm`.
   - Discovered alternating-sign transverse barrier compression (`dy_3_15 < 0`, `dy_4_00..20 < 0` combined with `dy_1..2 > 0`) and higher `r0_nm`, raising `SCORE` from `1.522625` to `1.562260`.
4. **Stage 4 — Unclipped Multi-Shell Polish & Neighborhood Stability Audit (`optimize_c2v_stage4.py` 65 probes, `local_polish.py` 14 probes, `check_neighborhood.py` 8 probes, `find_robust_peak.py` 6 probes)**:
   - Refined `r0_nm`, `a_nm`, `dy_3_*`, `dy_4_*`, and inner orbits to reach peak **`SCORE = 1.572275`** (`best_ansatz.py`, Probe Call #1230).
   - Audited the local parameter neighborhood (`±0.03 nm` in `a_nm, r0_nm`, `±0.5–1.0 nm` in `dy_4_*`) and identified a secondary-mode `delta_lambda` cliff (`11.4 nm -> 0.68 nm`) near `lambda0 <= 441.22 nm` / `dy_4 <= -4.75 nm`, producing a cliff-buffered sibling **`best_ansatz_buffered.py`** (`SCORE = 1.568716`, Probe Call #1232).

---

## Results

### Verified Champion & Key Ablation Progression (Evaluator v4, `ng = 201`)

| Candidate (`eat/candidates/Multi_Hole_C2v_Optimizer/...`) | Call / Tag | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`N`) | `TR` (`ood`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Iter 16 Champion (`cavity_design.py`, ref) | #805/eval | `1.470217` | `7829.2` (`13935.6` / `17867.0`) | `3615.6` (`0.4618`) | `1.9496` | `0.0507` | `0.2086` | `12.807` (`9.651`) | `440.538` (`0.538`) | `0.7993` | `51.500` (`790`) | `in_domain` (`0.0`) |
| `env_x_2400_2050.py` (Iter16 core + ellipse) | task-29 | `1.407954` | `10287.9` (`76567.4` / `11884.8`) | `3546.0` (`0.3447`) | `2.1876` | `0.0821` | `0.4091` | `11.98` (`9.34`) | `443.110` (`3.110`) | `0.7882` | `51.500` (`878`) | `in_domain` (`0.0`) |
| `env_circ_2105.py` (Iter16 core, `R=2105`) | task-34 | `0.893889` | `7015.9` (`12229.6` / `16456.7`) | `3188.8` (`0.4545`) | `1.9514` | `0.1137` | `0.3125` | `11.13` (`2.08`) | `440.675` (`0.675`) | `0.7987` | `51.500` (`802`) | `in_domain` (`0.0`) |
| Stage 2 Best (`optimize_c2v.py` eval #52) | task-42 | `1.522625` | `11186.4` (`29549.9` / `18000.7`) | `4156.0` (`0.3715`) | `1.9301` | — | `0.195` | — (`10.46`) | `441.096` (`1.096`) | `0.8059` | `47.731` (`790`) | `in_domain` (`0.0`) |
| `sup_2096_p2.2` (Stage 2 core + superellipse) | task-62 | `1.473424` | `8101.3` (`26954.4` / `11582.4`) | `3556.8` (`0.4390`) | — | — | `0.399` | — (`10.33`) | `442.088` (`2.088`) | `0.8013` | — (`818`) | `in_domain` (`0.0`) |
| Stage 3 Best (`optimize_c2v_stage3.py` eval #90) | task-67 | `1.562260` | `9699.5` (`35888.4` / `13291.9`) | `4070.9` (`0.4197`) | `2.0005` | — | `0.224` | — (`11.07`) | `441.651` (`1.651`) | `0.8074` | `47.7` (`790`) | `in_domain` (`0.0`) |
| `best_ansatz_buffered.py` (Cliff-buffered) | **#1232** | **`1.568716`** | **`9762.5`** (`33612.9` / `13758.4`) | **`4093.5`** (`0.4193`) | `2.0188` | `0.0603` | `0.2036` | **`17.084`** (`11.259`) | `441.516` (`1.516`) | **`0.8071`** | `49.206` (`790`) | `in_domain` (`0.0`) |
| **`best_ansatz.py` (Peak Verified Champion)** | **#1230** | **`1.572275`** | **`9399.0`** (`32247.5` / `13265.3`) | **`4051.2`** (`0.4310`) | `2.0265` | `0.0594` | **`0.1911`** | **`16.593`** (`11.419`) | `441.303` (`1.303`) | **`0.8072`** | `49.089` (`790`) | `in_domain` (`0.0`) |

### Ablation: What Drove `Q_rad`, `Q_lat`, `Q_robust`, and `Gamma_GaN`
1. **Individual $C_{2v}$ 2D Core Orbits (`Q_rad`: `13,936 -> 32,247–33,613`, `+131%` to `+141%`)**:
   - In `n = 1`: tapering `(0.5a, y1)` vs `(1.5a, y1)` (`dy_1_05 = 8.025 nm > dy_1_15 = 5.325 nm`, `dx_1_05 = -0.619 nm`) and activating the previously unshifted `(2.5a, y1)` orbit (`dx_1_25 = -1.975 nm, dy_1_25 = 7.625 nm`) smoothed the cavity mode envelope and suppressed vertical light-cone leakage.
   - In `n = 2`: breaking the uniform `dy2 = 2.8 nm` row shift into `(dx_2_10 = +2.70, dy_2_10 = +6.12)`, `(dy_2_20 = +7.92)`, `(dy_2_30 = +5.50)`, and `(dy_2_00 = +5.00)` doubled `Q_rad` from `15,025 -> 29,550` in Stage 2.
   - In `n = 3, 4`: pulling outer core rows inward (`dy_3_15 = -9.90 nm`, `dy_4_00..20 = -3.25, -5.25, -4.75 nm`) tightened the transverse Bragg mirror barrier behind the widened `n = 1, 2` core, pushing `Q_rad` to `32k–38.8k`, `Q0/Q1` from `12.81` to `16.59–17.08`, and `delta_lambda` from `9.65 nm` to `11.26–11.42 nm`.
2. **`Gamma_GaN` & `Q_robust` Gain**:
   - Increasing `r0_nm` (`32.35 -> 32.64 nm`) alongside outward $n = 1, 2$ core widening raised `Gamma_GaN` from `0.7993` (below `0.80` target) to **`0.8072`**, while raising `Q_robust` from `3,615.6` to **`4,051.2`** (`4,093.5` in `best_ansatz_buffered.py`) and tightening `cm_drift/a` from `0.2086` to **`0.1911`**.
3. **Final Champion Path & Gate Audit (`verify_gates.py`)**:
   - **Primary Candidate**: `eat/candidates/Multi_Hole_C2v_Optimizer/best_ansatz.py` (`SCORE = 1.572275`, deterministic `True`, exact $C_{2v}$ `True`, `N = 790`, `t = 160.0 nm`, `2r0 = 65.277 nm >= 60.0 nm`, `max_r = 2095.940 nm <= 2500.0 nm`, `w_min = 49.089 nm >= 40.0 nm`, `in_domain`).
   - **Buffered Sibling**: `eat/candidates/Multi_Hole_C2v_Optimizer/best_ansatz_buffered.py` (`SCORE = 1.568716`, `w_min = 49.206 nm`, verified cliff-free across `±0.03 nm` in `r0` and `±1.0 nm` in `dy_4_10, dy_4_30`).

---

## Falsified Assumptions

1. **Anisotropic Elliptical, Stadium, Superellipse, or Larger Circular Outer Envelopes Improve `Q_lat` Beyond `R_max = 2096 nm`**:
   - **Falsified (across 18 envelope probes)**: Extending `max_r` past `~2100 nm` via ellipses (`Rx = 2125..2400`), stadiums (`b_stad_*`), elongated hexagons (`b_hex_16_2300`), superellipses (`p = 2.2..3.0`), or larger circles (`R_max = 2105, 2140, 2220`) consistently degraded `Q_lat` (`18,001 -> 4,550–16,457`) and red-shifted $\lambda_0$ (`441.1 -> 442.1–444.0 nm`) or collapsed `delta_lambda` (`10.46 -> 1.32–2.08 nm`) due to boundary-reflection / edge-mode coupling at the outer PhC-to-GaN slab interface. Conversely, reducing `Ry < 2096 nm` deleted the $|n| = 17$ row (`y = 2061 nm`) and dropped `Q_lat` to `7.3k–17.1k`. Thus the shell-closed `R_max = 2096 nm` (`N = 790`) boundary remains optimal for `Q_lat` and `cm_drift/a` in v4.
2. **Uniform Outward-Only Transverse Apodization (`dy_n > 0` for all $n = 1\dots 4$) is Optimal**:
   - **Falsified**: Allowing $n = 3, 4$ rows to shift inward (`dy_3_15 = -9.9 nm`, `dy_4_00..20 = -3.25 to -5.25 nm`) while widening $n = 1, 2$ (`dy_1..2 = +5 to +8 nm`) raised `SCORE` from `1.548` to `1.572`, `Q_rad` from `32k` to `35k–38k`, and `delta_lambda` from `10.4` to `11.4 nm`.
3. **Aggressive Blue-Shifting Toward `detuning -> 0` Around the Widened Core Preserves Single-Mode FSR**:
   - **Falsified**: Reducing `a_nm <= 139.80 nm`, increasing `r0_nm >= 32.65 nm`, or pushing `lambda0 <= 441.22 nm` on the optimized $C_{2v}$ core crosses a secondary-mode eigenvalue boundary where nominal `delta_lambda` collapses discontinuously from `11.3 nm` to `0.66–1.66 nm` (`SCORE = 0.55–0.88`).

---

## Next Steps

1. **Trade-Off Evaluation for Promotion (`best_ansatz.py` vs `best_ansatz_buffered.py`)**:
   - Benchmark both `eat/candidates/Multi_Hole_C2v_Optimizer/best_ansatz.py` (`SCORE = 1.572275`, peak score) and `eat/candidates/Multi_Hole_C2v_Optimizer/best_ansatz_buffered.py` (`SCORE = 1.568716`, `±0.03 nm` radius / `±1.0 nm` shift cliff buffer) under $\sigma = 5.0\text{ nm}$ Monte Carlo disorder and full 3D FDTD (Meep) before selecting the final Iteration 17 promotion to `eat/candidate/cavity_design.py`.
2. **Overcoming the `Q_lat ~ 13.3k–18.0k` Ceiling at `N = 790`**:
   - Since `Q_rad` now exceeds `32,000–38,000`, `Q_ideal` (`9,399–9,762`) is predominantly limited by `Q_lat` (`13,265–13,758`). Explore whether smoothly tapering the *radii* is forbidden (uniform $r_0$ gate), so instead explore **gentle $C_{2v}$ outer-shell lattice-constant chirping** (moving outer mirror rows $n \ge 12$ or $|m| \ge 11$ inward/outward by $1\text{–}3\text{ nm}$ to impedance-match the `R_max = 2096 nm` boundary) or **joint `(Q_lat, Q_rad)` multi-objective optimization** starting from `best_ansatz_buffered.py`.
3. **Zero-Detuning Mode-Crossing Avoidance**:
   - Co-optimize `(a_nm, r0_nm)` together with `dy_1_05, dy_1_15` (since slightly smaller `dy_1` blue-shifts the secondary mode less) to test whether `lambda0 -> 440.0 nm` can be reached without intersecting the `delta_lambda = 0.68 nm` mode crossing.
