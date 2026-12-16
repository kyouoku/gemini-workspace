# Team Output — Iteration 25
Task: gemini-workspace
Date: 2026-12-17T02:29:44+09:00
Agents: Iter25_Gradient_And_Ceiling_Challenger Track2_SmoothBasis_Deep_Optimizer Track2_HighQworst_Nx34_Synthesis_Explorer Track1_Smooth_W1_InDomain_Optimizer Final_Synthesis_And_Verification_Lander
Team cost: $0.2269 (Cumulative: $7.1648)
New Best: YES (Best so far: 2.583487 at iter 25)

## Current Score (official eval run by the harness after the team finished)
  "Q_robust_sigma3": 15844.248,
  "Q_sys_min": 255135.857,
  "Q_worst": 15844.248,
  "Q_retention": 0.0441,
  "Vm_over_lambda_n_cubed": 3.1955,
  "dVm_rel_sigma3nm": 0.0118,
  "dVm_sys_max": 0.0743,
  "cm_drift_over_a": 0.1351,
  "Q0_over_Q1": 100.0,
  "Q0_over_Q1_sys_min": 100.0,
  "delta_lambda_nm": 8.937,
  "delta_lambda_sys_min": 5.537,
  "lambda0_nm": 444.18,
  "detuning_nm": 4.18,
  "Gamma_GaN": 0.8425,
  "S_wall": 1.4425,
  "w_min_nm": 58.347,
  "aspect_ratio": 2.7276,
  "slab_shape": "nanobeam",
  "regime": "A_airbridge",
  "all_6_targets_met": true,
  "trust_region_status": "ood",
  "ood_distance": 0.4186,
  "solver_converged": true,
  "elapsed_sec": 5.0456,
  "peak_ram_mb": 284.7
}
SCORE: 2.583487

[eval] WARN: Candidate entered OOD region (ood_distance=0.4186); Colab GPU / HP Z840 3D FDTD checkpoint validation recommended (FR-CAL-04).

## Git Log (recent commits)
fbb5a7c iter 24: task=gemini-workspace cost=$0.2106 cumulative=$6.9379 score=1.983745
78c8b2e iter 23: task=gemini-workspace cost=$0.2789 cumulative=$6.7273 score=1.946303
06ed012 Adopt Research Policy rev4 and Evaluator v4.2 (Epoch 8)
fe0d070 iter 22: task=gemini-workspace cost=$2.0178 cumulative=$6.4484 score=1.632149
9132e89 iter 21: task=gemini-workspace cost=$1.6886 cumulative=$4.4306 score=1.627787
08998b8 iter 20: task=gemini-workspace cost=$2.1153 cumulative=$2.7420 score=1.622585
fc4be87 iteration19_finish
cf7bb9c iter 19: task=gemini-workspace cost=$0.2280 cumulative=$0.6267 score=1.604009
5516c40 iter 18: task=gemini-workspace cost=$0.1533 cumulative=$0.3987 score=1.590301
dc58d38 iter 17: task=gemini-workspace cost=$0.1212 cumulative=$0.2454 score=1.572325

## Agent: Iter25_Gradient_And_Ceiling_Challenger
Cost: $0.0314 | Duration: 209s | Steps: 39 | Tool Calls: 29 | Est Tokens: 31382


Matched single- and co-scaled perturbation pairs from `Synthesis_And_Promotion_Lander/probe_log.jsonl` (`L49–L112`) expose which axes are exhausted versus still positively sloped around `L110` (`SCORE = 1.983745`, `Q_worst = 12,679.228`, `dl_sys_min = 5.804 nm`, `S_wall = 1.5224`, `lambda0 = 444.208 nm`):

| Axis / Perturbation (Exact Probe Pair) | Parameter Delta | $\Delta\text{SCORE}$ | $\Delta Q_{\text{worst}}$ | $\Delta (\Delta\lambda_{\text{sys,min}})$ | $\Delta S_{\text{wall}}$ | Marginal Slope & Status |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Downward `r0` (`L101 -> L102`)** | `r0: 31.30 -> 31.26` (`-0.04 nm`) | `+0.000289` | `+12.56` | `-0.005 nm` | `-0.0012` | **`-0.0072 SCORE/nm`**, **`-314 Qw/nm`**, **`+0.030 Sw/nm`** (**UNEXHAUSTED**) |
| **Co-scaled `(r0, t)` (`L107 -> L108`)** | `(31.26, 170.8) -> (31.24, 170.7)` | `+0.000606` | `+6.42` | `+0.005 nm` | `-0.0005` | **Positive on ALL 4 metrics** (`lam: 444.243 -> 444.236`) (**UNEXHAUSTED**) |
| **Co-scaled `(r0, t)` + `hy` (`L110 -> L112`)** | `(31.24, 170.6, -2.05/1.95) -> (31.22, 170.5, -2.04/1.94)` | `-0.000413` | **`+2.75` (`12,682.0`)** | `-0.007 nm` | **`-0.0003` (`1.5221`)** | `Q_w` & `S_wall` still improving at `r0=31.22`; `SCORE` dipped only via weaker `hy` |
| **Pure `t` downward (`L95 -> L104`)** | `t: 170.8 -> 170.3` (`-0.50 nm`) | `-0.000879` | `-0.52` | `-0.007 nm` | `+0.0006` | Blue-shifts `lam` `-0.162 nm` (`444.217 -> 444.055`), cuts `AR` `-0.0080` (`2.7222`) |
| **Pure `t` upward (`L95 -> L103`)** | `t: 170.8 -> 171.3` (`+0.50 nm`) | **`-0.011677`** | `+0.48` | **`-0.170 nm`** | `-0.0005` | **Red-side `dl_sys` cliff** above `lam >= 444.25 nm` (`lam = 444.378`) |
| **Quadratic `end_tap` (`L91 -> L96`)** | `end_dx/dy: (-4.0, 1.5) -> (-4.3, 1.6)` | **`+0.000306`** | `-0.33` | **`+0.005 nm`** | `0.0000` | Monotonic climb from `0/0` (`1.974843`) to `-4.3/1.6` (`1.982475`) (**UNEXHAUSTED**) |
| **`Hermite-Y` at fixed `L_y=600` (`L108 -> L110`)** | `t: -0.1 nm`; `dy_m/dy2: (-2.02,1.92) -> (-2.05,1.95)` | **`+0.000595`** | **`+8.91`** | **`+0.005 nm`** | **`-0.0004`** | `|dy_m| > dy2` (`-2.05/+1.95`) at `L_y=600` lifts all 4 metrics (**UNEXHAUSTED**) |
| **`Hermite-Y` tightening `L_y` (`L72 -> L73 -> L74`)** | `(-2.0,1.9,600) -> (-2.1,2.1,590)` | `-0.001030` | **`+22.09`** | `-0.036 nm` | **`-0.0009`** | `L_y < 600` and `dy2 = |dy_m|` cuts `S_wall` (`1.5244`) but shrinks `dl_sys` |
| **2-Stage `erf` shift (`L37 -> L60`)** | `(0.085, 0.006) -> (0.0855, 0.0055)` | `-0.000023` | `-4.48` | **`+0.008 nm` (`5.802`)** | `+0.0006` | Extends `dl_sys_min` (`+0.008 nm`) to offset downward `(r0, t)` `dl_sys` drag |
| **`a0` perturbation (`L100 <- L95 -> L99`)** | `132.83 <- 132.85 -> 132.87` | `-0.00123 / -0.00800` | `-6.09 / +4.02` | `-0.024 / -0.106 nm` | `-0.0003 / +0.0004` | `dl_sys` ridge at `132.845–132.850`; `132.83` boosts `Q_sys` `+3,412` (`131.5k`) |
| **`W_beam` upward (`L71 -> L90`)** | `W_beam: 540.0 -> 540.2` (`+0.2 nm`) | **`-0.012954`** | **`+30.46`** | **`-0.201 nm`** | **`-0.0016`** | High `Q_w`/`S_wall` slope (`+152 Qw/nm`) blocked by `lam=444.295` red-side `dl_sys` drop |
| **`y0` inward (`L95 -> L106`)** | `y0: 102.0 -> 101.9` (`-0.1 nm`) | **`-0.023311`** | **`+32.18`** | **`-0.336 nm`** | **`-0.0029`** | Strong `Q_w`/`S_wall` slope (`+322 Qw/nm`) blocked by `dl_sys` drop (`5.801 -> 5.465`) |

**Key Finding for Mandate 1**: The promoted champion has **not** exhausted four smooth axes: (1) co-scaled downward `(r0, t)` below `(31.24, 170.6)` toward `(30.85–31.20, 169.5–170.4) nm` (already verified in `L112` to raise `Q_worst = 12,682.0` and cut `S_wall = 1.5221`), (2) stronger quadratic outer end-taper (`end_dx in [-4.5, -5.8] nm`, `end_dy in [1.55, 1.75] nm`, `end_p in [1.6, 2.6]`), (3) asymmetric `Hermite-Y` (`dy_m = -2.08..-2.25 nm`, `dy2 = +1.92..+2.05 nm` with `L_y >= 600 nm` fixed), and (4) `2-stage erf` (`delta_c in [0.0852, 0.0860]`, `delta_c2 in [0.0052, 0.0058]`) to supply `+0.008–0.015 nm` `dl_sys_min` headroom.

---

### 2. Three-Way Basin Comparison (`Champion` vs. `N_x=34` High-`Q_worst` vs. `W=543/cx2` Low-`S_wall`)

| Metric | Promoted Champion (`L110`) | `N_x=34` High-`Q_worst` (`L30`, `Call #9190`) | Low-`S_wall` (`L24`, `Call #9172`) | `N_x=34` `a0=132.85` (`L60`, `Call #9265`) | `N_x=33` `L9650` (`L56`, `Call #9260`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`SCORE` (v4.2)** | **`1.983745`** | `0.768412` | `1.730031` | `0.522808` | `1.471395` |
| **`Q_worst`** | `12,679.2` | **`14,082.9`** (`+11.1%`) | `13,555.3` (`+6.9%`) | `13,908.9` | `12,584.1` |
| **`Q_sys_min`** | `128,527.7` | **`229,166.4`** | `96,725.3` | `138,404.0` | `168,678.4` |
| **`Q_ideal` (`Q_rad`/`Q_lat`)** | `249.6k` (`273.9k`/`2.82M`) | **`288.0k`** (`313.1k`/`3.59M`) | `206.2k` (`234.9k`/`1.69M`) | `234.2k` (`256.4k`/`2.70M`) | `247.4k` (`271.0k`/`2.85M`) |
| **`S_wall` / `Gamma_GaN`** | `1.5224` / `0.8361` | `1.5284` / `0.8368` | **`1.4603`** / **`0.8406`** | `1.5256` / `0.8362` | `1.5881` / `0.8310` |
| **`Q0/Q1` (nom / sys)** | **`100.0 / 100.0`** | `2.826 / 2.784` | **`100.0 / 100.0`** | `1.845 / 1.716` | **`100.0 / 100.0`** |
| **`dl_nom / dl_sys_min`** | `6.872` / **`5.804 nm`** | `2.005` / `1.964 nm` | **`9.079`** / `3.460 nm` | `2.547` / `2.268 nm` | `6.769` / `2.407 nm` |
| **`lambda0_nm` / `cm_drift`** | `444.208` / `0.0875` | **`441.179`** / `0.4676` | `444.328` / **`0.0799`** | `443.966` / `0.5489` | `443.095` / `0.2806` |

**Quantitative Physical Separation**:
1. **Why `N_x = 34` (`L30`) gains `+1,403.7` `Q_worst` yet collapses `Q0/Q1` and `dl`**: Comparing `L60` (`N_x=34`, `a0=132.85`, `lam=443.966 nm`) against `N_x=32` baselines isolates `N_x: 32 -> 34` at fixed `L_beam=9600 nm`: adding 2 mirror periods per side shrinks the outer unetched end-stubs (`~670 -> ~400 nm`), boosting Bragg reflectivity (`Q_sys_min -> 229k`) and core delocalization (`+1.4k Q_worst`), but pulls a higher-order longitudinal/cladding mode into the cavity band (`Q0/Q1: 100.0 -> 1.845/1.716`, `dl: 7.05 -> 2.55/2.27 nm`, `cm_drift: 0.085 -> 0.549`). In `L30`, blue-shifting `lambda0 = 441.179 nm` additionally triggers the `< 442.8 nm` competing-mode intrusion (`443.8–446.5 nm` band). Notably, **`N_x = 33, L_beam = 9650 nm` (`L56`) preserves `Q0/Q1 = 100.0 / 100.0`** and `Q_sys_min = 168.7k` even without `Hermite-Y` or `end-tap`, proving `N_x = 33` avoids the `N_x = 34` competing-mode binding.
2. **Why the Low-`S_wall` Variant (`L24`) drops `-5.619 nm` across systematic corners (`9.079 -> 3.460 nm`)**: Comparing `L24` (`W=543, y0=101, cx2=+0.012`), `L26` (`W=540, y0=102, cx2=+0.012, lam=443.624 nm`: `dl_nom=8.314 -> dl_sys=3.462 nm`), and `L48` (`W=543, y0=101.5, cx2=0, lam=445.18 nm`: `dl_nom=8.129 -> dl_sys=3.288 nm`) separates two causes: (i) `cx2 > 0` (`+0.004..+0.015`) flattens the inner cavity potential well, softening `M1` separation by `-4.5 to -5.7 nm` at systematic corners even when `lambda0 = 443.6 nm`, and (ii) widening `W_beam >= 540.2` / narrowing `y0 <= 101.9` red-shifts the `+5 nm t / -3 nm r0` corner across the `lambda0 >= 444.25 nm` `dl_sys` cliff (already `-0.170 nm` for just `+0.5 nm` `t` in `L103`).
3. **Can smooth envelopes + co-scaled `(r0, t, W_beam, y0)` bridge both basins?**
   - **No** via `cx2 > 0` or `N_x = 34` at `L_beam = 9600 nm`.
   - **Partially Yes (testable bridge)**: Because `e5_W5402` (`L90`) and `e6_aud_y0_m01` (`L106`) were tested *without* downward `(t, a0)` compensation (so `lambda0` drifted into `444.24–444.30 nm`), pairing gentle `(W_beam = 540.3–541.2 nm, y0 = 101.6–101.9 nm)` with downward `(r0, t)` (`30.9–31.2 nm, 168.5–170.2 nm`, holding `lambda0 in [443.7, 444.10] nm`), asymmetric `Hermite-Y + dy4` (`dy_m = -2.1..-2.3, dy2 = +1.9..+2.1`), `2-stage erf`, and stronger `end-tap` (`end_dx ~ -4.5..-5.5`) can pull `Q_worst` toward `12,800–13,200` and `S_wall` toward `1.49–1.51` while keeping `dl_sys >= 5.75 nm`. Testing `N_x = 33` (`L_beam = 9600–9750 nm`) with the Champion's `2-erf + Hermite-Y + end-tap` is an untested bridge to `13,000+` `Q_worst`.

---

### 3. Track 1 `in_domain` `Gamma_GaN` vs. `Q0/Q1_sys_min` Trade-Off Audit

Across all `56` Iteration 24 Track 1 probes (`50` in `Track1_Track3_Speciation_Architect/probe_log.jsonl`, `6` in `Synthesis_And_Promotion_Lander/probe_log.jsonl`):
- **Single-mode floor**: `best_track1.py` (`w1_dy0=+0.65, t=166.8, r0=34.25, a=143.6, mg_dy=12.4, mg_lx=430, mg_ny=1.85`) achieves `Q0/Q1_sys_min = 6.093 >= 5.0` and `dVm_rel = 0.0654`, `Q_worst = 1,510.0`, `SCORE = 0.660059`, but fails `Gamma_GaN = 0.7349 < 0.75` and `cm_drift = 0.5597 > 0.50`. `t1e5_pindxm04_t168_a1434` lifts `Q_worst` to `1,649.5` (`Q_rob = 2,004.9`), still at `Gamma_GaN = 0.7362`.
- **Empirical `Gamma_GaN >= 0.75` wall**: Every global attempt to raise `Gamma_GaN` above `0.742` (`t >= 171`, `w1_dy0 >= 1.1`, or `w1_dy0 <= 0` with `mg_dy = 14–21, mg_lx = 300–350` such as `t1_r2_pinch2_lx320_mg18_t173` reaching `Gamma_GaN = 0.7512, cm_drift = 0.3245, Q_rad = 8,998.7`) pulled a competing W1 guided mode into the bandgap, dropping `Q0/Q1_sys_min` to **`0.28–3.92`** (`SCORE = 0.001–0.441`).
- **Why multi-scale alternating transverse + axial `erf` shaping has NOT been tested on Track 1**: In `best_track1.py`, `row_decay_y = exp(-((|n|-1)/1.85)^2)` shifts rows `|n| = 2` (`+8.6 nm`) and `|n| = 3` (`+3.8 nm`) **outward**, creating a wide 3-row waveguide pocket that supports the competing `M1` mode as soon as `t >= 170` or `mg_dy >= 14`. Replacing monotonic `row_decay_y` with a **Track-2-inspired `Hermite-Y` transverse barrier** (strong positive `|n|=1` core `dy_1 ~ +14–18 nm` over compact `L_x1 ~ 240–290 nm`, **inward negative `|n|=2..3` shoulder pinch** `dy_sh ~ -3 to -7 nm` over `L_x2 ~ 450–650 nm`, and `w1_dy0 ~ -1.0 to 0.0 nm` at `t = 170–172 nm, a = 141.5–142.8 nm`) plus **multi-hole axial `erf` compression (`dx_m` on `|n|=1..2`)** directly targets `Gamma_GaN >= 0.752` and `cm_drift <= 0.45` while squeezing `M1` out of the mode-gap (`Q0/Q1_sys_min >= 5.0`). However, Track 1's `S_wall ~ 2.8–2.9` keeps its parametric ceiling around `Q_worst ~ 2,000–3,500`, well below Track 2 unless full-coordinate `adjoint_25d` reshapes inner holes.

---

## Falsified Assumptions

1. **FALSIFIED — "On the promoted `DFM-1D` manifold, `r0 = 31.24 nm, t = 170.6 nm` and `end_dx = -4.3, end_dy = +1.6 nm` have already reached zero marginal slope."**
   - *Evidence & Mechanism*: `e7_r3122_t1705_hy204` (`L112`) lifted `Q_worst` to `12,681.976` and cut `S_wall` to `1.5221` (and `Q_sys_min` to `128,799.3`), trailing `L110` on `SCORE` only because its `Hermite-Y` was stepped back (`-2.04/1.94` vs `-2.05/1.95`); meanwhile `end_tap` climbed monotonically across `(-4.0, 1.5) -> (-4.3, 1.6)` (`L91 -> L96`) with no overshoot tested up to `-5.5 / +1.7`.
2. **FALSIFIED — "`W_beam = 543 nm, y0 = 101 nm, cx2 = +0.012` (`S_wall = 1.4603`) only lost `dl_sys_min` because of `lambda0 = 444.328 nm` red detuning, and can be bridged directly by blue-shifting `a0` or adding `2-erf + end-tap`."**
   - *Evidence & Mechanism*: `e2_w540_y102_a1322_cx012_dy2+25` (`L26` in Track2_Env) already sits at `lambda0 = 443.624 nm` and `W=540, y0=102`, yet `cx2 = +0.012` still collapsed `dl_sys_min` to `3.462 nm` (from `8.314 nm` nominal). Even `cx2 = +0.004` (`L64`) dropped `dl_sys_min` to `3.064 nm`. Positive `cx2` intrinsically weakens systematic-corner `M1` suppression.
3. **FALSIFIED — "`N_x = 34, L_beam = 9600 nm` only failed `Q0/Q1 >= 5.0` in `e2_nx34` (`lam = 441.18 nm`) due to blue-shifted `< 442.8 nm` competing-mode intrusion."**
   - *Evidence & Mechanism*: `e4_nx34_L9600_leader` (`L60` in Track2_Env) sits at `lambda0 = 443.966 nm` (`a0=132.85`, identical parameters to `N_x=32` except `N_x=34`) and still collapsed to `Q0/Q1 = 1.845 / 1.716`, `dl = 2.547 / 2.268 nm`, and `cm_drift = 0.5489`. Truncating 34 periods inside `9600 nm` structurally binds a competing mode, whereas `N_x = 33, L_beam = 9650 nm` (`L56`) preserves `Q0/Q1 = 100.0 / 100.0`.
4. **FALSIFIED — "Pure monotonic Track 1 `W1` widening (`w1_dy0 >= 1.1`), outer pinching (`w1_dy0 <= 0` with outward `|n|=2,3` `mg_ny_decay`), or slab thickening (`t >= 171 nm`) can jointly clear `Gamma_GaN >= 0.75` and `Q0/Q1_sys_min >= 5.0`."**
   - *Evidence & Mechanism*: Across 56 Track 1 probes in Iter 24, every monotonic/outward-shoulder perturbation reaching `Gamma_GaN >= 0.742` (`t1_r2_pinch2`: `0.7512`, `t1_w4`: `0.8125`) bound a second W1 mode (`Q0/Q1_sys_min = 0.28–3.92`).

---

## Next Steps

Below are **three ranked, concrete, falsifiable prescriptions** for Iteration 25 Phase 2 (`Final_Synthesis_And_Verification_Lander`), ordered by expected `SCORE` and verification impact (note: `eat_ctl.py grad-probe` is not implemented, so execute via `eat_ctl.py probe` / `eat_ctl.py eval` alongside `FR-CAL-04` 3D FDTD):

### Rank 1 (Highest Leverage — Exploit Unexhausted Slopes on Track 2 `N_x = 32` Champion): Co-Scaled `(r0, t)` Downward + Asymmetric `Hermite-Y`/`dy4` + Extended `2-Stage Erf` + `End-Tap`
- **Actionable Design**: Seed from `eat/candidate/cavity_design.py` (`dfm1d_nx32_2erf_hermite_y_endtap_v1`) and jointly sweep the four unexhausted smooth axes while explicitly pinning `lambda0 in [443.85, 444.18] nm` (below the `444.25 nm` red-side `dl_sys` cliff):
  1. Co-scale `(r0, t)` downward to `r0 in [30.80, 31.22] nm`, `t in [168.8, 170.5] nm` (`AR <= 2.74`, `2r0 >= 61.6 nm`);
  2. Strengthen asymmetric `Hermite-Y` at fixed `L_y in [600, 615] nm`: `dy_m in [-2.08, -2.28] nm`, `dy2 in [1.95, 2.08] nm` (plus optional small `dy4 in [-0.25, +0.25] nm`);
  3. Extend quadratic outer end-tap (`n_tap_start in {27, 28}`, `end_dx in [-4.5, -5.6] nm`, `end_dy in [1.55, 1.75] nm`, `end_p in [1.5, 2.5]`) and nudge `2-stage erf` (`delta_c in [0.0852, 0.0860]`, `delta_c2 in [0.0052, 0.0058]`, `L_m in [655, 665] nm`, `L_m2 in [1130, 1165] nm`);
  4. Test gentle `(W_beam = 540.3–541.0 nm, y0 = 101.7–101.95 nm)` ONLY when `t <= 169.8 nm` and `a0 <= 132.80 nm` keep `lambda0 <= 444.10 nm`.
- **Expected Gain**: Push `SCORE` from `1.983745 -> >= 1.990–2.015`, `Q_worst` from `12,679 -> >= 12,800–13,100`, `S_wall` from `1.5224 -> <= 1.505`, and `dl_sys_min >= 5.82 nm` across a verified 8+ point local neighborhood plateau (`min SCORE >= 1.97`).
- **Kill Criteria (Falsification)**: Kill any branch that drops `dl_sys_min < 5.75 nm` or violates `lambda0 <= 444.22 nm` or fails `>= 1.983745` across an 8-point `(a0 +- 0.02, r0 +- 0.02, t +- 0.5, y0 +- 0.1)` stability audit within `<= 35` probes.

### Rank 2 (Bridge `N_x = 33` High-`Q_worst` + Mandatory `FR-CAL-04` 3D FDTD Circuit Breaker): Test `N_x = 33` Multi-Basis Bridge & Package 3D FDTD Grounding Batch
- **Actionable Design**:
  1. Test `N_x = 33` (`L_beam in [9620, 9760] nm`, `a0 in [132.55, 132.85] nm`, `r0 in [31.15, 31.35] nm`, `t in [169.5, 170.8] nm`) equipped with `2-stage erf + Hermite-Y + end-tap` (which was never tested on `N_x = 33`, where `L56` already held `Q0/Q1 = 100.0/100.0` and `Q_sys_min = 168.7k`);
  2. Export the Rank 1 Champion (`dfm1d_nx32_...`), `e2_nx34_L9600_a1318_t170_dc100_Lm640`, `e2_w543_y101_t1695_a1322_cx012`, `Track2_Topology_And_Shielding_Explorer/best_ansatz.py`, `a11_ssh_wall_u3_dc09`, `best_track1.py` / `t1e5_pindxm04`, `best_track3.py`, `Track4/best_ansatz.py`, and frozen `baseline_l3_iter22.py` into a deterministic `FR-CAL-04` 3D FDTD grounding manifest (nominal + systematic corners + MC) to test whether the `lam < 442.8 nm` competing mode and `lam >= 444.25 nm` `dl_sys` cliff are physical in 3D Maxwell.
- **Expected Gain**: Either `N_x = 33` with `Hermite-Y + end-tap` breaks `Q_worst >= 13,200` alongside `dl_sys >= 5.5 nm` (`SCORE >= 1.985`), OR `FR-CAL-04` 3D FDTD resolves whether Track 2's `441.2 nm` / `S_wall = 1.46` Pareto variants are actually single-mode in true 3D Maxwell before Epoch 9 recalibration.
- **Kill Criteria (Falsification)**: Kill the `N_x = 33` bridge if after `<= 15` probes no `N_x = 33` variant clears BOTH `Q0/Q1_sys_min >= 50` and `dl_sys_min >= 5.20 nm` with `SCORE >= 1.95` (while still retaining `e2_nx34` and `e2_w543` in the mandatory `FR-CAL-04` 3D FDTD batch).

### Rank 3 (Track 1 `in_domain` Gate Closure): Alternating-Sign `Hermite-Y` Transverse Shoulder Pinch + Multi-Hole Axial `erf` on `W1`
- **Actionable Design**: Seed from `eat/candidates/Track1_Track3_Speciation_Architect/best_track1.py` (`infinite_slab`, `N = 728`, `ood_distance = 0.0`), set `t in [170.5, 172.5] nm`, `r0 in [33.8, 34.15] nm`, `a in [141.5, 143.0] nm`, and replace monotonic `row_decay_y` with an **alternating-sign transverse profile** (`w1_dy0 in [-1.5, 0.0] nm` outer W1, strong compact `|n|=1` core `dy1 in [13.5, 17.5] nm` over `L_x1 in [240, 300] nm`, and **inward shoulder pinch on `|n|=2..3`** `dy_sh in [-2.5, -6.5] nm` over `L_x2 in [450, 650] nm`) combined with **smooth axial `erf` compression on `|n|=1..2`** (`dc_ax in [0.005, 0.020]`, `L_ax in [280, 420] nm`).
- **Expected Gain**: Pull `M0` into the central GaN core (`Gamma_GaN: 0.7349 -> >= 0.752`) and lock centroid (`cm_drift_over_a: 0.560 -> <= 0.44`) while pinching `|n|=2..3` expels the competing `M1` mode (`Q0/Q1_sys_min >= 5.2`), lifting `Q_worst` from `1,510 -> >= 2,200` and `SCORE` from `0.660 -> >= 0.90` strictly `in_domain`.
- **Kill Criteria (Falsification)**: Kill Track 1 parametric envelope tuning if after `<= 25` `in_domain` (`ood_distance == 0.0`) probes no candidate clears ALL FOUR of `Gamma_GaN >= 0.750`, `cm_drift_over_a <= 0.48`, `dVm_rel_sigma3nm <= 0.18`, and `Q0/Q1_sys_min >= 5.0` with `Q_worst >= 1,800` (escalating Track 1 directly to full-coordinate 2.5D/3D adjoint optimization `adjoint_25d` after `FR-CAL-04`).

## Agent: Track2_SmoothBasis_Deep_Optimizer
Cost: $0.0365 | Duration: 5394s | Steps: 128 | Tool Calls: 57 | Est Tokens: 36527

Nx=32 smooth-basis polish (dfm1d_nx32_smoothbasis_v1) reached SCORE=1.986893, Q_worst=12695.663, Q_ideal=251220.1, dl_sys=5.831nm, S_wall=1.5210, 8/8 neighborhood audit clean.

# EAT Iteration 25 Report — `Track2_SmoothBasis_Deep_Optimizer` (`DFM-1D` Smooth Multi-Basis Deep Optimization)

- **Role**: `Track2_SmoothBasis_Deep_Optimizer`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Starting Baseline**: Iter 24 Promoted Champion `eat/candidate/cavity_design.py` (`dfm1d_nx32_2erf_hermite_y_endtap_v1`, `SCORE = 1.983745`, `Q_worst = 12,679.228`, `Q_ideal = 249,569.779`, `delta_lambda_sys_min = 5.804 nm`, `S_wall = 1.5224`, `lambda0_nm = 444.208 nm`)
- **Final Exported Candidate**: `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py` (`dfm1d_nx32_smoothbasis_v1`, Official Probe `Call #10030`: **`SCORE = 1.986893`**, **`Q_worst = 12,695.663`**)

---

## Hypothesis

1. **Higher-Order & Decoupled Smooth Multi-Basis Extensions**: Decoupling the Gaussian-Hermite transverse decay lengths (`L_y_nm` for core pinch `dy_m` vs `L_y2_nm` for shoulder flare `dy2`), testing higher smooth even transverse modes (`dy4_nm * u_y4^4 * exp(-0.5 * u_y4^2)`), adding a 3rd smooth `erf` axial compression stage (`delta_c3, L_m3_nm`) or weak axial Hermite pitch (`cx2`), and refining the outer-mirror adiabatic termination (`n_tap_start`, `end_dx_nm`, `end_dy_nm`, `end_p`) will further suppress radiative/sidewall scattering and widen `delta_lambda_sys_min` without introducing Bloch-matching cliffs.
2. **Constant-$\lambda_0$ Minimax Ridge Co-Optimization**: Because `delta_lambda_sys_min` is governed by the balance across $\pm\Delta r_{\text{global}}, \pm\Delta t$ systematic corners around $\lambda_0 \approx 444.20\text{–}444.24\text{ nm}$ (while `beam_length_nm` controls the unpatterned end-stub reflection phase around `9600 nm`), multi-stage derivative-free optimization (coordinate-pattern search + tight-simplex bounded Nelder-Mead aligned to the constant-$\lambda_0$ ridge) can jointly optimize `(r0, t, a0, beam_length_nm, L_m2, delta_c2, dy_m, L_y, dy2, L_y2, end_dx, end_dy, end_p)` to raise `SCORE`, `Q_worst`, and `delta_lambda_sys_min` while lowering `S_wall`.

---

## Experiments

All experiments were executed strictly inside `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/` using local fabrication pre-checks (`ansatz_gen.py`) and black-box `eat_ctl.py probe` calls (`probe_runner.py` -> `probe_log.jsonl`, 232 logged probes spanning `Calls #9465–#10029`, plus `test_r3123.py` `Call #9462` and final `best_ansatz.py` confirmation `Call #10030`):

1. **Exp 1 — Smooth Multi-Basis Exploratory Screening (`exp1_basis_scout.py`, 26 probes)**:
   - Tested decoupled `L_y_nm` vs `L_y2_nm` (`500–720 nm`), `dy4_nm = ±0.5 nm` (`L_y4 = 650, 850 nm`), stronger `Hermite-Y` (`dy_m = -2.20..-2.40`, `dy2 = 2.15..2.40`), 3rd `erf` stage (`delta_c3 = ±0.003, L_m3 = 2000 nm`), weak `cx2 = ±0.002`, outer end-tap variants (`n_tap_start = 27–29`, `end_p = 1.5, 2.8`), and global steps in `(r0, t, W_beam, y0, a0, beam_length_nm)`.
2. **Exp 2 — End-Tap, `beam_length_nm` Phase, `erf` & Core Sensitivity Probes (`exp2_dl_and_endtap_probe.py`, 21 probes)**:
   - Quantified `end_tap` contribution (`tap_off` vs `end_p = 3.5, 4.5`, `n_tap_start = 30`), fine `beam_length_nm` phase sweep (`9560, 9580, 9620, 9640 nm`), primary/secondary `erf` derivatives (`dc1, Lm1, dc2, Lm2`), and `(y0, W_beam, a0, t)` sensitivities.
3. **Exp 3 — Fine End-Tap / `L_beam` Refinement + Initial 8D Nelder-Mead (`exp3_dfo_stage1.py`, 38 probes)**:
   - Scanned `beam_length_nm = 9596–9608 nm` and `n_tap_start = 31, 32`, discovering `s3a_tap31_dx43_dy16_p20` (`SCORE = 1.985092`, `Q_worst = 12,682.9`, `dl_sys = 5.819 nm`), followed by a 30-evaluation 8D Nelder-Mead run (`s3b_nm_01..30`).
4. **Exp 4 — Multi-Pass Coordinate & Coupled-Pattern Search (`exp4_pattern_search.py`, 52 probes)**:
   - Evaluated 50 single-axis and constant-$\lambda_0$-coupled directions (`r0+t`, `dy_m+dy2`, `dc1+Lm1`, `y0+W_beam`, small `dy4 = ±0.08 nm`, `dc3 = ±0.0004`, fine `L_beam ± 1, 3 nm`, and end-tap parameters) plus Pass 2 extrapolation/half-step polish, lifting `SCORE` to **`1.985555`** (`s4p1_06_end_p_m06`: `n_tap_start = 31, end_p = 1.4`).
5. **Exp 5 — Fine Ridge Combinations + Tight-Simplex 6D Nelder-Mead (`exp5_fine_ridge_nm.py`, 39 probes)**:
   - Tested 14 ridge-aligned multi-parameter combinations (reaching `1.986245` via `s5a_r3122_t17052_Lm1175`), followed by a 25-evaluation tight-simplex 6D Nelder-Mead over `(r0_nm, t_nm, L_m2_nm, dy_m_nm, dy2_nm, beam_length_nm)`, reaching **`1.986418`** (`s5b_nm_17`).
6. **Exp 6 — Two-Stage Complementary Tight-Simplex 6D Nelder-Mead Polish (`exp6_final_nm.py`, 44 probes)**:
   - Stage 6A (22 evals) optimized `(L_y_nm, L_y2_nm, delta_c2, end_dx_nm, end_dy_nm, end_p)` to **`1.986810`** (`s6a_20`).
   - Stage 6B (22 evals) co-optimized `(r0_nm, t_nm, a0_nm, L_m2_nm, dy_m_nm, dy2_nm)` to **`1.986893`** (`s6b_20`, `Call #10011`).
7. **Exp 7 — Remaining-Axes Micro-Check, 8-Point Stability Audit & Export (`exp7_audit_and_export.py`, 16 probes + final `best_ansatz.py` `Call #10030`)**:
   - Verified optimality over `(delta_c, L_m_nm, y0_nm, beam_width_nm)` (`s7_*`: `1.981558–1.985265`), audited an 8-point neighborhood (`a0 ± 0.02 nm`, `r0 ± 0.02 nm`, `t ± 0.50 nm`, `y0 ± 0.10 nm`), exported `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, and confirmed `SCORE = 1.986893` via `Call #10030`.

---

## Results

### Iter 24 Champion vs. Iter 25 Smooth Multi-Basis Champion (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric | Frozen L3 (`baseline_l3_iter22.py`) | Iter 24 Champion (`eat/candidate/cavity_design.py`) | **Iter 25 Best (`eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, `Call #10030`)** | Delta vs Iter 24 |
| :--- | :---: | :---: | :---: | :---: |
| **`SCORE` (v4.2)** | `0.095727` | `1.983745` | **`1.986893` (`20.76x` L3)** | **`+0.003148`** |
| **`Q_worst`** (`Q_robust_sigma3`) | `286.575` (`Q_sys_min`) | `12,679.228` | **`12,695.663` (`44.30x` L3)** | **`+16.435`** |
| **`Q_sys_min`** | `286.575` | `128,527.711` | `127,709.869` (`445.6x` L3) | `-817.842` |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10,495.4` | `249,569.8` (`273.9k` / `2,822.1k`) | **`251,220.142` (`275.9k` / `2,812.1k`)** | **`+1,650.3`** |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `3.1372` | `3.1394` (Tier-2 `[2.0, 3.5]`) | `+0.0022` |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` | `0.0350` / `0.0792` | `0.0351` / `0.0798` (both `<= 0.10`) | Stable |
| **`cm_drift_over_a`** | `0.1981` | `0.0875` | **`0.0852`** (`<= 0.50`) | **`-0.0023`** |
| **`Q0/Q1` (nom / sys_min)** | `16.749` / `5.505` | `100.0` / `100.0` | **`100.0` / `100.0`** (Tier-2 `>= 10`) | Preserved |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `6.872` / `5.804` | **`6.883` / `5.831`** | **`+0.011 / +0.027 nm`** |
| **`lambda0_nm` (`detuning_nm`)** | `442.599` (`2.599`) | `444.208` (`4.208`) | `444.238` (`4.238`, `[435, 445]`) | `+0.030 nm` |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5224` | **`0.8363` / `1.5210` (`-28.2%` vs L3)** | **`+0.0002 / -0.0014`** |
| **Fabrication Gates** | `N=790, AR=2.3877` | `N=128, AR=2.7305, w_min=58.32nm` | **`N=128, 2r0=62.415nm, t=170.592nm, AR=2.7332, w_min=58.385nm, w_edge=135.258nm`** | **100% PASS** |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `ood` (`0.4451`) | `ood` (`0.4462`) | Needs 3D FDTD |

- **8-Point Neighborhood Stability Audit around `dfm1d_nx32_smoothbasis_v1` (`Calls #10022–#10029`)**:
  - `a0 ± 0.02 nm`: `SCORE = 1.986015 / 1.981428`, `Q_worst = 12,687.6 / 12,699.4`, `dl_sys = 5.816 / 5.762 nm`
  - `r0 ± 0.02 nm`: `SCORE = 1.986525 / 1.986198`, `Q_worst = 12,700.2 / 12,690.6`, `dl_sys = 5.825 / 5.824 nm`
  - `t ± 0.50 nm`: `SCORE = 1.986083 / 1.979237`, `Q_worst = 12,695.2 / 12,696.0`, `dl_sys = 5.825 / 5.715 nm`
  - `y0 ± 0.10 nm`: `SCORE = 1.967996 / 1.975633`, `Q_worst = 12,723.1 / 12,662.4`, `dl_sys = 5.558 / 5.692 nm`
  - All 8 neighbors maintained `Q0/Q1_sys_min = 100.0` and smooth basin behavior (`SCORE in [1.9680, 1.9865]`).
- **Key Physical Mechanisms Confirmed**:
  1. Concentrating the outer-mirror adiabatic termination onto the final two mirror holes (`n_tap_start = 31`, `end_dx = -4.2015 nm`, `end_dy = +1.5343 nm`, `end_p = 1.5598`) while leaving `|n| = 28..30` unperturbed improved `SCORE` (`+0.0013` over `n_tap_start = 28`) and widened `dl_sys_min` vs `tap_off` (`5.704 -> 5.831 nm`).
  2. Decoupling transverse Gaussian-Hermite decay lengths (`L_y1 = 602.01 nm`, `L_y2 = 595.45 nm`), extending the secondary `erf` shoulder (`L_m2 = 1192.14 nm`, `delta_c2 = 0.00601`), and co-tuning `(r0 = 31.2075 nm, t = 170.592 nm, a0 = 132.852 nm, beam_length_nm = 9600.16 nm)` jointly lowered `S_wall` (`1.5224 -> 1.5210`), raised `Q_worst` (`12,679.2 -> 12,695.7`) and `Q_ideal` (`249.6k -> 251.2k`), and widened `dl_sys_min` (`5.804 -> 5.831 nm`).

---

## Falsified Assumptions

1. **FALSIFIED — "Adding a quartic transverse Gaussian-Hermite mode (`dy4 != 0`), a 3rd axial `erf` stage (`delta_c3 != 0`), or weak axial Hermite pitch (`cx2 != 0`) around the converged 2-erf + Hermite-Y basin improves `SCORE` or pushes `delta_lambda_sys_min >= 6.0 nm`."**
   - *Evidence & Mechanism*: Both moderate (`dy4 = ±0.5 nm`: `SCORE = 1.9216–1.9513`, `dl_sys = 5.060–5.305 nm`; `delta_c3 = ±0.003`: `SCORE = 1.3302–1.8208`, `dl_sys = 1.856–4.141 nm`; `cx2 = ±0.002`: `SCORE = 1.8045–1.9409`, `dl_sys = 3.987–5.319 nm`) and tiny (`dy4 = ±0.08 nm`: `SCORE = 1.9789–1.9803`, `dl_sys = 5.737–5.750 nm`; `delta_c3 = ±0.0004`: `SCORE = 1.9487–1.9771`, `dl_sys = 5.324–5.693 nm`) perturbations degraded `dl_sys_min` and `SCORE`. Around the converged minimax basin, extra axial/transverse polynomial lobes detune `lambda0` away from `~444.2 nm` and soften the systematic-corner bandgap margin.
2. **FALSIFIED — "Large `beam_length_nm` shifts (`±20–200 nm`) or coarse-stepped 8D Nelder-Mead (`maxfev = 30`) can climb across the `DFM-1D` minimax ridge."**
   - *Evidence & Mechanism*: Shifting `beam_length_nm` to `9560 / 9580 / 9620 / 9640 / 9800 nm` caused oscillatory Fabry-Perot end-stub mode interactions (`dl_sys = 2.746 / 2.096 / 4.908 / 1.456 / 0.554 nm`, crashing to `SCORE = 0.000627` at `9800 nm`). Likewise, coarse 8D Nelder-Mead (`s3b_nm_01..30`) stepped off the `~0.05 nm`-wide `lambda0` minimax ridge and spent its budget contracting back (`max SCORE = 1.983016 < 1.985092`). Only tight-simplex Nelder-Mead (`dr0 ~ 0.010–0.015 nm`, `dt ~ 0.04–0.06 nm`) stayed inside the ridge and converged cleanly (`1.986893`).
3. **FALSIFIED — "Low-dimensional smooth basis tuning alone can push `delta_lambda_sys_min >= 6.0 nm` and `Q_worst >= 15,000` simultaneously under Evaluator v4.2."**
   - *Evidence & Mechanism*: Across 232 probes spanning all smooth basis extensions (`2-erf`, `3-erf`, `cx2`, decoupled `Hermite-Y`, `dy4`, outer end-tap, and global `(r0, t, a0, W_beam, y0, L_beam)`), `s5b_nm` and `s6a/s6b` tightly saturated at `SCORE = 1.986893` (`dl_sys_min = 5.831 nm`, `Q_worst = 12,695.7`). Higher-`Q_worst` / lower-`S_wall` points (e.g., `s2_dc2_002`: `Q_worst = 12,981.1`; `s1_r305_t1675`: `Q_worst = 12,875.7, S_wall = 1.5080`; `s1_W542_y1022`: `Q_worst = 12,915.0`; `s2_L9560`: `Q_worst = 13,331.7`) universally traded off `dl_sys_min` (`2.75–5.48 nm`).

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`)**: Because `dfm1d_nx32_smoothbasis_v1` has `ood_distance = 0.4462` (`ood`) and `beam_length_nm` exhibits sharp end-stub sensitivity around `9600 nm`, run Colab GPU / HP Z840 PyMeep 3D FDTD validation (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) on `eat/candidates/Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py` alongside Iter 24's champion to verify whether the `dl_sys_min = 5.831 nm` ceiling and end-stub phase sensitivity are physical in 3D Maxwell.
2. **All-Hole 2.5D/3D Adjoint Optimization (`adjoint_25d`)**: Seed per-hole coordinate optimization from `best_ansatz.py` (`SCORE = 1.986893`) with explicit systematic-corner `delta_lambda_sys_min >= 6.0 nm` and `S_wall` minimax objectives to break past the low-dimensional envelope saturation (`5.831 nm` / `12.7k`).
3. **Regime B (`SiO2` / Sapphire) Evaluation**: Benchmark `dfm1d_nx32_smoothbasis_v1` and thicker-slab (`t <= 200 nm`) co-scaled variants under Regime B substrate conditions.

## Agent: Track2_HighQworst_Nx34_Synthesis_Explorer
Cost: $0.0457 | Duration: 4669s | Steps: 137 | Tool Calls: 62 | Est Tokens: 45689

Breakthrough: dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1 reached SCORE=2.567919 (+29.45%), all_6_targets_met=true, Q_worst=15747.077, Q_sys_min=247316.1, Q_ideal=334831.0, S_wall=1.4457, dl_sys=5.463nm.

# Iteration 25 Report — Track2_HighQworst_Nx34_Synthesis_Explorer (`N_x = 34` + Low-`S_wall` Cross-Synthesis)

**Evaluator**: v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`), `eval_epoch: 8`  
**Starting Baseline**: Iter 24 Promoted Champion (`eat/candidate/cavity_design.py`, `dfm1d_nx32_2erf_hermite_y_endtap_v1`, Official Probe `Call #9470`: `SCORE = 1.983745`, `Q_worst = 12,679.228`, `Q_ideal = 249,569.8`, `Q_sys_min = 128,527.7`, `delta_lambda_sys_min = 5.804 nm`, `S_wall = 1.5224`, `Gamma_GaN = 0.8361`, `all_6_targets_met = false`)  
**Frozen Comparison Baseline**: `eat/archive/baseline_l3_iter22.py` (`SCORE = 0.095727`, `Q_worst = 286.575`, `S_wall = 2.1177`)  
**Final Exported Candidate**: `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py` (`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1`, Official Probe `Call #9963`: **`SCORE = 2.567919`**, **`Q_worst = 15,747.077`**, **`all_6_targets_met = true`**)

---

## Hypothesis

1. **Higher-Period & Low-`S_wall` Cross-Synthesis (`N_x >= 33` + `W_beam > 540 nm` + Phase 2 Envelopes)**: The Iter 24 Phase 1 Pareto outliers (`e2_nx34_L9600_a1318_t170_dc100_Lm640`: `Q_worst = 14,082.9, Q0/Q1 = 2.8/2.8`; and `e2_w543_y101_t1695_a1322_cx012`: `Q_worst = 13,555.3, S_wall = 1.4603, dl_sys_min = 3.460 nm`) failed `SCORE` because they lacked Phase 2's softened two-stage `erf`, Gaussian-Hermite transverse shaping (`Hermite-Y`), and quadratic outer-mirror adiabatic termination (`end_tap`) and operated at suboptimal `(lambda0, W_beam, L_beam)` corners.
2. **Unlocking Tier-2 `Q_worst >= 15,000` & `all_6_targets_met = true`**: Combining `N_x = 34` (`N = 136`) with a slightly widened low-`S_wall` solid-core ridge (`W_beam = 543–543.8 nm, y0 = 101.5–102.0 nm`), softened two-stage `erf` compression (`delta_c ~ 0.074, L_m ~ 710 nm; delta_c2 ~ 0.012, L_m2 ~ 1210 nm`), strengthened `Hermite-Y` (`dy_m ~ -2.9 nm, dy2 ~ +2.8 nm, L_y ~ 560 nm`), quadratic `end_tap`, and tuned `(a0, t, L_beam)` will simultaneously suppress `M1` (`Q0/Q1 = 100.0/100.0`), lower `S_wall < 1.45`, widen `delta_lambda_sys_min > 5.4 nm`, and lift `Q_worst > 15,500`, unlocking `all_6_targets_met = true`.
3. **Cliff-Free Manufacturing Plateau**: Auditing the local neighborhood (`L_beam ± 1 nm`, `a0 ± 0.04 nm`, `t ± 0.3 nm`, `r0 ± 0.03 nm`, `y0 ± 0.1 nm`, `W_beam ± 0.2 nm`) will identify a smooth, cliff-free interior plateau away from the `L_beam >= 9626 nm` and `W_beam >= 544 nm` mode boundaries.

---

## Experiments

162 automated black-box `eat_ctl.py probe` evaluations (`Exp 1`–`Exp 10`, `Calls #9470–#9958`) plus 1 final clean confirmation probe (`Call #9963`) on `best_ansatz.py` were executed inside `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/` using `dfm1d_synth_basis.py` and logged in `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/probe_log.jsonl`:

- **Exp 1 (`exp1_diagnostic_transplant.py`, 18 probes, `Calls #9470–#9521`)**: Verified Iter 24 champion (`ref_iter24_champ`, `Call #9470`) and `e2_nx34` baseline (`nx34_e2_repro`, `Call #9473`), transplanted Phase 2 (`2-stage erf + Hermite-Y + end-tap`) across `N_x = 33, 34, 35, 36` (`L_beam = 9600–10000 nm`) and wider beams (`W_beam = 543–546 nm`), discovering `nx34_w543_y101_p2_a1326` (`Call #9518`, `Q_worst = 14,677.4, Q0/Q1 = 100/100, S_wall = 1.4754`) and `nx36_L9600_p2` (`Call #9499`, `SCORE = 1.724745`).
- **Exp 2 (`exp2_pareto_bridge.py`, 18 probes, `Calls #9527–#9579`)**: Isolated `(W_beam, y0, delta_c, L_m, t, a0)` on `N_x = 34` (`L = 9600`), `N_x = 36` (`L = 9600–9700`), and `N_x = 32` (`W = 540–543`), discovering `nx34_w543_y1015_a1324` (`Call #9534`, `SCORE = 1.797917, Q_worst = 14,706.0, dl_sys = 3.569 nm`), `nx34_w543_y101_dc075_Lm700` (`Call #9539`, `Q_worst = 15,565.8, S_wall = 1.4493`), and `nx36_L9700_p2` (`Call #9546`, `SCORE = 1.851980, Q_worst = 13,109.1, dl_sys = 4.505 nm`).
- **Exp 3 (`exp3_nx34_nx36_unlock.py`, 18 probes, `Calls #9581–#9631`)**: Re-centered `lambda0` on `nx34_dc075`, unlocking `all_6_targets_met = true` at **`nx34_dc075_a1324_y1015` (`Call #9581`, `SCORE = 2.210431, Q_worst = 15,411.2`)**, and discovered `L_beam = 9640` widening `dl_sys_min` (`4.231 nm`).
- **Exp 4 (`exp4_nx34_dc075_climb.py`, 18 probes, `Calls #9634–#9681`)**: Tuned `a0`, `t`, `y0`, `Hermite-Y`, `L_beam = 9620` on `N_x = 34`, and tested `dc = 0.075` on `N_x = 32, 36`; **`nx34_dc075_L9620_a1322` (`Call #9671`) jumped to `SCORE = 2.490356` (`Q_worst = 15,440.6, dl_sys = 4.905 nm, met = True`)**.
- **Exp 5 (`exp5_nx34_L9620_opt.py`, 18 probes, `Calls #9685–#9733`)**: Mapped `L_beam = 9610–9635` (`L9625` `Call #9693`: **`SCORE = 2.525469, Q_worst = 15,471.1, dl_sys = 5.174 nm`**; `L9630` cliff `Q_worst = 13,547.1`), `(W_beam, y0)` (`L9620_y1018_w543`: `2.510050`; `W=544` cliff), `2-stage erf`, `Hermite-Y`, and `end-tap`.
- **Exp 6 (`exp6_joint_climb.py`, 18 probes, `Calls #9736–#9796`)**: Finely scanned `L_beam = 9623–9628` (pinpointing `L = 9626` `Q_worst` step) and combined `W_beam = 543.5, y0 = 101.7` (`L9625_w5435_y1017`, `Call #9772`: **`SCORE = 2.551638, Q_worst = 15,476.7, dl_sys = 5.361 nm`**).
- **Exp 7 (`exp7_polish_and_audit.py`, 18 probes, `Calls #9799–#9851`)**: Polished `L_beam`, `(W_beam, y0)`, `Hermite-Y` (`w5435_y1017_hy26_Ly570`, `Call #9827`: `Q_worst = 15,609.6, S_wall = 1.4502`), `2-stage erf` (`w5435_dc074_dc2_0125`, `Call #9813`: `SCORE = 2.554793`), and `y0 = 101.8` (`w5435_y1018`, `Call #9811`: `SCORE = 2.554958`).
- **Exp 8 (`exp8_final_synthesis_and_audit.py`, 18 probes, `Calls #9856–#9904`)**: Combined all winning axes at `L = 9625` (`s_L9625_dc0745_y10185_a13212`, `Call #9865`: `SCORE = 2.564056`) and `L = 9624` (`s_L96240_w5436_y1018_hy245`, `Call #9871`: `SCORE = 2.551003`), plus a 10-point neighborhood audit around `L = 9624` (`SCORE = 2.532105–2.559636`, 10/10 `met = True`).
- **Exp 9 (`exp9_final_polish.py`, 10 probes, `Calls #9908–#9935`) & Exp 10 (`exp10_peak_and_audit.py`, 8 probes, `Calls #9939–#9958`)**: Jointly polished `y0 = 101.85, a0 = 132.10, W_beam = 543.6, L_beam = 9624.0` with `Hermite-Y` up to `dy_m = -3.20, dy2 = +3.10, L_y = 550` (`hy320_Ly550`, `Call #9942`: `Q_worst = 15,810.2, S_wall = 1.4414, SCORE = 2.565166`), audited `L ± 1 nm`, `a0 ± 0.04 nm`, `t ± 0.3 nm` around `hy290` (`6/6` `met = True`, `SCORE = 2.547908–2.567919`), and exported `best_ansatz.py` (`Call #9963`, **`SCORE = 2.567919`**).

---

## Results

### Promoted Iter 24 Champion vs. Iteration 25 `Nx=34` Exported Champion (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric / Gate | Frozen L3 Baseline (`eat/archive/baseline_l3_iter22.py`) | Iter 24 Champion (`eat/candidate/cavity_design.py`, `Call #9470`) | **Iter 25 `Nx=34` Champion (`eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py`, `Call #9963`)** | Change vs. Iter 24 Champion |
| :--- | :---: | :---: | :---: | :---: |
| **Design** | `baseline_l3_iter22` (`N=790`) | `dfm1d_nx32_2erf_hermite_y_endtap_v1` (`N=128`) | **`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1` (`N=136`)** | `N_x: 32 -> 34` |
| **`SCORE` (v4.2)** | `0.095727` | `1.983745` (`20.72x` L3) | **`2.567919` (`26.82x` vs L3)** | **`+0.584174` (`+29.45%`)** |
| **`all_6_targets_met`** | `false` | `false` | **`true`** | **Unlocked** |
| **`Q_worst`** (`Q_robust_sigma3`) | `286.575` (`Q_sys_min`) | `12,679.228` | **`15,747.077` (`54.95x` vs L3)** | **`+3,067.849` (`+24.20%`)** |
| **`Q_sys_min`** | `286.575` | `128,527.711` | **`247,316.107` (`863.0x` vs L3)** | **`+118,788.396` (`1.92x`)** |
| **`Q_ideal`** (`Q_rad`/`Q_lat`) | `10,495.4` | `249,569.779` (`273.9k`/`2,822.1k`) | **`334,830.989` (`367.8k`/`3,749.2k`)** | **`+85,261.2` (`+34.16%`)** |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `3.1372` | **`3.1873`** | Tier-2 `[2.0, 3.5]` |
| **`dVm_rel_sigma3nm` / `dVm_sys_max`** | `0.1050` / `1.0167` | `0.0350` / `0.0792` | **`0.0114` / `0.0739`** | **`-67.4%` random `dVm`**, both `<= 0.10` |
| **`cm_drift_over_a`** | `0.1981` | `0.0875` | `0.1330` | `<= 0.50` |
| **`Q0/Q1` (nom / sys_min)** | `16.749` / `5.505` | `100.0` / `100.0` | **`100.0` / `100.0`** | Tier-2 `>= 10` |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `6.872` / `5.804` | **`9.010` / `5.463`** | **`+2.138 nm` nom**, `-0.341 nm` sys |
| **`lambda0_nm` (`detuning_nm`)** | `442.599` (`2.599`) | `444.208` (`4.208`) | **`444.106` (`4.106`)** | `-0.102 nm` closer to `440 nm` |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5224` | **`0.8424` / `1.4457` (`-31.7%` vs L3)** | **`+0.0063` `Gamma`**, **`-5.04%` `S_wall`** |
| **Fabrication Gates** | `N=790, AR=2.3877, w=48.66` | `N=128, AR=2.7305, w=58.32, w_edge=135.16` | **`N=136, 2r0=62.50nm, t=170.3nm, AR=2.7248, w_min=58.230nm, w_edge=137.100nm`** | **100% PASS, lower `AR`** |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `ood` (`0.4451`) | `ood` (`0.4168`) | Slightly lower `ood`, needs 3D FDTD |

### Key Verified Findings & Peak Pareto Variants
1. **Why the Cross-Synthesis Unlocked `all_6_targets_met = true` and `SCORE = 2.567919`**:
   - **Softened Two-Stage `erf` (`delta_c = 0.0743, L_m = 710 nm; delta_c2 = 0.0120, L_m2 = 1210 nm`)**: Lowering `delta_c` (`0.085 -> 0.0743`) with stronger outer-wing grading (`delta_c2: 0.006 -> 0.0120`) on `N_x = 34` pushed `Q_ideal` above `334k` and `Q_worst` past `15,400`, lifting `SCORE` from `1.7979` (`Call #9534`) to `2.2104` (`Call #9581`) once `lambda0` was centered cleanly.
   - **Slightly Wider Solid-Core Ridge (`W_beam = 543.6 nm, y0 = 101.85 nm`) + Stronger `Hermite-Y` (`dy_m = -2.90 nm, dy2 = +2.80 nm, L_y = 560 nm`)**: Cut `S_wall` from `1.5224 -> 1.4457` (and down to `1.4414` at `Q_worst = 15,810.2` in `hy320_Ly550`, `Call #9942`), raising `Q_worst` to `15,747.1` and `Gamma_GaN` to `0.8424` while holding `dl_nom = 9.010 nm` and `Q0/Q1_sys_min = 100.0`.
   - **Precision `L_beam = 9624.0 nm` Tuning**: Extending `L_beam` from `9600 -> 9624 nm` widened `delta_lambda_sys_min` from `3.590 nm` (`Call #9634`) to `5.463 nm` (`Call #9963`) while keeping `L_beam` `2.0 nm` safely inside the `L_beam <= 9625 nm` plateau.
2. **Smooth Neighborhood Plateau Verification (`Exp 10`, `Calls #9944–#9958`)**:
   - All 6 perturbations around `hy290` (`L = 9623, 9625 nm`, `a0 = 132.06, 132.14 nm`, `t = 169.7, 170.3 nm`) remained strictly `all_6_targets_met = true` with `SCORE = 2.547908–2.567919`, `Q_worst = 15,725.8–15,747.1`, `S_wall = 1.4455–1.4465`, `dl_sys_min = 5.311–5.463 nm`, and `Q0/Q1_sys_min = 100.0`. (Earlier `Exp 8`, `Calls #9873–#9904`, similarly verified 10/10 smooth neighbors around `s_L96240_w5436_y1018_hy245` with `SCORE = 2.532105–2.559636`.)
3. **Highest-`Q_worst` / Lowest-`S_wall` Pareto Variant**: `hy320_Ly550` (`Call #9942`, `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/exp10_peak_and_audit.py`) reached **`Q_worst = 15,810.180`**, **`S_wall = 1.4414`**, **`Gamma_GaN = 0.8424`**, `SCORE = 2.565166`, `dl_sys_min = 5.425 nm`, `met = True`.

---

## Falsified Assumptions

1. **FALSIFIED — "Increasing `N_x` to `34` or widening `W_beam >= 543 nm` inherently cannot achieve `Q0/Q1_sys_min = 100.0` and `delta_lambda_sys_min > 5.4 nm` alongside `Q_worst >= 15,000`."**
   - *Evidence & Mechanism*: In Iter 24, `N_x = 34` failed `Q0/Q1` (`1.7–2.8`) because `a0 = 131.8` (`lam = 441.18`) triggered the `<443.4 nm` competing mode, or `W = 540` with stiff `delta_c = 0.09–0.10` and `L_beam = 9600` destabilized `M1`. Pairing `N_x = 34` with `W_beam = 543.6 nm, y0 = 101.85 nm`, softened two-stage `erf` (`delta_c = 0.0743`), `lambda0 ~ 444.0 nm`, and `L_beam = 9624 nm` held `Q0/Q1_sys_min = 100.0`, `dl_sys_min = 5.463 nm`, and `Q_worst = 15,747.1` (`SCORE = 2.567919`).
2. **FALSIFIED — "Extending `L_beam` cleanly above `9625 nm` (to `9626–9635 nm` or `9750–10000 nm`) monotonically improves `N_x = 34` performance, or widening `W_beam >= 544 nm` stays cliff-free."**
   - *Evidence & Mechanism*: Across both `W = 543.0` (`Exp 5–6`) and `W = 543.5` (`Exp 7`), `L_beam >= 9626 nm` suffered a sharp `Q_robust_sigma3` step drop (`15,478 -> 13,569` at `w5435_L9626`, `Call #9805`, `met = False`), while `L = 9750–10000 nm` inflated `S_wall` (`1.680–1.977`). Similarly, `W_beam = 544.0 nm` (`L9620_y1018_w544`, `Call #9707`, `SCORE = 1.9395, met = False`; `L9620_y1015_w544`, `Call #9703`, `Q0/Q1 = 3.7/3.3`) hit the transverse `M1` mode-crossing boundary. Keeping `L_beam = 9624.0 nm` and `W_beam = 543.6 nm` remains strictly inside the smooth basin.
3. **FALSIFIED — "Pushing `delta_c` down to `0.070–0.073` on `N_x = 34` safely increases `Q_worst` without systematic-corner mode delocalization."**
   - *Evidence & Mechanism*: `nx34_dc070_dc2_015_a1321` (`Call #9648`, `SCORE = 0.036553`, `Q0/Q1_sys = 0.3`) and `L9625_dc073_a1320` (`Call #9765`, `SCORE = 1.337348`, `dVm_sys_max = 0.3369 > 0.20`) failed systematic corners despite `Q_worst = 15,652–15,760`. Staying at `delta_c = 0.0743` preserves `dVm_sys_max = 0.0739 <= 0.10`.

---

## Next Steps

1. **Mandatory 3D FDTD Grounding (`FR-CAL-04`, Colab GPU / HP Z840 PyMeep)**:
   - Include `eat/candidates/Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py` (`dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1`, `SCORE = 2.567919`, `Q_worst = 15,747.1`, `ood_distance = 0.4168`) in the mandatory `FR-CAL-04` 3D FDTD batch validation (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) alongside Iter 24's `N_x = 32` design (`1.983745`) to confirm whether the `N_x = 34` `Q_worst` gain, `L = 9625->9626` boundary, and `lambda0 ~ 443.4 nm` competing-mode threshold hold in full 3D Maxwell.
2. **All-Hole 2.5D/3D Adjoint Optimization (`adjoint_25d`) Seeded from `best_ansatz.py`**:
   - Use `best_ansatz.py` as the starting seed for all-hole continuous coordinate adjoint optimization to push `S_wall < 1.40`, `Q_worst > 16,500`, `dl_sys_min >= 6.0 nm`, `Gamma_GaN >= 0.85`, and center `lambda0` toward `440–442 nm` while maintaining `Q0/Q1_sys >= 10` and `dVm_sys_max <= 0.08`.
3. **Regime B (`SiO2` / Sapphire Substrate) Check**:
   - Benchmark `dfm1d_nx34_L9624_w5436_2erf_hy290_endtap_v1` and thicker-slab (`t = 180–195 nm`, `AR <= 2.80`) `N_x = 34` variants under Regime B substrate conditions.

## Agent: Track1_Smooth_W1_InDomain_Optimizer
Cost: $0.0563 | Duration: 4953s | Steps: 155 | Tool Calls: 76 | Est Tokens: 56320

Track 1 smooth Gaussian-Hermite transverse barrier (smooth_hermite_w1_modegap_c2v_t1_v1) lifted SCORE=0.702295 (+6.40%), Q_worst=1675.663 (+10.97%), Gamma_GaN=0.7394, in_domain (ood=0.0).

# EAT Iteration 25 — Track 1 Smooth-Envelope `in_domain` Cavity Optimizer Report

- **Role**: `Track1_Smooth_W1_InDomain_Optimizer`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Exported Track 1 Champion**: `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`smooth_hermite_w1_modegap_c2v_t1_v1`, Call #9995 -> `SCORE = 0.702295`, `Q_worst = 1,675.663`, `in_domain`)

---

## Hypothesis

1. **H-t1i25-smooth-hermite-w1-transfer**: Replacing the discrete `|n|==2` row hack (`dy2_loc_nm = -1.7`) in `pinned_w1_modegap_hetero_c2v_t1_v1` (`SCORE = 0.660059`, `Q_worst = 1,510.0`) with a $C^\infty$-smooth Gaussian-Hermite transverse barrier shaping across inner cladding rows (`dy_bar * vb^2 * exp(1 - vb^2) * exp(-0.5*(x0/L_bar)^2)` plus `(1 + hy_n2 * v^2) * exp(-v^2)`), co-optimized with `(a_nm, r0_nm, t_nm, mg_dy_nm, mg_lx_nm)` via automated Nelder-Mead, will keep `trust_region_status = "in_domain"`, lift `Q_worst`, `Q_rad`, `Gamma_GaN`, and `SCORE`, and preserve clean systematic-corner single-mode margins (`Q0/Q1_sys_min >= 5.0`, `delta_lambda_sys_min >= 3.0 nm`).
2. **H-t1i25-axial-erf-expansion-in-w1**: Applying smooth axial `erf` expansion (`dx1_c < 0`, local core pitch stretching $a_x(0) > a$) along the W1 waveguide will lower the waveguide mode-gap edge, boosting `Q_rad`, `Q_lat`, `Gamma_GaN`, and cutting `S_wall` compared to zero axial modulation or axial compression (`dx1_c > 0`).
3. **H-t1i25-joint-gamma-cm-singlemode-closure**: Balancing moderate slab thickening (`t = 171-176 nm`), smooth Gaussian-Hermite transverse barrier compression (`dy_bar < 0`), and gentle axial `erf`/Hermite modulation (`dx1_c < 0`, `hy_x2 > 0`) on the `N = 728` W1 manifold can simultaneously satisfy `Gamma_GaN >= 0.750`, `cm_drift_over_a <= 0.50`, and `Q0/Q1_sys_min >= 5.0` inside `in_domain`.

---

## Experiments

All `172` exploration/optimization probes (`Exp 1`–`Exp 10`) and `1` final `best_ansatz.py` verification (`Call #9995`) were pre-validated against strict fabrication gates (`40 <= N <= 900`, `2r0 >= 60 nm`, `w_min >= 40 nm`, `AR <= 2.80`, `140 <= t <= 180 nm`, `max_r <= 2500 nm`, exact `C2v` symmetry, `infinite_slab`, strictly non-L3) via `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/harness.py` and logged to `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/probe_log.jsonl`.

1. **Exp 1 (`exp1_diagnostic_mechanisms.py`, 14 probes)**: Diagnosed smooth `dy_bar` vs discrete `dy2_loc`, `hy_n2`, axial `erf` compression (`dx1_c = +0.015, +0.030`) vs expansion (`dx1_c = -0.015..-0.030`, uniform and row-localized), axial Hermite `hy_x2 = +-0.30`, and `(r0=33.6-33.8, t=170-172)` shifts.
2. **Exp 2 & Exp 3 (`exp2_erf_exp_balance.py`, `exp3_centered_smooth_w1.py`; 27 probes)**: Traded `mg_dy` (`0.0–12.4 nm`) against axial `erf` expansion (`dx1_c = -0.006..-0.045`), two-stage `erf` (same-sign and opposing core/shoulder), and `a_nm = 141.4–143.4 nm` to keep `lambda0` near `440–444 nm`.
3. **Exp 4 & Exp 5 (`exp4_core_focus_and_gamma.py`, `exp5_1d_sensitivity.py`; 30 probes)**: Evaluated core-focused narrow wells (`mg_lx = 280–340 nm, w1_dy0 = 0.2–0.4`), strong barriers (`dy_bar = -2.6..-5.2`), low-fill `a = 144.2–144.8 nm`, and isolated 1-at-a-time partial sensitivities (`dx1_c = +-0.003`, two-scale `mg_lx + mg_lx2`, `hy_x2 = +-0.12`, `hy_n2`, `dy_bar = -2.6`, `t = 170.0`, `r0 = 33.8`, `w1_dy0 = 0.20, 1.00`).
4. **Exp 6 & Exp 7 (`exp6_zero_outer_shift_and_t_r0.py`, `exp7_zero_net_2erf_and_sweep.py`; 24 probes)**: Tested zero-outer-shift localized axial modulation (`-dx_loc_c * x0 * exp(-0.5*(x0/Lx_loc)^2)`), zero-net-shift two-stage `erf` (`dx1_c * Lx1 + dx2_c * Lx2 = 0`), thicker slabs (`t = 172–178 nm`), and `dy_bar`/`hy_n2` centering.
5. **Exp 8a & Exp 8b (`exp8a_bridge_search.py`, `exp8b_automated_polish.py`; 52 probes)**: Bridged winning smooth levers (`e8a_cm_bar22_ny122_t171` reached `SCORE = 0.686693`), followed by a 10-probe pattern scan and 26-evaluation 7D Nelder-Mead optimization over `(a_nm, r0_nm, t_nm, mg_dy_nm, mg_lx_nm, dy_bar_nm, ny_bar)` reaching `SCORE = 0.692382` (`e8b_nm_08`) and `Q_worst = 1,670.6` (`e8b_nm_18`).
6. **Exp 9 & Exp 10 (`exp9_final_polish_and_audit.py`, `exp10_plateau_center.py`; 25 probes) + Final Export (`Call #9995`)**: Polished `ny_bar`, `dy_bar`, `hy_n2`, `t_nm`, and `a_nm`, ran a 6-point neighborhood stability audit (`a +- 0.03`, `r0 +- 0.03`, `t +- 0.5`), and exported `best_ansatz.py` (`e10_a14345_r3425_t1720_hyn02_ny136`).

---

## Results

| Candidate (`eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/...`) | `SCORE` | `Q_worst` (`Q_rob` / `Q_sys`) | `Q_ideal` (`Q_rad` / `Q_lat`) | `Vm` | `dVm_r` / `dVm_s` | `cm_drift` | `Q0/Q1` (`nom`/`sys`) | `dl` (`nom`/`sys`) | `Gamma_GaN` / `S_wall` | Gate Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Frozen L3 Baseline** (`eat/archive/baseline_l3_iter22.py`) | `0.095727` | `286.6` (`4,483.2`/`286.6`) | `10,495.4` (`33.7k`/`15.2k`) | `2.103` | `0.105`/`1.017` | `0.198` | `16.75`/`5.51` | `12.73`/`9.09` | `0.8066` / `2.1177` | `FAIL(dVm_s)` |
| **Iter 24 Track 1 Ref** (`generated/e1_ref_best_track1.py`) | `0.660059` | `1,510.0` (`1,852.1`/`1,510.0`) | `4,173.0` (`5,481.0`/`17,486.8`) | `4.013` | `0.065`/`0.192` | `0.560` | `6.66`/`6.09` | `6.25`/`6.16` | `0.7349` / `2.9192` | `FAIL(cm, Gam)` |
| **`best_ansatz.py`** (`smooth_hermite_w1_modegap_c2v_t1_v1`, Call #9995) | **`0.702295`** | **`1,675.7`** (`1,907.3`/`1,675.7`) | **`4,352.6`** (`5,667.7`/`18,759.3`) | `4.105` | `0.171`/`0.187` | `0.543` | **`6.69`/`6.36`** | **`6.39`/`6.30`** | `0.7394` / `2.8984` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/aud_a_m003.py` (max `SCORE` probe) | **`0.703689`** | `1,664.6` (`1,897.1`/`1,664.6`) | `4,313.9` (`5,626.5`/`18,492.9`) | `4.095` | `0.191`/`0.194` | `0.540` | `6.82`/`6.44` | `6.38`/`6.29` | `0.7387` / `2.9014` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e9_t1720_a14345_ny135.py` | `0.699642` | `1,666.9` (`1,907.0`/`1,666.9`) | `4,352.5` (`5,666.2`/`18,773.0`) | `4.103` | `0.172`/`0.186` | `0.544` | `6.65`/`6.32` | `6.39`/`6.30` | `0.7394` / `2.8987` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e8b_nm_25.py` (max `Q_rob` smooth plateau) | `0.682031` | `1,536.8` (**`2,123.3`**/`1,536.8`) | `4,356.0` (`5,717.3`/`18,294.7`) | `4.085` | `0.178`/`0.198` | `0.535` | `7.07`/`6.14` | `6.30`/`6.22` | `0.7387` / `2.9023` | `FAIL(cm, Gam)` (`in_domain`) |
| `generated/e5_bar_m26_ny13.py` (`cm_drift <= 0.50` pocket) | `0.632776` | `1,469.3` (`1,853.9`/`1,469.3`) | `4,164.4` (`5,483.0`/`17,316.3`) | `4.042` | `0.253`/`0.207` | **`0.312`** | `6.51`/`5.92` | `6.26`/`6.17` | `0.7352` / `2.9162` | `FAIL(dVm, Gam)` (`in_domain`) |
| `generated/e1_erf_exp_m020_loc.py` (strong `erf` expansion) | `0.013411` | `432.6` (`2,215.8`/`432.6`) | `7,697.4` (**`10,245.9`**/`30,947.1`) | `3.198` | `0.094`/`1.209` | `0.643` | `4.22`/`0.55` | `8.42`/`2.89` | `0.7475` / `2.8217` | `FAIL(lam, dVm_s, cm, Q01, dls, Gam)` |
| `generated/e6_t175_r344_a1428_mg150.py` (`Gamma >= 0.75`) | `0.003661` | `304.4` (`2,151.4`/`304.4`) | `5,184.8` (`6,205.0`/`31,537.2`) | `3.826` | `0.172`/`2.082` | `1.037` | `5.15`/`0.44` | `7.85`/`4.56` | **`0.7536`** / **`2.7760`** | `FAIL(dVm_s, cm, Q01s)` |

### Key Verified Advances in `best_ansatz.py` (`smooth_hermite_w1_modegap_c2v_t1_v1`)
- **Geometry & Fabrication Gates (100% PASS)**: `slab_shape = "infinite_slab"`, `track = "track1_2d_topo"`, `N = 728`, `a_nm = 143.45`, `r0_nm = 34.25` (`2r0 = 68.50 nm >= 60 nm`), `t_nm = 172.0` (`AR = 2.5109 <= 2.80`), `w_min = 70.406 nm >= 40.0 nm`, `max_r = 2103.740 nm <= 2500.0 nm`, exact `C2v` symmetry, deterministic, `trust_region_status = "in_domain"` (`ood_distance = 0.0`).
- **Performance vs Iter 24 Track 1 & Frozen L3 Baseline**:
  - `SCORE`: `0.660059 -> 0.702295` (`+6.40%` over Iter 24 Track 1; **`7.34x`** frozen L3 `0.095727`).
  - `Q_worst`: `1,510.0 -> 1,675.7` (`+10.97%` over `best_track1.py`, beating `t1e5_pindxm04` `1,649.5` as well; **`5.85x`** frozen L3 `286.6`).
  - `Q_robust_sigma3`: `1,852.1 -> 1,907.3` (and `2,123.3` at neighbor `e8b_nm_25`).
  - `Q_ideal`: `4,173.0 -> 4,352.6` (`Q_rad: 5,481.0 -> 5,667.7`, `Q_lat: 17,486.8 -> 18,759.3`).
  - Systematic-corner single-mode & volume margins: `Q0/Q1_sys_min: 6.093 -> 6.363`, `dl_sys_min: 6.158 -> 6.305 nm`, `dVm_sys_max: 0.1915 -> 0.1873`, `cm_drift: 0.5597 -> 0.5427`, `Gamma_GaN: 0.7349 -> 0.7394`, `S_wall: 2.9192 -> 2.8984`.
  - Smooth neighborhood plateau confirmed (`e9_hyn2_m05_ny135` +/- `0.03 nm` in `a/r0` and +/- `0.5 nm` in `t`: `SCORE = 0.6739–0.7037`, `Q0/Q1_sys_min = 6.07–6.51`, `dl_sys_min = 6.22–6.30 nm`).

---

## Falsified Assumptions

1. **FALSIFIED — "Smooth axial `erf` pitch modulation (`dx1_c != 0`) or zero-outer-shift localized axial modulation (`dx_loc_c != 0`) transfers monotonically to Track 1 W1 without degrading `Q0/Q1_sys_min`."**
   - *Why*: Unlike 1D `DFM-1D` nanobeams (which have a wide `Q0/Q1 = 100.0` single-mode gap), the 2D `N = 728` W1 slab operates in a narrow single-mode spectral window (`dl ~ 6.3 nm`, `Q0/Q1 ~ 6.4`). Axial `erf` compression (`dx1_c > 0`, e.g. `e1_erf_comp_015_uni`: `Q_rad = 4,507`, `Q_lat = 9,432`, `Q0/Q1_sys = 0.26`) weakens confinement, while axial `erf` expansion (`dx1_c = -0.020`, `e1_erf_exp_m020_loc`) strongly boosts `Q_rad = 10,245.9`, `Q_lat = 30,947.1`, `Q_rob = 2,215.8`, and `Gamma_GaN = 0.7475` (`S_wall = 2.8217`) but pulls a competing second mode into the gap (`Q0/Q1_sys = 0.547`, `dVm_s = 1.209`), and even ultra-gentle `dx1_c = -0.0004..-0.003` or `dx_loc_c = -0.0025..-0.008` reduces `Q0/Q1_sys_min` (`2.45–4.80 < 5.0`) or raises `cm_drift` (`0.58–1.25`).
2. **FALSIFIED — "Replacing `mg_dy = 12.4 nm` with pure or dominant axial `erf` expansion + blue-shifted pitch `a <= 142.8 nm` preserves `Q0/Q1_sys_min >= 5.0`."**
   - *Why*: Dropping `a <= 142.8 nm` and `mg_dy <= 11.0 nm` (`e2_pure_erf_m045` through `e3_2erf_m008_m003_a1427`) blue-shifts `lambda0` toward `436–441 nm` near the upper W1 waveguide band edge, dropping `Gamma_GaN` (`0.701–0.739`) and causing systematic-corner delocalization (`dVm_sys_max = 0.53–3.50`, `Q0/Q1_sys_min = 0.14–1.99`).
3. **FALSIFIED — "Low-dimensional smooth W1 envelope tuning alone (`dy_bar`, `hy_n2`, `hy_x2`, `t <= 178 nm`, `r0`, `a`) closes `Gamma_GaN >= 0.750` and `cm_drift <= 0.50` simultaneously while maintaining `Q0/Q1_sys_min >= 5.0`."**
   - *Why*: Strengthening `dy_bar` to `-2.6 nm` (`e5_bar_m26_ny13`) fixes `cm_drift = 0.312 <= 0.50` with `Q0/Q1_sys = 5.92`, yet triggers disorder volume fluctuation (`dVm_rel = 0.253 > 0.20`) and stays at `Gamma_GaN = 0.7352`. Raising `t` to `172.0 nm` (`best_ansatz.py`) lifts `Gamma_GaN` to `0.7394` safely, whereas pushing `t = 175 nm, mg_dy = 15.0 nm` (`e6_t175_r344_a1428_mg150`) achieves `Gamma_GaN = 0.7536 >= 0.750` (`S_wall = 2.7760`) only by triggering a systematic-corner competing mode (`Q0/Q1_sys = 0.438`, `dVm_s = 2.082`).

---

## Next Steps

1. **All-Hole Continuous Coordinate Adjoint / Gradient Optimization (`adjoint_25d` / `grad_probe.py`)**: Seeded directly from `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` (`SCORE = 0.702295`, `Q_worst = 1,675.7`, `in_domain`), optimize individual symmetric `|n|=1..4` hole orbits `(dx, dy)` with explicit penalty constraints on `Gamma_GaN >= 0.750`, `cm_drift <= 0.50`, and `Q0/Q1_sys_min >= 5.0` to decouple the competing mode from core confinement (and transfer `e1_erf_exp_m020_loc`'s `Q_rad > 10k` physics).
2. **3D FDTD Grounding (`FR-CAL-04`)**: Include `eat/candidates/Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` in the upcoming Colab GPU / HP Z840 PyMeep 3D FDTD verification batch alongside `t1e5_pindxm04_t168_a1434.py` and `best_track1.py` to test whether the `Gamma_GaN ~ 0.74` / `Q0/Q1` competing-band boundary holds in full 3D Maxwell.

## Agent: Final_Synthesis_And_Verification_Lander
Cost: $0.0570 | Duration: 1786s | Steps: 181 | Tool Calls: 95 | Est Tokens: 57008


- **Role**: `Final_Synthesis_And_Verification_Lander` (Phase 2 Cross-Stream Synthesizer, Stress Auditor, Promoter, and Knowledge Curator)
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Iter 24 Promoted Baseline (`eat/candidate/cavity_design.py`, `e8_i24_2b7b1428`)**: `dfm1d_nx32_2erf_hermite_y_endtap_v1` (`SCORE = 1.983745`, `Q_worst = 12,679.228`, `all_6_targets_met = false`)
- **Iter 25 Phase 2 Promoted Champion (`eat/candidate/cavity_design.py` & `eat/candidates/Final_Synthesis_And_Verification_Lander/best_ansatz.py`, `eat_ctl.py eval` & `Call #10151`)**: **`dfm1d_nx34_cross_synth_decoupled_v1` (`SCORE = 2.583487`, `Q_worst = 15,844.248`, `all_6_targets_met = true`)**
- **Frozen Epoch 7 Reference (`eat/archive/baseline_l3_iter22.py`, `Call #10031`)**: `synthesized_c2_axial_pocket_outer_c2v_n7_l3_v1` (`SCORE = 0.095727`, `Q_worst = 286.575`)

---

## Hypothesis

1. **Cross-Stream Track 2 Synthesis (`Nx=34` + `Decoupled Hermite-Y` + `End-Tap` + Challenger Rank 1)**: Transplanting `Track2_SmoothBasis_Deep_Optimizer`'s decoupled transverse Gaussian-Hermite decay lengths (`L_y1 != L_y2`), outer-mirror end-taper power/start optimization (`n_tap_start`, `end_p`, `end_dx`, `end_dy`), and tight-simplex Nelder-Mead ridge optimization onto `Track2_HighQworst_Nx34_Synthesis_Explorer`'s `N_x = 34` (`N = 136`, `W_beam = 543.6 nm`, `L_beam = 9624.0 nm`) `all_6_targets_met = true` basin—paired with Challenger Rank 1's downward `(r0, t)` co-scaling and asymmetric `Hermite-Y` strengthening—will lift `SCORE` past `2.567919`, `Q_worst` past `15,800`, and `delta_lambda_sys_min` past `5.50 nm` while reducing `S_wall` and remaining strictly inside a cliff-free multi-axis manufacturing plateau.
2. **Challenger Rank 2 (`N_x = 33` Bridge) & Track 1 Cross-Synthesis (`Smooth Hermite + Pinning`)**:
   - Testing `N_x = 33` equipped with `2-stage erf + Hermite-Y + end-tap` at centered `lambda0 ~ 444.0–444.4 nm` will determine whether `N_x = 33` bridges `N_x = 32` (`1.986893`) and `N_x = 34` (`2.567919`).
   - Combining `Track1_Smooth_W1_InDomain_Optimizer`'s $C^\infty$ Gaussian-Hermite cladding barrier (`dy_bar = -2.2 nm, ny_bar = 1.36`) with `t1e5_pindxm04`'s `|n|=1` longitudinal pinning (`pin_dx1 = -0.4 nm`) will raise Track 1 `in_domain` `SCORE` and `Q_worst` above `0.702295` / `1,675.7`.

---

## Experiments

All experiments were run strictly inside `eat/candidates/Final_Synthesis_And_Verification_Lander/` using independent local geometric/gate checks and black-box `eat_ctl.py probe` / `eat_ctl.py eval` calls (zero access to `eat/eval.py` or `eat/evaluators/**`), totaling `112` probes (`Calls #10031–#10151`, excluding 1 novelty-matched reference):

1. **Phase 1 & Multi-Track Independent Audit (`audit_phase1.py` -> `phase1_audit.json`, `Calls #10031–#10039`)**:
   - Independently verified determinism (`build_cavity() == build_cavity()`), non-L3 architecture, uniform circular hole diameter `>= 60 nm`, `w_min >= 40 nm`, `w_edge >= 40 nm`, `AR <= 2.80`, slab thickness `[140, 180] nm`, footprint/`N` caps, `C_2v` symmetry, and Evaluator v4.2 scores for `baseline_l3_iter22.py`, `cavity_design.py` (Iter 24), `Track2_HighQworst_Nx34_Synthesis_Explorer/best_ansatz.py`, `Track2_SmoothBasis_Deep_Optimizer/best_ansatz.py`, `Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py`, `best_track1.py`, `best_track3.py`, `Track4_Aperiodic_BIC_Architect/best_ansatz.py`, and `Track2_Topology_And_Shielding_Explorer/best_ansatz.py`.
2. **Exp 1 & Exp 1b — Track 2 Cross-Synthesis & `Nx=33` Bridge (`exp1_cross_synth.py` 28 probes, `exp1b_combine.py` 12 probes; `Calls #10040–#10079`)**:
   - Tested decoupled `L_y1` vs `L_y2` (`500–580` vs `530–620 nm`), end-tap concentration (`n_tap_start in {28..33}`, `end_p in {1.2, 1.4, 1.5, 1.6, 2.0, 2.5}`, `end_dx`, `end_dy`), downward co-scaled `(r0, t)`, `2-stage erf` rebalancing, `(L_beam, W_beam, y0)` local curvature, 5 centered `N_x = 33` bridge trials, and joint combinations (`e1b_comb_hy305_295` reached `SCORE = 2.575029`, `Q_worst = 15,842.8`).
3. **Exp 2, 2c, 2d — Two-Stage Tight-Simplex Nelder-Mead & Synergy Polish (`exp2_ridge_opt.py` 34 new probes, `exp2c_final_polish.py` 12 probes, `exp2d_synergy.py` 8 probes; `Calls #10080–#10133`)**:
   - Stage 2A optimized `(L_y_nm, L_y2_nm, delta_c2, L_m2_nm, end_dx_nm, end_p)` to `2.579889` (`e2a_12`); Stage 2B co-optimized `(r0_nm, t_nm, a0_nm, dy_m_nm, dy2_nm, end_dy_nm)` inside the cliff-safe interior (`W_beam = 543.6 nm, L_beam = 9624.0 nm`) to `2.582165` (`e2b_06`); Exp 2c/2d converged to **`2.583487`** at **`e2c_dy2_318`** (`Call #10115`).
4. **Exp 3 — Comprehensive 14-Point Multi-Axis Stress Audit (`exp3_stress_audit.py` -> `stress_audit.json`, `Calls #10134–#10147`)**:
   - Audited `a0 ± 0.03 nm`, `r0 ± 0.03 nm`, `t ± 0.50 nm`, `y0 ± 0.10 nm`, `W_beam ± 0.20 nm`, `L_beam ± 1.00 nm`, and opposing corners `(r0 ± 0.02, t ∓ 0.30)` around `e2c_dy2_318`.
5. **Exp 4 — Track 1 Challenger Rank 3 Cross-Check (`exp4_t1_pin_check.py` -> `t1_check.json`, `Calls #10148–#10150`)**:
   - Cross-synthesized `Track1_Smooth_W1_InDomain_Optimizer/best_ansatz.py` with `pin_dx1 = -0.4 nm` (`best_track1_cross_synth.py`).
6. **Promotion, Official `eval`, Handoff Manifest & Knowledge Curation**:
   - Exported `eat/candidates/Final_Synthesis_And_Verification_Lander/best_ansatz.py`, promoted it to `eat/candidate/cavity_design.py`, verified via `eat_ctl.py --repo "." probe` (`Call #10151`) and `eat_ctl.py --repo "." eval`, generated `fr_cal_04_handoff_manifest.json`, curated `SYNTHESIS.md` / `LEARNINGS.md` / `HYPOTHESES.jsonl`, and verified `eat_ctl.py --repo "." knowledge-lint` (`issues: []`).

---

## Results

### 1. Promoted Champion Progression (`eat/candidate/cavity_design.py`, Evaluator v4.2, Regime A)

| Metric / Gate | Frozen L3 Baseline (`baseline_l3_iter22.py`, `#10031`) | Iter 24 Promoted (`dfm1d_nx32_2erf...`) | Iter 25 P1 `Nx34` (`Track2_HighQworst_Nx34`, `#10033`) | **Iter 25 P2 Final Promoted (`dfm1d_nx34_cross_synth_decoupled_v1`, `eval` / `#10151`)** | Gain vs Iter 24 / Iter 25 P1 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`SCORE` (v4.2)** | `0.095727` | `1.983745` (`20.72x` L3) | `2.567919` (`26.82x` L3) | **`2.583487` (`26.99x` vs L3)** | **`+0.599742` (`+30.23%`)** / `+0.015568` |
| **`all_6_targets_met`** | `false` | `false` | `true` | **`true`** | **Tier-1 6/6 Met** |
| **`Q_worst`** (`Q_robust_sigma3`) | `286.575` (`Q_sys`) | `12,679.228` | `15,747.077` | **`15,844.248` (`55.29x` vs L3)** | **`+3,165.02` (`+24.96%`)** / `+97.17` |
| **`Q_sys_min`** | `286.575` | `128,527.711` | `247,316.107` | **`255,135.857` (`890.3x` vs L3)** | **`+126,608.1` (`1.99x`)** / `+7,819.8` |
| **`Q_ideal`** (`Q_rad`/`Q_lat`) | `10,495.4` | `249,569.8` | `334,831.0` | **`358,936.0` (`394.5k`/`3,992.6k`)** | **`+109,366.2` (`+43.8%`)** / `+24,105.0` |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `3.1372` | `3.1873` | **`3.1955`** | Tier-2 `[2.0, 3.5]` |
| **`dVm_rel` / `dVm_sys_max`** | `0.1050` / `1.0167` | `0.0350` / `0.0792` | `0.0114` / `0.0739` | **`0.0118` / `0.0743`** | Both Tier-2 `<= 0.10` |
| **`cm_drift_over_a`** | `0.1981` | `0.0875` | `0.1330` | **`0.1351`** | `<= 0.50` |
| **`Q0/Q1` (nom / sys_min)** | `16.749` / `5.505` | `100.0` / `100.0` | `100.0` / `100.0` | **`100.0` / `100.0`** | Tier-2 `>= 10` |
| **`dl_nm` (nom / sys_min)** | `12.732` / `9.093` | `6.872` / `5.804` | `9.010` / `5.463` | **`8.937` / `5.537`** | `+2.065` nom / `+0.074` sys vs P1 |
| **`lambda0_nm` (`detuning`)** | `442.599` (`2.599`) | `444.208` (`4.208`) | `444.106` (`4.106`) | **`444.180` (`4.180`)** | Inside `[435, 445]` nm |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5224` | `0.8424` / `1.4457` | **`0.8425` / `1.4425` (`-31.9%` vs L3)** | **`-0.0799` vs Iter 24**, `-0.0032` vs P1 |
| **Fab Gates** | `N=790, AR=2.3877` | `N=128, AR=2.7305` | `N=136, AR=2.7248` | **`N=136, 2r0=62.40, t=170.20, AR=2.7276, w_min=58.347, w_edge=137.150`** | **100% PASS** |
| **Trust Region (`ood`)** | `in_domain` (`0.0`) | `ood` (`0.4451`) | `ood` (`0.4168`) | `ood` (`0.4186`) | **FR-CAL-04 3D FDTD** |

### 2. 14-Point Multi-Axis Stress Verification (`stress_audit.json`, `Calls #10134–#10147`)
- **`14/14` points strictly `all_6_targets_met = true`**, `Q0/Q1_sys_min = 100.0`, **`SCORE in [2.566311, 2.583855]`**, **`Q_worst in [15,797.6, 15,884.0]`**, **`min delta_lambda_sys_min = 5.380 nm`**:
  - `a0 ± 0.03 nm`: `SCORE = 2.566311 / 2.574612`, `Q_worst = 15,844.8 / 15,822.9`, `dl_sys = 5.380 / 5.466 nm`
  - `r0 ± 0.03 nm`: `SCORE = 2.581149 / 2.581791`, `Q_worst = 15,853.3 / 15,833.5`, `dl_sys = 5.514 / 5.522 nm`
  - `t ± 0.50 nm`: `SCORE = 2.581531 / 2.583855`, `Q_worst = 15,834.6 / 15,854.0`, `dl_sys = 5.523 / 5.536 nm`
  - `y0 ± 0.10 nm`: `SCORE = 2.575352 / 2.567602`, `Q_worst = 15,884.0 / 15,797.6`, `dl_sys = 5.454 / 5.395 nm`
  - `W_beam ± 0.20 nm`: `SCORE = 2.571595 / 2.580437`, `Q_worst = 15,824.2 / 15,863.9`, `dl_sys = 5.430 / 5.498 nm`
  - `L_beam ± 1.00 nm`: `SCORE = 2.578103 / 2.577080`, `Q_worst = 15,836.5 / 15,849.4`, `dl_sys = 5.487 / 5.473 nm`
  - Opposing corners `(r0+0.02, t-0.30)` & `(r0-0.02, t+0.30)`: `SCORE = 2.581239 / 2.582052`, `Q_worst = 15,831.7 / 15,856.0`, `dl_sys = 5.518 / 5.521 nm`

### 3. Track 1 Cross-Synthesis (`eat/candidates/Final_Synthesis_And_Verification_Lander/best_track1_cross_synth.py`, `Call #10148`)
- `t1_smooth_pindxm04` (`smooth_hermite_pinned_w1_c2v_t1_v1`) lifted Track 1 `in_domain` (`ood_distance = 0.0`, `N = 728`) from `0.702295` (`Q_worst = 1,675.7`) to **`SCORE = 0.711221`** (**`7.43x`** frozen L3), **`Q_worst = 1,725.364`** (**`6.02x`** L3), **`Q_robust = 2,064.355`**, `Q_ideal = 4,506.461` (`Q_rad = 5,954.5, Q_lat = 18,531.1`), `Q0/Q1_sys = 6.780`, `dl_sys = 6.185 nm`, `Gamma_GaN = 0.7401`, `cm_drift = 0.5578`, `w_min = 70.516 nm`, `AR = 2.5109`.

---

## Falsified Assumptions

1. **FALSIFIED — "`N_x = 33` (`L_beam = 9600–9650 nm`) with `2-stage erf + Hermite-Y + end-tap` bridges between `N_x = 32` (`1.9869`) and `N_x = 34` (`2.5835`) with `Q_worst >= 15,000`."**
   - *Evidence*: Across 5 probes (`e1_nx33_*` and wavelength-centered `e1b_nx33_*`, `Calls #10065–#10067, #10078–#10079`), `N_x = 33` saturated at `SCORE = 1.684–1.854`, `Q_worst = 13,882–13,909`, `dl_sys = 3.15–4.00 nm`, `all_6_targets_met = false` (and `L=9650` collapsed to `Q0/Q1_sys = 0.7`, `SCORE = 0.0016`).
2. **FALSIFIED — "Concentrating `end_tap` onto the outermost 2 pairs (`n_tap_start = N_x - 1`) improves `N_x = 34` the same way `n_tap_start = 31` improved `N_x = 32`."**
   - *Evidence*: On `N_x = 34`, pushing `n_tap_start` from `30 -> 31 -> 32 -> 33` (`Calls #10045–#10047`) monotonically lowered `dl_sys_min` (`5.463 -> 5.431 -> 5.381 -> 5.350 nm`) and `SCORE` (`2.5679 -> 2.5571`), whereas broadening and softening (`n_tap_start = 29, end_p = 1.6481`) raised `dl_sys_min` and `SCORE`.
3. **FALSIFIED — "Adding `pin_dx1 = -0.4 nm` onto `Track1_Smooth_W1_InDomain_Optimizer`'s $C^\infty$ Gaussian-Hermite `W1` cavity closes `Gamma_GaN >= 0.750` and `cm_drift <= 0.50` parametrically."**
   - *Evidence*: `t1_smooth_pindxm04` (`#10148`) raised `SCORE` (`0.7023 -> 0.7112`) and `Q_worst` (`1,675.7 -> 1,725.4`), and `t1_smooth_pindxm04_t173` (`#10149`) lifted `Q_worst` to `1,756.5`, yet both remained at `Gamma_GaN = 0.7401–0.7406 < 0.75` and `cm_drift = 0.5578–0.5703 > 0.50`.

---

## Next Steps

1. **Execute Mandatory `FR-CAL-04` 3D FDTD Grounding Batch (`fr_cal_04_handoff_manifest.json`)**:
   - Run Colab GPU JAX 3D FDTD and HP Z840 PyMeep MPI (`48` & `64 px/um` convergence, nominal + $\Delta r_{\text{global}} = \pm 3\text{ nm}$, $\Delta t = \pm 5\text{ nm}$, $2^\circ$–$5^\circ$ sidewall taper, $\sigma = 3\text{–}5\text{ nm}$ MC) on all 9 prioritized candidates in `eat/candidates/Final_Synthesis_And_Verification_Lander/fr_cal_04_handoff_manifest.json` (`eat/candidate/cavity_design.py`, `Track2_HighQworst_Nx34`, `Track2_SmoothBasis`, `Track2_DualZone`, `best_track1_cross_synth.py`, `Track1_Smooth_W1`, `best_track3.py`, `Track4/best_ansatz.py`, and frozen `baseline_l3_iter22.py`). Recalibrate Evaluator (`rebase-eval`) if 3D rank order shifts.
2. **All-Hole Continuous Adjoint Optimization (`adjoint_25d`) & Regime B Evaluation**:
   - After 3D grounding, seed all-hole continuous coordinate adjoint optimization from `dfm1d_nx34_cross_synth_decoupled_v1` (targeting `S_wall < 1.40`, `dl_sys >= 6.0 nm`, `lambda0 -> 440–442 nm`) and `smooth_hermite_pinned_w1_c2v_t1_v1` (to close Track 1 `Gamma_GaN >= 0.75` and `cm_drift <= 0.50`), and evaluate Track 2 (`DFM-1D`), Track 3 (`MPL-WGM`), and Track 4 (`CPC-SHU`) under Regime B (`SiO2` / sapphire, `t <= 200 nm`).

## Score History (official eval after each team; current epoch = 8)
- iteration 1 [epoch 1]: score = 0.075697 (cumulative $0.0000)
- iteration 2 [epoch 1]: score = 0.079799 (cumulative $0.0000)
- iteration 3 [epoch 1]: score = 0.279684 (cumulative $0.0000)
- iteration 4 [epoch 1]: score = 0.31301 (cumulative $0.0000)
- iteration 5 [epoch 1]: score = 0.315401 (cumulative $0.0000)
- iteration 6 [epoch 1]: score = 0.316381 (cumulative $0.0000)
- iteration 7 [epoch 1]: score = 0.521314 (cumulative $0.0000)
- iteration 8 [epoch 1]: score = 0.703705 (cumulative $0.0000)
- iteration 9 [epoch 1]: score = 0.711413 (cumulative $0.0000)
- iteration 10 [epoch 1]: score = 0.713227 (cumulative $0.0000)
- iteration 11 [epoch 1]: score = 0.717344 (cumulative $0.0000)
- iteration 12 [epoch 2]: score = 0.172899 (cumulative $0.0000)
- iteration 13 [epoch 2]: score = 0.173643 (cumulative $0.0000)
- iteration 14 [epoch 3]: score = 0.387891 (cumulative $0.0000)
- iteration 14 [epoch 3]: score = 0.387891 (cumulative $0.0000)
- iteration 15 [epoch 4]: score = 0.416487 (cumulative $0.0000)
- iteration 16 [epoch 7]: score = 1.470217 (cumulative $0.1242)
- iteration 17 [epoch 7]: score = 1.572325 (cumulative $0.2454)
- iteration 18 [epoch 7]: score = 1.590301 (cumulative $0.3987)
- iteration 19 [epoch 7]: score = 1.604009 (cumulative $0.6267)
- iteration 20 [epoch 7]: score = 1.622585 (cumulative $2.7420)
- iteration 21 [epoch 7]: score = 1.627787 (cumulative $4.4306)
- iteration 22 [epoch 7]: score = 1.632149 (cumulative $6.4484)
- iteration 23 [epoch 8]: score = 1.946303 (cumulative $6.7273)
- iteration 24 [epoch 8]: score = 1.983745 (cumulative $6.9379)
- iteration 25 [epoch 8]: score = 2.583487 (cumulative $7.1648)
