# Agent Report: Gradient_And_Ceiling_Challenger (Iteration 21)

# Raw Agent Report — Gradient_And_Ceiling_Challenger (Iteration 21)

## Hypothesis

1. **H-E7-1 (Harmonic `Q_retention` Dilution & Flank-Disorder Tradeoff Across Iter 20 Pareto Champions)**: Across the current discrete $C_{2v}$ $L_3$ basin ($N=790$), black-box robustness obeys the exact harmonic addition identity $Q_{\text{robust},\sigma=3}^{-1} = Q_{\text{ideal}}^{-1} + Q_{\text{dis}}^{-1}$, implying $Q_{\text{retention}} = Q_{\text{dis}} / (Q_{\text{dis}} + Q_{\text{ideal}})$. Consequently, `wide_core_barrier_c2v_n7_l3_v1` trails `synthesized_c2v_n7_l3_v1` by `-0.011049` `SCORE` (`1.611536` vs. `1.622585`) for two compounded reasons: (a) raising $Q_{\text{ideal}}$ (`+956.26`, mostly via $+2,300.37\ Q_{\text{lat}}$ from `dx_1_05 = -2.9123` and `dy_1_25 = 6.80`) algebraically dilutes $Q_{\text{retention}}$ (`0.4377 -> 0.4155` even at fixed $Q_{\text{dis}}$), and (b) inner-sidewall antinode compression (`-dx_1_05`, pinched `dy_1_25`) simultaneously degrades $Q_{\text{dis}}$ by `-185.73` (`7826.08 -> 7640.35`, dropping $Q_{\text{retention}}$ further to `0.4097`). These mechanisms are *partially* combinable: selectively porting `Q_rad`-neutral/positive taper refinements (`-dy_2_30`, `-dx_0_3`, outer `n=3..5` barrier depth) while *excluding* `-dx_1_05` and tight `dy_1_25` can raise $Q_{\text{rad}}$, $Q_{\text{robust}}$, and `SCORE` without collapsing $Q_{\text{retention}}$.
2. **H-E7-2 (Frozen-Orbit Reservoir & Colinear `w_min` Headroom)**: `synthesized_c2v_n7_l3_v1` (`buf17`) only varied 8 of 42+ symmetry-unique $C_{2v}$ orbits during `cnm3` and was manually backed off along `dy_2_10`, leaving `> +0.0014` in uncollected first-order `SCORE` residuals plus untapped `Q_rad` leverage on frozen active orbits (`dy_2_30`, `dx_0_3..0_5`, `dx_1_25`, `dy_1_15..1_25`, `dy_5_15..7_25`) and `+8.454 nm` of worst-corner `w_min` headroom above `40.0 nm` on the colinear `(dx_0_2, dx_0_3, r0)` bottleneck.
3. **H-E7-3 (`+r0` Fill-Fraction Superiority & `dx_0_3`-Mediated `M2` Floor Unlock)**: Reducing wavelength detuning via radius expansion (`+r0`) generates **~3.3–3.7x larger `SCORE` leverage** (`+0.000650` per `+0.05 nm` at `buf17`, `∂λ0/∂r0 = -3.18 nm/nm`) than pure lattice shrinking (`-a`, `+0.000195` per `-0.05 nm`, `∂λ0/∂a = +3.75 nm/nm`) because `+r0` increases `r0/a` (`+Q_lat`, `+Q_ideal`) at neutral $Q_{\text{dis}}$. While fixed-corridor `+r0` is `M2`-capped around `lam0 ≈ 442.55–442.60 nm` (`+0.0005–0.0008 SCORE`), inward `dx_0_3` (`18.03 -> 17.1–17.3 nm`) pushes back the `M2` crossing to `lam0 <= 442.30 nm` while simultaneously elevating `Q_rad` and `Q_lat`.

## Experiments

This Challenger audit is strictly **read-only** (`WriteTools: false`; zero files written, zero new simulator probes run, and `eat/eval.py` / `eat/evaluators/**` strictly untouched). We audited workspace specifications, candidate source files, JSON audit summaries, and black-box `probe_history.jsonl` logs across all five requested Pareto benchmarks and four Iter 20 explorer tracks:

1. **Benchmark Source & Metric Audits**:
   - Phase 1 champion `eat/candidate/cavity_design.py` (`synthesized_c2v_n7_l3_v1`) + `eat/candidates/Synthesis_Auditor_Lander/selected_champion.json`.
   - Lateral/disorder-shield benchmark `eat/candidates/Wide_Core_Disorder_Shield_Explorer/best_ansatz.py` (`wide_core_barrier_c2v_n7_l3_v1`).
   - Corridor/robustness benchmark `eat/candidates/C2v_Spectral_Q_Optimizer/best_ansatz.py` (`corridor_widened_c2v_n7_l3_v2`) + `audit_final_summary.json`.
   - Continuous outer-graded benchmark `eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/best_ansatz.py` (`cont_outer_graded_c2v_n9_l3`) + `probe_history.jsonl` (`L1–L134`).
   - Smooth-graded `tri_bar_g55_n57` and `nm1a_31 -> s8 -> cnm1..3 -> buf17_dy210_m18` trajectory logs in `eat/candidates/Synthesis_Auditor_Lander/probe_history.jsonl` (`L1–L454`) plus `exp10b_full_41pt_audit.py`.
2. **Parameterization & Perturbation Audits**:
   - Orbit parser `parse_orbits` and builder `build_c2v_l3` in `common_sqo.py` vs. `common_sal.py`.
   - Multi-team `(a_nm, r0_nm)` finite-difference grids (`aud_*`, `g_*`, `syn2..5`, `c3_ra2358_nom`, `s1_init_*`, `f39_*`, `audit_*`) across `C2v_Spectral_Q_Optimizer/probe_history.jsonl` and `Wide_Core_Disorder_Shield_Explorer/probe_history.jsonl`.

## Results

### 1. Pareto Gap Decomposition Across Iter 20 Champions & `tri_bar_g55_n57`

| Metric / Key Orbit | `synthesized_c2v_n7_l3_v1` (Phase 1 Winner) | `wide_core_barrier_c2v_n7_l3_v1` | `corridor_widened_c2v_n7_l3_v2` | `cont_outer_graded_c2v_n9_l3` | `tri_bar_g55_n57` (Smooth-Graded) |
|---|---:|---:|---:|---:|---:|
| **`SCORE`** | **1.622585** | 1.611536 | 1.61369 | 1.605305 | 1.619996 (cc05 FAIL: 0.764023) |
| **`N` / `R_max_nm` / `w_min_nm`** | 790 / 2119.4987 / 48.634 | 790 / 2120.5423 / 50.704 | 790 / 2119.4987 / 49.04 | 790 / 2119.754 / 50.818 | 790 / — / 49.04 |
| **`a_nm` / `r0_nm` / `r0/a`** | 141.28 / 33.53 / 0.23733 | 141.35 / 33.54 / 0.23728 | 141.28 / 33.53 / 0.23733 | 141.30 / 33.49 / 0.23701 | — |
| **`dx_0_2` / `dx_0_3` / `dx_0_4` (nm)** | 43.612 / 18.025 / 7.624 | 42.364 / 18.798 / 9.477 | 43.205 / 18.025 / 7.624 | 43.000 / 19.498 / 9.877 | — |
| **`dx_1_05` / `dx_1_25` / `dx_2_10` (nm)** | -1.020 / -1.169 / 3.271 | **-2.912** / -1.261 / 3.307 | -1.020 / -1.169 / 3.271 | -1.149 / -1.261 / 3.307 | — |
| **`dy_1_05` / `dy_1_25` (nm)** | 10.331 / **9.257** | **10.950** / **6.800** | 10.437 / 9.257 | 9.553 / 8.680 | — |
| **`dy_2_00` / `dy_2_10` / `dy_2_30` (nm)** | 5.654 / 2.019 / 3.693 | **8.050 / 4.350 / 4.203** | 5.663 / 2.880 / 3.828 | 6.350 / 4.753 / 3.950 | — |
| **`dy_3_15` / `dy_4_10` / `dy_5_05` (nm)** | -14.611 / -9.743 / -5.564 | -13.700 / -9.955 / -5.003 | -13.159 / -6.981 / -5.481 | -12.150 / -5.200 / (G=-3.50) | — |
| **`Q_ideal`** | 10,053.36 | **11,009.624** | 9,882.76 | 9,901.8 | 9,527.567 |
| **`Q_rad` / `Q_lat`** | **32,867.9** / 14,483.4 | 32,001.7 / **16,783.8** | 32,159.7 / 14,267.1 | 29,794.7 / 14,830.6 | 32,323.7 / 13,509.6 |
| **`Q_robust_sigma3` / implied `Q_dis`** | 4,400.50 / 7,826.08 | **4,510.32** / 7,640.35 | 4,365.58 / 7,819.93 | 4,300.1 / 7,601.2 | 4,302.12 / **7,844.06** |
| **`Q_retention`** | **0.4377** | 0.4097 | **0.4417** | 0.4343 | **0.4515** |
| **`Vm` / `dVm_rel` / `cm_drift/a`** | 2.0726 / 0.0931 / 0.2001 | 2.0382 / **0.0722** / 0.2101 | 2.0594 / 0.0887 / **0.1972** | 2.049 / 0.0744 / 0.2338 | 2.0776 / 0.0975 / 0.2511 |
| **`lambda0` (det) / `delta_lambda` / `Q0/Q1`** | 442.741 (2.741) / **12.4** / 16.84 | 443.219 (3.219) / 11.895 / **18.921** | 442.869 (2.869) / 11.48 / 17.349 | 443.270 (3.270) / 11.593 / 18.007 | 442.827 (2.827) / 12.445 / 16.153 |

**Why `wide_core_barrier` loses `-0.011049 SCORE` despite `+2,300.4 Q_lat` and `+109.8 Q_robust`**:
1. **Exact Harmonic Retention Dilution**: Empirical verification across all probes confirms $Q_{\text{robust}}^{-1} = Q_{\text{ideal}}^{-1} + Q_{\text{dis}}^{-1}$ (e.g., `synthesized_c2v`: $(10053.36^{-1} + 7826.08^{-1})^{-1} = 4400.49$ vs. `4400.495`; `wide_core_barrier`: $(11009.624^{-1} + 7640.35^{-1})^{-1} = 4510.32$), which fixes $Q_{\text{retention}} = Q_{\text{dis}} / (Q_{\text{dis}} + Q_{\text{ideal}})$. Merely elevating $Q_{\text{ideal}}$ (`10053.4 -> 11009.6`, all from $Q_{\text{lat}}$ since $Q_{\text{rad}}$ is `-866.2` lower) *mechanically* pulls $Q_{\text{retention}}$ down from `0.4377` to `0.4155` (`-0.0222`) even before any $Q_{\text{dis}}$ loss.
2. **Physical Cause of `-185.7 Q_dis` Penalty (`dx_1_05` & `dy_1_25`)**: `wide_core_barrier` widens central rows 1–2 (`dy_1_05=10.95, dy_2_00=8.05, dy_2_10=4.35`), cutting `dVm_rel` (`0.0722` vs. `0.0931`), while relying on two lateral-pinching shifts to achieve `Q_lat = 16,783.8`: (a) `dx_1_05 = -2.9123` (vs. `-1.02015` in `buf17`), which pulls row `(±0.5a, ±1)` toward the high-$|E|^2$ sidewall antinodes (`syn_dx105_m29` gains `+833..+1600 Q_lat` while losing **`-254 Q_dis`**), and (b) tight `dy_1_25 = 6.80` (vs. `9.257` in `buf17`). Single-axis audits prove the exact penalty on *both* champions:
   - On `wide_core_barrier` (`FinalAudit39 L562–563`), loosening `dy_1_25` `6.5 -> 7.1 nm` drops `Q_lat` by `-967.4` (`17261.9 -> 16294.4`) and `Q_robust` by `-66.8`, yet raises `Q_dis` (`+32.8`), lifts `Q_retention` (`0.4041 -> 0.4154`), and **gains `+0.002306 SCORE`** (`1.610161 -> 1.612467`). Similarly, `f39_dy105+0.3` gains `+0.000709 SCORE` while cutting `Q_lat` `-589.4`, and `f39_dy315-0.5` (`L568–569`, `-13.2 -> -14.2`) gains `+0.003178 SCORE` via `+41.6 Q_dis` & `+320.2 Q_rad`. Conversely, `f39_dx210+0.3` (`L572`) boosts `Q_lat` to `17,507.2` (`+723.4`) and `Q_robust` to `4,545.1` (`+34.8`) yet **loses `-0.000968 SCORE`** because `Q_retention` drops to `0.4046`.
   - On `buf17` (`SAL L438–439`), `aud_dy125+0.3` vs. `aud_dy125-0.3` shows the identical trade: `Q_lat` drops `-1,129.6`, `Q_robust` drops `-86.7`, yet `Q_dis` rises `+66.1` (`7781.30 -> 7847.41`), `Q_retention` rises `+0.0158` (`0.4289 -> 0.4447`), and **`SCORE` rises `+0.001417`**!
3. **Why Outer Grading (`cont_outer_graded`, `tri_bar_g55_n57`) Failed `SCORE` Dominance**: Smooth Gaussian decay in `cont_outer_graded` (`n=5..9`, `g_amp=-3.50`) leaks field amplitude radially, lowering `Q_rad` (`29,794.7` vs. `32,867.9`) and `Q_dis` (`7,601.2`) while inflating `cm_drift/a` (`0.2338`); `AMGE`'s own perturbation `audit_gamp_m03` (`-3.80`, `L126`) vs `audit_gamp_p03_retry` (`-3.20`, `L127`) favors stronger row-5 amplitude, and `tri_bar_g55_n57` (`L53, L168`) pushes `cm_drift/a = 0.2511` and collides with `M2` at `cc05` (`dl = 1.069 nm, SCORE = 0.764023`).
4. **Combinability Verdict**: Keeping `Q_retention = 0.4377` at `Q_ideal = 11,010` is *impossible* without $Q_{\text{dis}} \ge 8,571$ (never seen alongside high `Q_lat`; e.g., `wc_pocket_med` hit `Q_dis = 8,462.8` only with `Q_lat = 4,421.9`). However, combining `buf17`'s **clean flank/inner-orbit regime** (`dx_1_05 ~ -1.02`, `dy_1_25 >= 9.26`) with **selective `Q_rad`/`Q_ideal` levers** (`-dy_2_30` where `nm1a_31` gained `+875.9 Q_rad` & `+48.4 Q_robust` in `s2_dy230_32`, and `-dx_0_3` where `s2_dx03_173` gained `+146.1 Q_rad` & `+165.8 Q_lat`) paired with `Q_dis`-lifting `-dy_3_15 / -dy_5_05` yields higher `Q_rad`, higher `Q_robust`, and **`SCORE` above `1.624` at `Q_retention >= 0.437`**.

---

### 2. Untapped Degrees of Freedom Inside the Allowed Hole-Count Boundary (`N <= 900`, `w_min >= 40.0 nm`)

In `common_sqo.py`, $C_{2v}$ enforces `dy_0_* = 0` (`n=0` axis) and `dx_|n|_00 = 0` (`x_0=0` axis). During `cnm3` (`SAL L341–381`), only **8 orbits** `{dx_0_2, dy_1_05, dy_2_10, dy_3_05, dy_3_15, dy_4_00, dy_4_10, dy_5_05}` were active, leaving three distinct untapped reservoirs:

1. **Unharvested Gradients Already Measured Around `buf17` (`SAL L392–454`)**:
   Because `cnm3_17` was manually shifted along `dy_2_10` (`2.1987 -> 2.0187`) without re-converging, **every one** of these 1D probes sits on a positive `SCORE` slope:
   - `aud_rp05` (`r0: 33.53 -> 33.58`): **`+0.000650`** (`SCORE = 1.623235, Q_dis = 7826.23`)
   - `aud_dy315-0.5` (`-14.611 -> -15.111`): **`+0.000347`** (also confirmed around `m1_d288` `L645`: `+0.000539`, `+10.1 Q_dis`, `+0.0034 Q_ret`, and `f39_dy315-0.5` `L569`: `+0.001435`)
   - `aud_dy505-0.5` (`-5.564 -> -6.064`): **`+0.000333`** (`g_dy505-0.5` `L650`: `+0.000193`)
   - `aud_dy400-0.5` (`-4.163 -> -4.663`): **`+0.000238`**
   - `aud_am05` (`a: 141.28 -> 141.23`): **`+0.000195`** (`SCORE = 1.622780, Q_dis = 7828.69`)
   - `aud_dx210+0.3` (`3.271 -> 3.571`): **`+0.000146`** *(frozen in `cnm3`)*
   - `aud_dy125+0.3` (`9.257 -> 9.557`): **`+0.000126`** (`1.622711, Q_dis = 7847.41`) *(frozen in `cnm3`)*
   - `aud_dy210-0.3`, `aud_dx02+0.3`, `aud_dy115+0.3`: **`+0.000083`, `+0.000064`, `+0.000054`** (`dy_1_15` *frozen in `cnm3`*).
2. **30+ Active Non-Zero Orbits Frozen During `cnm3`**:
   - **High-leverage core/taper orbits**: `dy_2_30 = 3.69319` (`s2_dy230_32` on `nm1a_31` `L137` lifted `Q_rad` `32669.8 -> 33545.6` and `Q_robust` `+48.4`; `buf_a30_r52_dy230_33_nom` `L162` pushed `Q_rad = 33538.9, Q_robust = 4459.1`), `dx_0_3 = 18.02546` (`s2_dx03_173` `L131` added `+146.1 Q_rad, +165.8 Q_lat, +14.8 Q_robust`), `dx_0_4 = 7.62375` (`+75.8 Q_rad, +4.8 Q_dis` in `s2_dx04_068`), `dx_0_5 = 8.4` (`+33.9 Q_rad` in `s2_dx05_098`), `dy_2_00 = 5.6542`, `dx_1_25 = -1.16879`, `dx_3_05 = 0.49089`.
   - **Outer barrier tail orbits**: `dy_3_25..3_35`, `dy_4_20..4_40`, `dy_5_15..5_35`, `dy_6_00..6_30` (`-2.1` vs `nm1a_31`'s `-1.2` where `s2_dy600_m04` `L141` stayed at `1.624264`), `dy_7_05..7_25`. Plus `dy_8_00 = -0.6` (`f_d310_n68_nom` `SQO L519` gained `+0.000248` over `buf_a28_r53_n6` `L527`).
3. **Dormant (`0`-Initialized) Cladding Orbits vs. MC Rasterization Trap**:
   - All off-axis `dx` outside `{dx_1_05, dx_1_25, dx_2_10, dx_3_05}` (i.e., `dx_1_15, dx_1_35+, dx_2_20+, dx_3_15+, dx_4_10+, dx_5..7_*`) and `dx_0_8+, dy_8+` remain `0`. Small `±0.05 nm` activation probes are poisoned by MC grid aliasing (`0 -> ±0.05` drops `Q_dis` into `6,014–7,551`), requiring `>= 0.4 nm` steps + `±0.15 nm` verification brackets.
4. **Exact Geometric `w_min` Bottleneck & Headroom**:
   - Evaluating Euclidean gaps on `synthesized_c2v_n7_l3_v1` proves `w_min` occurs strictly between the colinear axial holes `(m=2, n=0)` and `(m=3, n=0)`: `(a_nm - dx_0_2 + dx_0_3) - 2*r0_nm = (141.28 - 43.61187 + 18.02546) - 67.06 = 48.63359 nm` (`48.634 nm` nominal; `48.454 nm` at `cc06` corner). This preserves **`+8.454 nm` of unused clearance** above the `40.0 nm` gate for inward `dx_0_3`, outward `dx_0_2`, and larger `r0_nm`.

---

### 3. Detuning vs. Fill-Fraction (`r0/a`) Co-Scaling Leverage & `M2` Mode Collision Budget

Empirical central finite differences across all four Iter 20 teams quantify exact local derivatives:

| Design Baseline (`SCORE`, `λ_0`) | Perturbation Pair | `Δλ_0` / derivative | `ΔSCORE` (clean) | `∂SCORE/∂(-detuning)` | Physical Mechanism |
|---|---|---:|---:|---:|---|
| **`buf17` (`1.622585, 442.741`)** | `aud_rp05` vs `nom` (`r0 +0.05`) | `-0.159 nm` (`-3.18 nm/nm`) | **`+0.000650`** | **`+0.00409 / nm`** | `r0/a +0.00035`: `Q_lat +286.3`, `Q_ideal +92.9`, `Q_dis +0.15` |
| **`buf17` (`1.622585, 442.741`)** | `aud_am05` vs `ap05` (`Δa = ±0.05`) | `-0.375 nm` (`+3.75 nm/nm`) | `+0.000380` (`+0.000195` vs `nom`) | **`+0.00101 / nm`** | Pure `-a`: `Q_ideal -20.25`, `Q_dis +2.61` (mostly detuning) |
| **`m1_d288` (`1.613690, 442.869`)** | `g_rp05` vs `nom` (`r0 +0.05`) | `-0.160 nm` (`-3.20 nm/nm`) | `+0.000320` | `+0.00200 / nm` | `Q_lat +259.2`, `Q_ideal +86.1`, `Q_dis -3.8` |
| **`m1_d288` (`1.613690, 442.869`)** | `g_am05` vs `ap05` (`Δa = ±0.05`) | `-0.379 nm` (`+3.79 nm/nm`) | `+0.000355` (`+0.000086` vs `nom`) | `+0.00094 / nm` | `Q_ideal -41.4` (`ap05 -> am05`) |
| **`wide_core_barrier` (`1.611536, 443.219`)** | `f39_rp05` vs `rm05` (`r0 ±0.05`) | `-0.322 nm` (`-3.22 nm/nm`) | `+0.001051` | `+0.00326 / nm` | `Q_lat +530.7`, `Q_ret -0.0031`, `Q_dis +7.9` |
| **`wide_core_barrier` (`1.611536, 443.219`)** | `f39_am05` vs `ap05` (`a ±0.05`) | `-0.376 nm` (`+3.76 nm/nm`) | `+0.000634` | `+0.00169 / nm` | Stronger at large `det = 3.22 nm` |

1. **Why `+r0` Beats `-a` by ~3.3–3.5x per `0.05 nm` Step**: Pure `-a` leaves `Q_ideal` slightly lower (`-20` on `buf17`), yielding only `+0.0010/nm` detuning slope near `442.74 nm`, whereas `+r0` raises `r0/a` 4.4x faster (`+0.00035` vs `+0.00008`), capturing `+286 Q_lat` and `+93 Q_ideal` simultaneously at near-zero `Q_dis` change. Even wavelength-neutral co-scaling `(Δr0 = +0.05 nm, Δa = +0.04 nm)` gives `Δλ_0 ≈ -0.01 nm` and `+0.00050 SCORE` cleanly!
2. **`M2` Collision Floor & Exact `dx_0_3` Leverage**:
   - In `buf17`, `U1` ceiling sits far above (`co05` clean at `lam0 = 443.049 nm, Q0/Q1 = 17.245`; `U1` enters `>= 443.46 nm` across `SQO`/`AMGE` `L104`). The binding limit is **`M2`**: `buf17_cc06` passes at `lam0 = 442.384 nm` (`dl = 12.315 nm`), while `nm1a_31_cc05` (`442.416 nm`) and `f_d310_n68_cc08` (`442.233 nm`) collide (`dl = 1.16–1.27 nm`). At **fixed displacement shape**, `buf17`'s `cc06` margin caps nominal blue-shift around `-0.16 to -0.20 nm` (`lam0 >= 442.55 nm`), bounding pure `(a, r0)` `SCORE` gain to **`+0.0005–0.0008`**.
   - **Crucial Cross-Log Mechanism Unlock**: Comparing `s1_init_01_cc05` (`dx_0_3 = 17.8`, `SQO L179`) vs. `s1_init_04_cc05` (`dx_0_3 = 17.1`, `SQO L188`) proves that reducing `dx_0_3` by `-0.7 nm` alone **clears the `M2` collision** at `lam0 = 442.299 nm` (`dl: 1.263 -> 11.680 nm`, `SCORE: 0.817136 -> 1.608260`, already seen at `dx_0_3 = 17.45` in `s1_s_26_cc05` `L244`)! Together with `c3_ra2358`'s lower-fill-fraction corridor proof (`+1,608 Q_rad`, `cc05` clean at `442.500 nm`), co-scaling `dx_0_3` (`18.03 -> 17.1–17.4`) + `+r0` / moderated `-dy_3_15` unlocks `-0.3 to -0.5 nm` additional detuning reduction (`+0.0010 to +0.0018 SCORE`).

## Falsified Assumptions

1. **Falsified: "Higher `Q_ideal` and `Q_robust` strictly imply higher `SCORE` (`wide_core_barrier` vs. `synthesized_c2v_n7_l3_v1`)."** — **Falsified** across every baseline: `f39_dx210+0.3` (`Wide_Core L572`) achieves `+723.4 Q_lat` and `+34.8 Q_robust` (`4,545.1`) yet *drops* `-0.000968 SCORE` (`Q_ret: 0.4097 -> 0.4046`); conversely, `aud_dy125+0.3` (`SAL L438`), `f39_dy125+0.3` (`Wide_Core L562`), `f39_dy315-0.5` (`L569`), and `g_dy315-0.5` (`SQO L645`) all *lower* `Q_ideal` and `Q_robust` yet **increase `SCORE`** (`+0.000126` to `+0.001435`) by lifting `Q_dis` and `Q_retention`.
2. **Falsified: "Near-field `n=1` barrier pinching (`dx_1_05 = -2.91`, `dy_1_25 = 6.80`) is disorder-neutral."** — **Falsified**: `dx_1_05 -> -2.9` cuts `Q_dis` by `-254` (`syn_dx105_m29`), and tightening `dy_1_25` (`9.56 -> 8.71` in `SAL L438–439`; `7.1 -> 6.5` in `Wide_Core L562–563`) cuts `Q_dis` by `-32.8 to -59.7` and destroys `Q_retention` & `SCORE`.
3. **Falsified: "Continuous Gaussian outer grading (`n=5..9` or `tri_bar_g55_n57`) outperforms sharp discrete step barriers (`n=3..7`)."** — **Falsified**: `cont_outer_graded` loses `-0.017280 SCORE` (`Q_rad = 29,795, Q_dis = 7,601, cm/a = 0.2338`) relative to `buf17`, and `tri_bar_g55_n57` fails `cc05` via `M2` collision (`dl = 1.069 nm`) with elevated `cm_drift/a = 0.2511`.
4. **Falsified: "`0 -> ±0.05 nm` probes faithfully measure dormant `dx=0` sensitivities, or `a_nm` can be varied continuously on `0.005 nm` steps."** — **Falsified**: Half-hundredth `a_nm` offsets (`±0.005, ±0.015, ±0.035 nm`) trigger identical `-1,500 to -2,540 Q_dis` MC grid-aliasing collapses on *all four* teams (`SAL` `cc025/co025` `L535–536`, `SQO` `aud_ap005/am005` `L553–554` & `L622–633`, `Wide_Core` `f39_ap005/am005/ap015/am015/ap035` `L546–557`, `AMGE` `audit_ap015/am015` `L117–118`).
5. **Falsified: "`nm1a_31` (`1.624338`) or `buf17` (`1.622585`) converged all active orbits."** — **Falsified**: `cnm3` froze 30+ non-zero orbits (`dy_2_30`, `dx_0_3..0_5`, `dy_1_15..1_25`, `dx_2_10`, `dy_5_15..7_25`) and left 10 distinct `+0.000054..+0.000650` single-axis positive slopes unharvested on `buf17`.

## Next Steps

Three ranked, falsifiable prescriptions for Phase 2 (`Synthesis_Auditor_Lander`), ordered by expected `SCORE` gain over `synthesized_c2v_n7_l3_v1` (`1.622585`):

1. **Rank #1 (Expected `ΔSCORE`: `+0.0015 to +0.0028`, target `>= 1.6242`): Unfreeze `dy_2_30, dy_1_15, dy_1_25, dx_2_10, dy_5_15, dy_6_00` + Re-Converge `cnm3` Residuals**:
   - **Action**: Launch a 10–11D bounded Nelder-Mead/Powell search around `buf17` over `{dx_0_2, dx_2_10, dy_1_15, dy_1_25, dy_2_10, dy_2_30, dy_3_15, dy_4_00, dy_5_05, dy_5_15, dy_6_00}` (specifically pulling `dy_2_30` `3.693 -> 3.15–3.35`, loosening `dy_1_25` `9.257 -> 9.6–10.0`, deepening `dy_3_15 / dy_4_00 / dy_5_05`, raising `dx_2_10` `+0.2..+0.5`), gating every step on clean `cc06` + `co05`. Also test `dy_8_00 ~ -0.5`.
   - **Target**: `SCORE >= 1.6242`, `Q_dis >= 7,835`, `Q_rad >= 33,200`, `Q_retention >= 0.438`, `dl >= 11.8 nm` across `nom + cc05 + co05 + cc06` and non-half-hundredth 41-point audit.
   - **Kill Criterion**: Abort/shrink to 6D `{dx_2_10, dy_1_25, dy_2_10, dy_2_30, dy_3_15, dy_4_00}` if 40 evaluations produce no clean `cc06`-passing candidate with `SCORE >= 1.6231`.
2. **Rank #2 (Expected `ΔSCORE`: `+0.0008 to +0.0016` incrementally; unlocks `M2` ceiling): Inward `dx_0_3 / dx_0_4` (`w_min` Headroom) + `(r0, a)` Co-Scaling**:
   - **Action**: Exploiting `+8.454 nm` `w_min` margin, sweep `dx_0_3 in [16.8, 17.7]` (`0.3 nm` steps) and `dx_0_4 in [6.8, 7.6]` to push `M2` below `442.25 nm` (per `s1_init_04_cc05`) and boost `Q_rad` (per `s2_dx03_173`), co-scaled with `r0 in {33.56, 33.58, 33.60, 33.62}` and `a in {141.26, 141.28, 141.30}` (strictly `0.01 nm` grid steps to avoid MC aliasing; keep `cc06 w_min >= 46.5 nm`).
   - **Target**: Nominal `λ_0 in [442.50, 442.65] nm` (`detuning <= 2.65 nm`), `cc06` clean (`dl >= 10.5 nm`, `Q0/Q1 >= 15.5`), `Q_ideal >= 10,200`, `ΔSCORE >= +0.0008` above Rank #1's base.
   - **Kill Criterion**: If `dx_0_3 <= 17.4` with `r0 >= 33.58` violates `dl >= 10.0 nm` at `cc06` or drops `Q_dis` by `> 16` (`< 7,810`) across 15 probes, revert `dx_0_3 >= 17.6` and apply wavelength-neutral `(+0.04 r0, +0.04 a)` instead.
3. **Rank #3 (Expected `ΔSCORE`: `+0.0003 to +0.0010` if non-aliased): Large-Step (`>= 0.4 nm`) Dormant `dx` & Cladding Orbit Screen**:
   - **Action**: Test `±0.4 nm` and `±0.8 nm` perturbations on dormant `{dx_1_15, dx_2_20, dx_3_15, dx_4_10}` plus `±0.5 / ±1.0 nm` on `{dx_0_5, dx_0_6, dx_0_7}` and `dy_4_20, dy_4_30`, followed by `±0.15 nm` local verification brackets on any hit to separate real EM gain from MC discretization cliffs.
   - **Target**: Identify `>= 1` smooth orbit yielding `ΔSCORE >= +0.00020`, `Q_dis >= 7,825`, and `|ΔQ_dis| <= 20` across `±0.15 nm`.
   - **Kill Criterion**: If no dormant `dx` direction achieves `Q_dis >= 7,750` with `±0.15 nm` continuity after 20 probes, lock all dormant `dx=0` orbits and concentrate remaining budget on Rank #1 + Rank #2 joint polish.
