# Agent Report: Track2_Topology_And_Shielding_Explorer (Iteration 24)

SCORE=1.768410, Q_worst=11254.449, dl_sys_min=4.510, S_wall=1.5744, lam=443.516 (t2_dualzone_2stage_endflare_w544_t1695_v1).

# Iteration 24 Report — Track2_Topology_And_Shielding_Explorer (Orthogonal Track 2 Nanobeam Topologies)

**Evaluator**: v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`), `eval_epoch: 8`  
**Final Exported Candidate**: `eat/candidates/Track2_Topology_And_Shielding_Explorer/best_ansatz.py` (`t2_dualzone_2stage_endflare_w544_t1695_v1`, Official Probe `Call #9291`)  
**Comparison Baselines**:
- Frozen L3 Baseline (`eat/archive/baseline_l3_iter22.py`, `Call #9085`): `SCORE = 0.095727`, `Q_worst = 286.575`, `S_wall = 2.1177`
- Iter 23 Track 2 `DFM-1D` Champion (`eat/candidate/cavity_design.py`, `Call #9087`): `SCORE = 1.946303`, `Q_worst = 12,385.894`, `S_wall = 1.5332`, `lambda0 = 444.183 nm`, `delta_lambda_sys_min = 5.560 nm`

---

## Hypothesis

1. **Glide-Symmetric / Half-Pitch Staggered Flanking Rows (`glide_staggered`)**: Offsetting upper and lower hole rows along the beam axis by a half-pitch (`phi_x = 0.5`) or fractional phase (`phi_x in [0.02, 0.25]`) eliminates direct opposing hole pinches across the solid core, potentially reducing disorder sensitivity (`S_wall`) or mirror-edge scattering while testing narrower core widths (`y0 = 62–75 nm`).
2. **Dual-Zone Core-Shielding & Outward-Flaring Ladders (`dual_zone_flare`)**: Decoupling a flared central dielectric pocket (`dy_core > 0` over `L_core = 220–450 nm`) from tighter outer Bragg mirror rows (`y_mir = 96–101 nm`), combined with two-stage adiabatic `erf` grading (`delta_c1, L_m1; delta_c2, L_m2`) and outer mirror end-flare apodization (`dy_end > 0`), will pull electric-field energy away from etched central sidewalls (`S_wall`) and reduce `lambda0` detuning while maintaining wide systematic single-mode margins (`Q0/Q1_sys_min`, `delta_lambda_sys_min`).
3. **Alternative Solid-Core Couplings (`alt_solid_core`)**: Exploring qualitatively distinct Track 2 couplings—single-row zigzag (`y_n = (-1)^n y_zig`), Vernier beat moire (`a_top != a_bot`), golden-conjugate bichromatic moire, SSH domain-wall dimerized flanking rows (`u_ssh * (-1)^|n| * tanh(x0/L_ssh)`), 3-row core-shielded waveguides, and parity-broken offset cores—will identify whether non-monotonic or topological 1D couplings can outperform or diversify the symmetric `erf` ladder.

---

## Experiments

All experiments were executed strictly inside `eat/candidates/Track2_Topology_And_Shielding_Explorer/` as black-box `eat_ctl.py probe` evaluations (55 logged probes in `eat/candidates/Track2_Topology_And_Shielding_Explorer/probe_log.jsonl`, plus 1 final confirmation probe on `best_ansatz.py`, `Call #9291`):

- **Exp 1 (`exp1_family_scout.py`, 20 probes; 19 evaluated + 1 `QUOTA.json` lock collision retried in Exp 2)**: Broad cross-family survey across `glide_staggered` (`g1–g7`: `phi_x in {0.12, 0.25, 0.5}`, `y0 in {75, 90, 102}`, spatially graded `phi(x)`), `dual_zone_flare` (`f1–f7`: outward flares `dy_core = +4..+20 nm`, pinched mirror rings, upper-band `delta_c = -0.09`, super-Gaussian `p = 4`, and two-stage end-flared `f5_2stage_endflare`), and `alt_solid_core` (`a1–a6`: zigzag, Vernier moire, golden bichromatic moire, 3-row `W=650` shield, asymmetric `y_top != -y_bot`).
- **Exp 2 (`exp2_glide_and_alt.py`, 16 probes)**: Deep sweep of `glide_staggered` around the `g2` pocket (`y0 = 62–75 nm, W = 450–480 nm, a0 = 126–136 nm`, flared glide `g12`, and weak stagger `phi_x in {0.02, 0.05, 0.12}`), plus `alt_solid_core` refinements (`N_half = 64` zigzag, tight Vernier `eps_m = 0.002–0.004`, golden bichromatic `u_m = 3 nm`, SSH domain-wall `a11_ssh_wall_u3_dc09` & Gaussian dimer `a12`, and tight-width 3-row `W = 555 nm` `a13`).
- **Exp 3 (`exp3_dual_zone_shielding.py`, 14 probes)**: Parametric sweep of `dual_zone_flare` (`dz1–dz14`): compact outward core pockets (`L_core = 220–320 nm, dy_core = +2..+10 nm`), `|n|=1`-only outward flare (`dz4–dz5`), core flare + mirror pinch (`dz6–dz7`), core flare + end-flare/end-pinch (`dz8–dz9`), co-scaled `t = 166–168 nm, W = 546–550 nm` (`dz10–dz11`), `p=4` super-Gaussian (`dz12`), and refined two-stage grading (`dz13–dz14`).
- **Exp 4 (`exp4_final_polish.py`, 5 probes) & Export**: Focused polish (`p1–p5`) on apodized/inverted SSH domain-wall ladders (`p1–p3`) and tightened two-stage end-flared dual-zone ladders (`p4–p5`, `L_m2 = 950 nm`), followed by self-check and final `eat_ctl.py probe` confirmation of `best_ansatz.py` (`Call #9291`).

---

## Results

### Cross-Family Champion Comparison (`eat_ctl.py probe`, Evaluator v4.2, Regime A)

| Metric | Frozen L3 (`eat/archive/baseline_l3_iter22.py`) | Iter 23 `DFM-1D` (`eat/candidate/cavity_design.py`) | **Iter 24 Dual-Zone 2-Stage (`best_ansatz.py`, `Call #9291`)** | Iter 24 SSH Domain-Wall (`a11_ssh_wall_u3_dc09`, `Call #9194`) | Iter 24 Glide Staggered (`g15_phi002_a133_y102`, `Call #9176`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Family** | L3 (`infinite_slab`) | `DFM-1D` (`nanobeam`) | **`dual_zone_flare` (`nanobeam`)** | **`alt_solid_core` (`nanobeam`)** | `glide_staggered` (`nanobeam`) |
| **`SCORE`** | `0.095727` | `1.946303` | **`1.768410` (`18.47x` vs L3)** | `1.598380` (`16.70x` vs L3) | `0.291707` |
| **`Q_worst`** | `286.575` | `12,385.894` | **`11,254.449` (`39.27x` vs L3)** | `9,750.3` (`34.02x` vs L3) | `869.4` |
| **`Q_robust_sigma3`** | `4,483.209` | `12,385.894` | **`11,254.449`** | `9,750.3` | `4,116.0` |
| **`Q_sys_min`** | `286.575` | `137,295.742` | **`84,026.566`** | `25,122.3` | `869.4` |
| **`Q_ideal` (`Q_rad`/`Q_lat`)** | `10,495.4` | `213,095.3` | **`111,057.1` (`126.6k`/`907.2k`)** | `38,843.7` | `5,973.6` |
| **`V_m / (lambda/n)^3`** | `2.1032` | `3.1207` | **`3.0101`** | `3.11` | `3.17` |
| **`dVm_rel` / `dVm_sys_max`** | `0.105` / `1.0167` | `0.0368` / `0.0747` | **`0.0512` / `0.0682`** | `0.077` (`dVm_sys`) | `0.0635` / `0.301` |
| **`cm_drift_over_a`** | `0.1981` | `0.0839` | **`0.1319`** | `0.101` | `0.173` |
| **`Q0/Q1` (nom / sys_min)** | `16.75` / `5.51` | `100.0` / `100.0` | **`100.0` / `100.0`** | `37.5` / `23.8` | `6.0` / `1.6` |
| **`dl_nm` (nom / sys_min)** | `12.73` / `9.09` | `7.166` / `5.560` | **`7.625` / `4.510`** | `6.67` / `3.99` | `7.19` / `5.38` |
| **`lambda0_nm` (`detuning`)** | `442.60` (`2.60`) | `444.18` (`4.18`) | **`443.52` (`3.52`)** | `443.89` (`3.89`) | `444.18` (`4.18`) |
| **`Gamma_GaN` / `S_wall`** | `0.8066` / `2.1177` | `0.8361` / `1.5332` | **`0.8317` / `1.5744`** | `0.833` / `1.568` | `0.829` / `1.530` |
| **Fab Gates** | `w=48.66`, `AR=2.39` | `w=58.13`, `AR=2.7309` | **`N=128, 2r0=63.20nm, w=56.50nm, w_edge=133.90nm, AR=2.6820`** | `N=128, 2r0=62.80nm, AR=2.7309` | `N=128, AR=2.7309` |

### Key Findings
1. **Dual-Zone Core-Flared + Two-Stage End-Apodized Ladder (`eat/candidates/Track2_Topology_And_Shielding_Explorer/best_ansatz.py`, `Call #9291`)**: Combines a `+2.5 nm` outward-flared central core (`L_core = 350 nm, y_mir = 100.5 nm`), two-stage `erf` compression (`dc1 = 0.070, L_m1 = 500 nm; dc2 = 0.025, L_m2 = 950 nm`), and outer-end linear flare (`dy_end = +6.0 nm` over `|n| = 27..32`) at `W_beam = 544 nm, t = 169.5 nm, r0 = 31.6 nm, AR = 2.6820`. It passes all Tier-1 fabrication, mode-volume (`3.0101`), stability (`dVm_sys_max = 0.0682`, `cm_drift = 0.1319`), single-mode (`Q0/Q1 = 100.0/100.0`, `dl_sys_min = 4.510 nm`), and confinement (`Gamma_GaN = 0.8317`) gates, achieving `SCORE = 1.768410` (`18.47x` vs L3) and `Q_worst = 11,254.449` (`39.27x` vs L3) with improved centering (`lambda0 = 443.516 nm`, `AR = 2.6820 < 2.7309`) and lower `dVm_sys_max` (`0.0682` vs `0.0747`).
2. **SSH Domain-Wall Hybrid (`a11_ssh_wall_u3_dc09`, `Call #9194`, `SCORE = 1.598380`) & Apodized SSH (`p1_ssh_apod_u35`, `Call #9273`, `SCORE = 1.587991`)**: Dimerized SSH flanking rows (`u_ssh = 3.0–3.5 nm`) establish a viable third topological Track 2 family clearing every Tier-1 gate (`Q_worst = 9,750.3`, `Q0/Q1_sys = 23.8–67.3`, `dl_sys = 3.99–4.11 nm`, `S_wall = 1.552–1.568`), though `u_ssh` dimerization reduces `Q_ideal` (`21.8k–38.8k`) via period-doubled light-cone folding.
3. **Low-`S_wall` Sidewall-Shielding Outliers**: 3-row tight-width shielding (`a13_3row_tight_w555`, `Call #9200`) achieved `S_wall = 1.298` and `Gamma_GaN = 0.850` (`Q_robust = 8,013.5`), and core-flared pinched mirror (`dz7_flare8_pinch4_w548`, `Call #9218`) achieved `S_wall = 1.452` (`Q_robust = 10,429.7`, `dVsys = 0.009`), both currently gated by `Q0/Q1` competition (`1.3–1.4`).

---

## Falsified Assumptions

1. **FALSIFIED — "Half-pitch glide symmetry (`phi_x = 0.5`) or weak axial row stagger (`phi_x = 0.02–0.25`) suppresses mirror scattering while preserving single-mode operation in Track 2 nanobeams."**
   - Under `phi_x = 0.5`, wide cores (`y0 = 90–102 nm`, `g1, g3`) lose Bragg confinement (`Q_ideal = 206–273`), while narrower cores (`y0 = 62–75 nm`, `g2, g8, g9, g11`) restore `Q_ideal = 2.2k–20.5k` (`Q_robust = 1.9k–8.1k`) but suffer glide-symmetry zone-boundary near-degeneracy (`Q0/Q1 = 1.2–2.9`, `dl = 0.008–0.046 nm`, `Q_sys_min = 83.7–1,145.0`). Even tiny broken-glide staggers (`phi_x = 0.02`, `g15`) couple the even-`E_y` mode into vertical radiation (`Q_ideal: 213k -> 5,974`, `Q_sys_min = 869.4`, `SCORE = 0.291707`).
2. **FALSIFIED — "Large outward core flares (`dy_core >= +6 nm` with `L_core >= 220 nm`) or `|n|=1`-only outward flares cleanly cut `S_wall` below `1.45` without degrading `Vm` or `Q0/Q1`."**
   - `f1–f3`, `dz2–dz5`, and `dz7` (`dy_core = +6..+20 nm`) raised `Vm` to `5.28–14.39` (`> 5.0`) or compressed `dl_sys` / `Q0/Q1_sys` (`0.3–1.8`), because pulling the central dielectric holes outward raises local `n_eff` toward the higher-order band edge and weakens the Bragg barrier unless `dy_core` is kept gentle (`<= +2.5 nm`) as in `best_ansatz.py`.
3. **FALSIFIED — "Single-row zigzag (`a1, a2, a7`), Vernier beat moire (`a3, a8, a9`), or parity-broken offset cores (`a6`) outperform `C2v`-symmetric two-row ladders."**
   - Zigzag (`a1, a2, a7`) scored `0.0004–0.0026` (`Q0/Q1 <= 1.6`, `Gamma <= 0.739`); Vernier moire (`a8, a9`) reached `Q_ideal = 72k–189k` and `Q_robust = 11.4k–12.0k` at `eps_m = 0.002–0.004` (`S_wall = 1.560–1.569`) but collapsed at systematic corners (`Q_sys_min = 108.9–1,059.4`, `dVsys = 5.42` for `a9`) due to broken-mirror mode swapping; asymmetric `y_top != -y_bot` (`a6`) collapsed to `SCORE = 0.000250` (`Q_ideal = 538.7`).

---

## Next Steps

1. **All-Hole 2.5D Adjoint Optimization (`adjoint_25d`) on `best_ansatz.py` & `a13_3row_tight_w555`**: Continuous per-hole coordinate shaping from `t2_dualzone_2stage_endflare_w544_t1695_v1` (to push `Q_worst > 15,000` and `lambda0 -> 440–442 nm`) and on the `S_wall = 1.298` 3-row shield (`a13`) to lift `Q0/Q1_sys >= 5.0` while keeping `S_wall < 1.35`.
2. **Mandatory 3D FDTD Grounding (`FR-CAL-04`)**: Include `eat/candidates/Track2_Topology_And_Shielding_Explorer/best_ansatz.py` (`ood_distance = 0.4368`, `SCORE = 1.768410`) and `a11_ssh_wall_u3_dc09` (`SCORE = 1.598380`) alongside Iter 23 `DFM-1D` in Colab GPU / Z840 PyMeep 3D FDTD benchmarking (nominal + systematic corners + $\sigma = 3\text{ nm}$ MC) to verify whether two-stage end-flare and SSH dimerization exhibit superior 3D sidewall shielding.
