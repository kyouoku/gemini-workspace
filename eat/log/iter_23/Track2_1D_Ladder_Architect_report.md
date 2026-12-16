# Agent Report: Track2_1D_Ladder_Architect (Iteration 23)

Track 2 DFM-1D wide solid-core ladder (dfm1d_nx32_solid_core_w540_t1715_v1) reached SCORE=1.946303, Q_worst=12385.894, Q_ideal=213095.304, Q_sys_min=137295.742, dVm_sys_max=0.0747, S_wall=1.5332.

# Iteration 23 Report — Track2_1D_Ladder_Architect (`DFM-1D` Wide Solid-Core Nanobeam Ladder)

**Evaluator**: v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`), `eval_epoch: 8`  
**Final Exported Candidate**: `eat/candidates/Track2_1D_Ladder_Architect/best_ansatz.py` (`dfm1d_nx32_solid_core_w540_t1715_v1`, Official Probe `Call #8914`)  
**Frozen Reference Baseline**: `eat/archive/baseline_l3_iter22.py` (Official Probe `Call #8263`: `SCORE = 0.095727`, `Q_worst = Q_sys_min = 286.575`, `Q_robust_sigma3 = 4,483.209`, `Q_ideal = 10,495.368`, `S_wall = 2.1177`)

---

## Hypothesis

1. **Bragg-Matched `a0` & Solid-Core Dielectric Mode Locking**: In the catalog `DFM-1D` seed (`a0 = 162.0 nm`, `W_beam = 450.0 nm`, `t = 150.0 nm`, `y0 = 90.0 nm`, `r0 = 34.0 nm`), `a0 = 162 nm` places $\pi/a_0$ far above the fundamental TE dielectric band edge for a GaN solid core, yielding an extended leaky mode (`Vm = 20.50`, `Gamma_GaN = 0.5967`, `Q_ideal = 298.6`, `lam = 447.23 nm`). Shortening the mirror lattice pitch to `a0 ≈ 131–136 nm` with thicker slab (`t ≈ 168–172 nm`) and wider solid core (`W_beam ≈ 540 nm`, `y0 ≈ 102 nm`) will lock the fundamental TE dielectric mode into the center solid core, simultaneously reducing `S_wall` below the L3 baseline (`2.1177`), lifting `Gamma_GaN >= 0.80`, compressing `Vm` into `[2.0, 3.5]`, and maintaining `Q_worst` across both $\sigma = 3\text{ nm}$ random disorder and systematic $(\Delta r_{\text{global}} = \pm 3\text{ nm}, \Delta t = \pm 5\text{ nm})$ corners.
2. **Mirror Period Count `N_x` & End-Mode Suppression**: Increasing flanking mirror periods from `N_x = 28` (`L_beam = 9000 nm`) to `N_x = 32–36` (`L_beam = 9600–9960 nm`) will exponentially suppress lateral Bragg leakage (`Q_lat`) and suppress competing end-facet/band-edge modes (`Q0/Q1 >= 5.0` across all systematic corners).
3. **Co-Scaled Core Taper `dy_m < 0` & Fine-Grid Optimization**: Combining gentle inward core y-taper (`dy_m ≈ -1.2 nm`) with continuous multi-parameter polish of `(a0, t, r0, W_beam, y0, delta_c, L_m)` inside the single-mode systematic-corner corridor will maximize `SCORE` and `Q_worst` while suppressing `S_wall`.

---

## Experiments

All experiments were run as black-box evaluations via `eat_ctl.py probe` and logged in `eat/candidates/Track2_1D_Ladder_Architect/probe_log.jsonl` (185+ probes total across `seed_dfm1d.py`, `exp1_physics_map.py`, `exp2_compact_dfm1d.py`, `exp3_bridge_w550_w700.py`, `exp4a_neighborhood.py`, `exp4b_nx32_36_explore.py`, `exp5_auto_opt.py`, `exp6_coscaled_low_swall.py`, `exp7a_low_swall_explore.py`, `exp7b_nelder_mead_polish.py`, `exp8_fine_polish.py`, and `best_ansatz.py`):

- **Baseline & Seed Grounding**: Probed `eat/archive/baseline_l3_iter22.py` (`Call #8263`) and catalog `seed_dfm1d.py` (`Call #8265`).
- **Exp 1 (`exp1_physics_map.py`, 10 probes)**: Mapped `a0 in [120, 144] nm`, `W_beam in [550, 900] nm`, `t in [165, 175] nm`, and chirp sign `delta_c = ±0.08`.
- **Exp 2 (`exp2_compact_dfm1d.py`, 12 probes)**: Tested tighter `L_m = 420–550 nm`, stronger `delta_c = 0.09–0.12`, narrower `W_beam = 420–460 nm`, `dy_m = ±8 nm`, `u_m = 4 nm`, and 4-row staggered ladders (`W_beam = 660–720 nm`).
- **Exp 3 (`exp3_bridge_w550_w700.py`, 12 probes)**: Bridged `W = 540–700 nm` at `t = 170–174 nm`, discovering `exp3_w540_a134_Lm700_y102` (`Call #8363`, `SCORE = 1.070413`).
- **Exp 4a & 4b (`exp4a_neighborhood.py`, 12 probes; `exp4b_nx32_36_explore.py`, 14 probes)**: Mapped sensitivities around `W = 540, y0 = 102`, discovering the `N_x = 32, L_beam = 9600 nm` jump (`exp4a_Nx32_long`, `Call #8415`, `SCORE = 1.806706`).
- **Exp 5 (`exp5_auto_opt.py`, 38 probes)**: Automated coordinate polish from `exp4a_Nx32_long` over 11 axes (`a0, beam_width, y0, dy_m, delta_c, L_m, r0, t, u_m, dx_core, beam_length`), reaching `SCORE = 1.945455` (`Call #8503`).
- **Exp 6 (`exp6_coscaled_low_swall.py`, 36 probes)**: Co-scaled downward `(a0, t, r0)` with wider `W_beam` / lower `y0` / deeper `dy_m`, finding lower `S_wall` (`1.420–1.478`) and higher `Q_worst` (`12,907–13,136`) at `SCORE = 1.665633–1.817425`.
- **Exp 7a & 7b (`exp7a_low_swall_explore.py`, 8 probes; `exp7b_nelder_mead_polish.py`, 32 probes)**: Tested `W = 555–580 nm` and 4-row `W = 760–800 nm` at `N_x = 32`, generalized chirp exponent `p_env in {1.8, 2.3}`, `L_beam in {9700, 9800}`, decoupled `L_y`, `|n|=1` core shifts, and 8D Nelder-Mead simplex polish.
- **Exp 8 (`exp8_fine_polish.py`, 10 probes) & Final Export**: Micro-polished `(t, r0, a0, dy_m, W_beam, y0, delta_c, L_m)` and verified deterministic export in `best_ansatz.py` (`Call #8914`).

---

## Results

### Comparison Against Baselines (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric | Frozen Baseline L3 (`eat/archive/baseline_l3_iter22.py`, `Call #8263`) | Catalog `DFM-1D` Seed (`seed_dfm1d.py`, `Call #8265`) | Iter 23 Track 2 Champion (`eat/candidates/Track2_1D_Ladder_Architect/best_ansatz.py`, `Call #8914`) | Improvement vs Frozen L3 |
| :--- | :---: | :---: | :---: | :---: |
| **`SCORE`** | `0.095727` | `0.000502` | **`1.946303`** | **`20.33x`** |
| **`Q_worst`** | `286.575` (`Q_sys_min`) | `186.425` (`Q_sys_min`) | **`12,385.894`** (`Q_robust_sigma3`) | **`43.22x`** |
| **`Q_ideal`** | `10,495.368` | `298.648` | **`213,095.304`** | **`20.30x`** |
| **`Q_rad` / `Q_lat`** | `33,695.5` / `15,243.5` | `376.7` / `1,442.1` | **`233,572.4` / `2,436,601.7`** | `6.93x` / `159.8x` |
| **`Q_robust_sigma3`** | `4,483.209` | `280.902` | **`12,385.894`** | **`2.76x`** |
| **`Q_sys_min`** | `286.575` | `186.425` | **`137,295.742`** | **`479.1x`** |
| **`V_m / (lambda/n)^3`** | `2.1032` | `20.4966` | **`3.1207`** | Inside `[1.5, 5.0]` & Tier-2 `[2.0, 3.5]` |
| **`dVm_rel_sigma3` / `dVm_sys_max`** | `0.105` / `1.0167` | `0.1109` / `0.3449` | **`0.0368` / `0.0747`** | Both `<= 0.10` (Tier-2) |
| **`cm_drift_over_a`** | `0.1981` | `1.9824` | **`0.0839`** | `<= 0.50` |
| **`Q0_over_Q1` (nom / sys_min)** | `16.749` / `5.505` | `1.154` / `1.136` | **`100.0` / `100.0`** | Tier-2 `>= 10` |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `0.270` / `0.064` | **`7.166` / `5.560`** | `>= 3.0 nm` everywhere |
| **`lambda0_nm` (`detuning`)** | `442.599` (`2.599`) | `447.230` (`7.230`) | **`444.183` (`4.183`)** | Inside `[435, 445] nm` |
| **`Gamma_GaN`** | `0.8066` | `0.5967` | **`0.8361`** | `>= 0.80` |
| **`S_wall`** | `2.1177` | `2.6183` | **`1.5332`** | **`-27.6%`** |
| **Fabrication Gates** | `w_min=48.66`, `AR=2.388` | `w_min=86.11`, `AR=2.206` | **`N=128`, `2r0=62.80nm`, `w_min=58.129nm`, `w_edge=136.60nm`, `AR=2.7309`** | **100% PASS** (`L=9600nm, W=540nm`) |

### Key Basin Variants Identified
- **Primary Champion (`best_ansatz.py`, `Call #8914`)**: `a0=132.85, r0=31.4, t=171.5, L_beam=9600, W_beam=540, y0=102, N_x=32, delta_c=0.09, L_m=700, dy_m=-1.2` -> `SCORE = 1.946303`, `Q_worst = 12,385.894`, `S_wall = 1.5332`, `dl_sys_min = 5.560 nm`. Flat plateau verified across `t in [170.5, 172.0] nm`, `r0 in [31.4, 31.5] nm`, `a0 in [132.8, 132.85] nm` (`SCORE in [1.943645, 1.946303]`).
- **Low-`S_wall` / Higher-`Q_worst` Tradeoff Variants (Exp 6)**: `c4_a1324_t169_y101_dy-18` (`Call #8622`: `SCORE = 1.804719`, `Q_worst = 12,884.4`, `S_wall = 1.4797`, `dl_sys_min = 4.011 nm`) and `c6_a1322_t168_w545_y100` (`Call #8630`: `SCORE = 1.665633`, `Q_worst = 13,135.6`, `S_wall = 1.4201`, `Gamma_GaN = 0.8428`, `dl_sys_min = 3.217 nm`).
- **Note on OOD & `all_6_targets_met`**: `best_ansatz.py` reports `trust_region_status="ood"` (`ood_distance = 0.4397`) because 1D nanobeams lie outside the legacy 2D calibration pool, and `all_6_targets_met = false` (likely due to `Q_worst = 12,385.9 < 15,000` Stretch target or `detuning = 4.183 nm`).

---

## Falsified Assumptions

1. **FALSIFIED — "Catalog `DFM-1D` parameters (`a0 = 162.0 nm, W_beam = 450.0 nm, t = 150.0 nm, y0 = 90.0 nm`) lie near a high-Q GaN 440 nm dielectric resonance."**
   - `seed_dfm1d.py` (`Call #8265`) scored `0.000502` (`Q_ideal = 298.6`, `Vm = 20.50`, `Gamma_GaN = 0.5967`, `lambda0 = 447.23 nm`, `Q0/Q1 = 1.154`), and `W = 420–460 nm` variants in Exp 2 (`Call #8310–8323`) scored `0.000289–0.049641` (`Q_ideal = 98.7–839.7`, `Q_sys_min = 40.7–141.8`). `a0 = 162 nm` is mismatched to the solid-core TE dielectric band edge, requiring `a0 ≈ 132–134 nm` and `W_beam ≈ 540 nm, t ≈ 171 nm` for strong core confinement.
2. **FALSIFIED — "Tighter chirp (`L_m = 420–550 nm`) or `N_x = 26–28` is sufficient to isolate a single high-Q mode in `W = 540–580 nm` nanobeams."**
   - In Exp 2 & Exp 4a, `N_x = 26–28` (`L_m = 420–700 nm`) suffered either low `Q_sys_min` (`61–4,106`) or competing mode near-degeneracy (`Q0/Q1 = 0.9–1.9`), whereas increasing mirror periods to `N_x = 32` (`L_beam = 9600 nm`) suppressed M1 and lifted `Q0/Q1 = 100.0 (100.0)` and `Q_sys_min = 137,296`.
3. **FALSIFIED — "Wider cores (`W_beam >= 555 nm`, `y0 >= 105 nm`) or 4-row staggered ladders (`W = 660–800 nm`) at `N_x = 32` retain single-mode systematic robustness while cutting `S_wall < 1.3`."**
   - In Exp 7a (`Call #8741–8766`), `2r_w555` (`SCORE = 0.000386`), `2r_w565` (`0.04271`), `2r_w580` (`0.000222–0.061135`), and 4-row `4r_w760` / `4r_w800` (`0.071793` / `0.002512`) all collapsed in `Q0/Q1` (`1.2–4.6` nom, `0.05–1.2` sys_min) or `Q_sys_min` (`54–2,583`).
4. **FALSIFIED — "Non-quadratic chirp exponents (`p_env != 2.0`), longer beams (`L_beam >= 9700 nm` at `N_x = 32`), or direct `|n|=1` hole shifts improve over the pure `erf` + Gaussian `dy_m` ansatz."**
   - In Exp 7b (`Call #8773–8798`), `p_env = 1.8` (`SCORE = 1.4795`), `p_env = 2.3` (`1.7520`), `L_beam = 9700` (`1.7122`), `L_beam = 9800` (`0.00065`), `dx_n1 = 1.5` (`1.7219`, `Q_ideal` dropped `214k -> 37k`), and `dy_n1 = -1.5` (`1.8219`) all degraded `SCORE` relative to `p_env = 2.0, L_beam = 9600 nm`.

---

## Next Steps

1. **3D FDTD Grounding (Colab GPU / HP Z840 PyMeep — Mandatory FR-CAL-04 Check)**: Because `best_ansatz.py` (`dfm1d_nx32_solid_core_w540_t1715_v1`) has `ood_distance = 0.4397` (`trust_region_status = "ood"`), run full 3D FDTD verification (nominal + $\Delta r_{\text{global}} = \pm 3\text{ nm}$, $\Delta t = \pm 5\text{ nm}$, plus $\sigma = 3\text{ nm}$ Monte Carlo trials) on both `best_ansatz.py` (`SCORE = 1.946303`) and the low-`S_wall` Pareto variant `c6_a1322_t168_w545_y100` (`S_wall = 1.4201, Q_worst = 13,136`) to recalibrate Evaluator v4.2 for `slab_shape == "nanobeam"`.
2. **Explore Multi-Harmonic / Adiabatic Edge Apodization & `Q_worst >= 15,000`**: Test whether smoothing the outer mirror termination (e.g., gently tapering hole positions or `y_abs` at `|n| = 29..32`) or shifting `lambda0` closer to `440–442 nm` inside a wider single-mode basin lifts `Q_robust_sigma3` above `15,000` (`S_wall < 1.35`) without narrowing `dl_sys_min`.
3. **Regime B (`SiO2` / Sapphire Substrate) Adaptation**: Evaluate Track 2 `DFM-1D` under Regime B (`t <= 200 nm` subject to `AR <= 2.80`), testing whether a thicker solid core (`t ≈ 180–195 nm`, `r0 ≈ 33–35 nm`) preserves bound TE modes above the substrate light line.
