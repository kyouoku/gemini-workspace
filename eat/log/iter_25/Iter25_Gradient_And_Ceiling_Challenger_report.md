# Agent Report: Iter25_Gradient_And_Ceiling_Challenger (Iteration 25)

Dissected Iter 24 logs: downward (r0,t), quadratic end_tap, Hermite-Y, and 2-erf still unexhausted around 1.983745; Nx=33 avoids Nx=34 competing mode; issued 3 ranked prescriptions for Phase 2.

# Iteration 25 Report — `Iter25_Gradient_And_Ceiling_Challenger` (Read-Only Quantitative Forensic Analysis)

- **Role**: `Iter25_Gradient_And_Ceiling_Challenger` (Read-Only; `WriteTools` disabled)
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Strict Boundaries**: Zero edits to any file; `eat/eval.py` and `eat/evaluators/**` uninspected and untouched.
- **Target Save Path (for Supervisor)**: `eat/knowledge/raw/iter_25_Iter25_Gradient_And_Ceiling_Challenger.md`

---

## Hypothesis

1. **Unexhausted Marginal Slopes Around the Iter 24 Champion (`dfm1d_nx32_2erf_hermite_y_endtap_v1`)**: Around the promoted `SCORE = 1.983745` basin, joint downward co-scaling of `(r0, t)` below `(31.24, 170.6) nm` (paired with compensating `Hermite-Y` transverse pinching `dy_m < -2.05 nm` at fixed `L_y >= 600 nm`), stronger quadratic outer end-taper (`|end_dx| > 4.3 nm`, `end_dy ~ 1.6 nm`), and subtle `2-stage erf` rebalancing (`delta_c -> 0.0852–0.0855, delta_c2 -> 0.0055–0.0058`) retain unexhausted positive marginal slope on `SCORE`, `Q_worst`, `S_wall` reduction, and `delta_lambda_sys_min`, whereas `W_beam > 540.0 nm` and `y0 != 102.0 nm` sit on an asymmetric red-side `delta_lambda_sys_min` cliff (`lambda0 >= 444.25 nm`).
2. **Dual-Mechanism Separation of `Q_worst` / `S_wall` vs. `delta_lambda_sys_min` Across Iter 24 Track 2 Basins**:
   - The `N_x = 34, L_beam = 9600 nm` high-`Q_worst` variant (`14,082.9`) gains `+1,403.7` `Q_worst` from deeper longitudinal Bragg confinement (`+2` mirror periods) and core-flattened `cx2 > 0`, but loses `Q0/Q1` (`2.83/2.78`) and `delta_lambda` (`1.964 nm`) due to two distinct mechanisms: (i) packing `N_x = 34` periods into `9600 nm` traps a competing mode even at `lambda0 = 443.97 nm`, and (ii) blue-shifting `lambda0 < 442.8 nm` enters the fixed-window `~443.8–446.5 nm` competing-mode band.
   - The low-`S_wall` variant (`e2_w543_y101_t1695_a1322_cx012`, `S_wall = 1.4603`, `Q_worst = 13,555.3`) lowers sidewall field participation via wider `W_beam`, tighter `y0`, and `cx2 = +0.012`, yet loses `-5.619 nm` of FSR across systematic corners (`9.079 -> 3.460 nm`) because global `cx2 > 0` and `(W_beam, y0)` soften `M1` dispersion and push the `+5 nm t / -3 nm r0` corner into the red-side `delta_lambda_sys_min` drop. Consequently, `cx2 > 0` cannot cleanly bridge both basins via global envelopes alone, whereas `Hermite-Y + 2-erf + end-tap` with `(r0, t, W_beam, y0)` co-centered at `lambda0 <= 444.15 nm` (or `N_x = 33` with `Hermite-Y + end-tap`) can partially bridge `Q_worst > 12,800` and `S_wall <= 1.50` while holding `dl_sys_min >= 5.80 nm`.
3. **Track 1 `in_domain` `Gamma_GaN` vs. `Q0/Q1_sys_min` Trade-Off**: Monotonic global channel widening (`w1_dy0 >= 1.1 nm`), outer pinching (`w1_dy0 <= 0` with `mg_ny_decay >= 1.65`), or slab thickening (`t >= 171 nm`) cannot jointly clear `Gamma_GaN >= 0.75` and `Q0/Q1_sys_min >= 5.0` because raising `n_eff` over a 3-row (`|n| = 1..3`) outward-shifted W1 well binds a second guided W1 mode (`Q0/Q1_sys = 0.28–3.92`). Resolving this parametrically requires **alternating-sign multi-scale transverse shaping** (outward `|n|=1` core + inward `|n|=2, 3` shoulder pinch to expel `M1` while pulling `M0` into the GaN core) combined with **smooth multi-hole axial `erf` compression**.

---

## Experiments

Read-only quantitative finite-difference and cross-basin regression across Iteration 24 reports (`eat/knowledge/raw/iter_24_Synthesis_And_Promotion_Lander.md`, `iter_24_Track2_Envelope_And_Detuning_Optimizer.md`, `iter_24_Track2_Topology_And_Shielding_Explorer.md`, `iter_24_Track1_Track3_Speciation_Architect.md`, `iter_24_MultiTrack_Bottleneck_Challenger.md`), `eat/candidate/cavity_design.py`, `eat/candidates/Track2_Envelope_And_Detuning_Optimizer/best_ansatz.py`, `eat/candidates/Track2_Topology_And_Shielding_Explorer/best_ansatz.py`, `eat/candidates/Track1_Track3_Speciation_Architect/best_track1.py`, and all logged black-box Evaluator v4.2 probe records:
1. **`eat/candidates/Synthesis_And_Promotion_Lander/probe_log.jsonl`** (`112` probes, lines `1–112`, covering `exp1`–`exp7` around `dfm1d_nx32_2erf_hermite_y_endtap_v1` plus Track 1/3 Challenger tests).
2. **`eat/candidates/Track2_Envelope_And_Detuning_Optimizer/probe_log.jsonl`** (`80` probes, `Calls #9105–#9302`, covering Maxwell scaling, `cx2/cx4/dy2/dy4`, `N_x = 30..36`, and low-`S_wall` / high-`Q_worst` Pareto variants).
3. **`eat/candidates/Track2_Topology_And_Shielding_Explorer/probe_log.jsonl`** (`55` probes, `Calls #9101–#9285`, covering `glide_staggered`, `dual_zone_flare`, and `alt_solid_core` SSH/3-row variants).
4. **`eat/candidates/Track1_Track3_Speciation_Architect/probe_log.jsonl`** (`83` probes: `50` Track 1, `33` Track 3).

---

## Results

### 1. Local Marginal Slopes Around Promoted `dfm1d_nx32_2erf_hermite_y_endtap_v1` (`L110`)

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
