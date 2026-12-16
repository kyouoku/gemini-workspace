# Agent Report: Track1_2D_Topo_Architect (Iteration 23)

Track 1 pinned W1 mode-gap heterostructure (pinned_w1_modegap_hetero_c2v_t1_v1) reached SCORE=0.660059, Q_worst=1509.998, Q_sys_min=1509.998, dVm_sys_max=0.1915, Vm=4.0134.

# EAT Iteration 23 — Track 1 (2D Single-Lattice Topological & Mode-Gap) Cavity Architect

- **Role**: `Track1_2D_Topo_Architect`
- **Eval Epoch / Evaluator**: Epoch 8 / Evaluator v4.2 (`backend=v4.2, ng=201, regime=A_airbridge`)
- **Champion Export**: `eat/candidates/Track1_2D_Topo_Architect/best_ansatz.py` (`pinned_w1_modegap_hetero_c2v_t1_v1`)
- **Official Probe**: `eat_ctl.py probe Call #9024` -> **`SCORE = 0.660059`** (**`6.90x`** frozen L3 baseline `0.095727`, Call #8262)

---

## Hypothesis

1. **H-T1-SCDVMBC (`SC-DV-MBC` Scaling & Folding Trade-Off)**: Scaling the catalog `SC-DV-MBC` lattice pitch from `a0 = 180.0 nm` (which resonated on an unlocalized cladding band at `411.345 nm`, `Vm = 59.85`) down to `a0 = 142–152 nm` (`r0 = 33–40 nm`) and centering on a solid dielectric trimer centroid (`ox = 0.5*a0, oy = a0/(2*sqrt(3))`) rather than an air hole at `(0,0)` will place the Kekulé Dirac-vortex mode at `440 nm`. However, because $\sqrt{3}\times\sqrt{3}$ Kekulé modulation folds the K-point directly to $\Gamma$, `Q_rad` is bounded by $1/u_v^2$ (`Q_rad = 800..3656` for `u_v = 7..14 nm`), whereas shrinking `u_v` (`2.5 nm`) recovers `Q_rad = 24,791` at the expense of a small mode gap (`delta_lambda = 0.70 nm`) and valley degeneracy (`Q0/Q1 ~ 1.16`).
2. **H-T1-W1MG (Pinned W1 Mode-Gap Heterostructure Advantage)**: Unlike K-point Kekulé folding or the frozen Epoch 7 `n=7` L3 needle-eye cavity (`Q_sys_min = 286.575`, `dVm_sys_max = 1.0167`), a strictly non-L3 single-row W1 photonic crystal waveguide (`n=0` row omitted) confined by a smooth Gaussian transverse width modulation (`mg_dy * exp(-0.5*(x/mg_lx)^2) * exp(-((|n|-1)/mg_ny)^2)`) + localized 2nd-row barrier shaping (`dy2_loc`) operates at the W1 Brillouin-zone boundary ($k_x = \pi/a$) outside the air light cone, yielding a smooth, broad-basin potential that eliminates systematic `dVm_sys_max` blowup (`<= 0.20`), sustains `Q0/Q1 >= 5.0` and `delta_lambda >= 3.0 nm` across all systematic corners ($\Delta r_{\text{global}} = \pm 3\text{ nm}, \Delta t = \pm 5\text{ nm}$), and boosts `Q_worst` and `SCORE` far above the frozen L3 baseline.

---

## Experiments

All 222 black-box candidate evaluations were generated, pre-validated against all fabrication gates (`2*r0 >= 60.0 nm`, `w_min >= 40.0 nm`, `AR = t/(2*r0) <= 2.80`, `140 <= t <= 180 nm`, `40 <= N <= 900`, `max_r <= 2500.0 nm`), and logged cleanly via `eat/candidates/Track1_2D_Topo_Architect/run_opt_harness.py` and `eat_ctl.py --repo "." probe` into `eat/candidates/Track1_2D_Topo_Architect/probe_log.jsonl`.

1. **Frozen Baseline Grounding (`Call #8262`)**: Probed `eat/archive/baseline_l3_iter22.py` under Evaluator v4.2 (`regime=A_airbridge`) to establish the Epoch 8 reference (`SCORE = 0.095727`, `Q_worst = 286.575`, `dVm_sys_max = 1.0167`, `S_wall = 2.1177`).
2. **`SC-DV-MBC` Systematic Exploration (`exp02`, `exp04`, `exp07`; 27 probes)**:
   - Evaluated the catalog `cand_sc_dv_mbc_init.py` (`a0=180 nm`), then swept `a0 in [142, 210] nm`, `r0 in [32, 42] nm`, core centering (`origin`, `trimer`, `hex`, `bridge`, `omit_center`), `alpha_c in [-0.045, +0.065]`, `sigma_c in [380, 750] nm`, `u_v in [0.0, 14.0] nm`, `u_b in [-4.0, +4.0] nm`, `psi0 in {0, pi}`, and `w_wind in {-1, +1}`.
3. **Pinned W1 Mode-Gap Heterostructure Discovery (`exp03`, `exp05`, `exp06`, `exp08`–`exp11`; 63 probes)**:
   - Compared four W1 sub-architectures: (i) wide-core W1 (`w1_dy0 = +15..+35 nm`), (ii) Noda longitudinal erf double-hetero (`dx_amp = +6..+24 nm`), (iii) deep negative-mirror wide-core (`w1_dy0 = -16..-4 nm`, `mg_dy = +8..+46 nm`), and (iv) Kuramochi transverse Gaussian width-modulated W1 (`w1_dy0 ~ 0 nm`, `mg_dy ~ 12 nm`, `mg_lx ~ 430–450 nm`).
   - Identified `w1p_kura_dy0_0_mg12_lx450` (`SCORE = 0.219161`, `Q_worst = 1068.12`, `dVm_sys_max = 0.1611`) as the cleanest, cliff-free Track 1 basin (`exp05`).
4. **Automated Shell-Invariant Multi-Round Coordinate Optimization (`exp12`–`exp17`; 131 probes)**:
   - Locked the `N = 728` outer shell termination (`R_max_nm = 2120.0 * (a_nm / 144.0)`) to eliminate discrete boundary hole-count jumps.
   - Performed staged screening + multi-round coordinate ascent over `(a_nm, r0_nm, t_nm, w1_dy0_nm, mg_dy_nm, mg_lx_nm, mg_ny_decay, dy2_loc_nm, dy2_sx, dy3_loc_nm, dx_amp_nm, pin_dy_c_nm, pin_dx_c_nm, pin_dx_x2_nm)`, lifting `SCORE` monotonically: `0.219161` (`exp05`) -> `0.235440` (`exp10`) -> `0.340698` (`exp12`) -> `0.398782` (`exp13`) -> `0.489859` (`exp14`) -> `0.630251` (`exp15`) -> **`0.660059`** (`exp16`, confirmed on `best_ansatz.py` via `Call #9024`).

---

## Results

### Primary Comparison Table (Evaluator v4.2, `regime=A_airbridge`)

| Metric | Frozen L3 Baseline (`Call #8262`) | Best `SC-DV-MBC` (`sc_omit0_a148_r38_hiFill`) | High-`Q_worst` W1 Variant (`e14f_7_mg_dy_nm`) | Track 1 Champion (`best_ansatz.py`, `Call #9024`) | Rev4 Tier-1 Gate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Candidate Path** | `eat/archive/baseline_l3_iter22.py` | `.../generated/sc_omit0_a148_r38_hiFill.py` | `.../generated/e14f_7_mg_dy_nm.py` | **`eat/candidates/Track1_2D_Topo_Architect/best_ansatz.py`** | — |
| **`SCORE`** | `0.095727` | `0.013348` | `0.408711` | **`0.660059`** (**`6.90x`** vs L3) | Maximize |
| **`Q_worst`** | `286.575` | `423.770` | **`1835.133`** (**`6.40x`**) | **`1509.998`** (**`5.27x`** vs L3) | Maximize (`>= 3x` L3) |
| **`Q_sys_min`** | `286.575` | `423.770` | `1835.133` | **`1509.998`** | — |
| **`Q_robust_sigma3`** | `4483.209` | `—` | `1860.4` | **`1852.116`** | — |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10495.4` (`33695` / `15244`) | `949.8` | `4197.4` (`5673` / `16138`) | **`4172.988`** (`5481.0` / `17486.8`) | `>= 2e4` (Tier-1 stretch) |
| **`Vm / (lambda0/n)^3`** | `2.1032` | `8.5479` | `3.9547` | **`4.0134`** | `[1.5, 5.0]` (PASS) |
| **`dVm_rel_sigma3nm`** | `0.1050` | `—` | `—` | **`0.0654`** | `<= 0.20` (PASS) |
| **`dVm_sys_max`** | `1.0167` (FAIL) | `0.1476` | `0.1519` | **`0.1915`** | `<= 0.20` (PASS) |
| **`cm_drift_over_a`** | `0.1981` | `—` | `0.6488` | `0.5597` | `<= 0.50` |
| **`Q0_over_Q1` (nom / sys_min)** | `16.749` / `5.505` | `—` / `0.710` | `3.691` / `3.030` | **`6.656` / `6.093`** | `>= 5.0` / `>= 5.0` (PASS) |
| **`delta_lambda_nm` (nom / sys_min)** | `12.732` / `9.093` | `—` | `6.271` / `5.639` | **`6.254` / `6.158`** | `>= 3.0` / `>= 3.0` (PASS) |
| **`lambda0_nm` (`detuning_nm`)** | `442.599` (`2.599`) | `438.275` (`1.725`) | `443.148` (`3.148`) | **`442.617`** (`2.617`) | `[435, 445]` (PASS) |
| **`Gamma_GaN`** | `0.8066` | `0.7820` | `0.7316` | `0.7349` | `>= 0.75` |
| **`S_wall`** | `2.1177` | `2.1076` | `2.9515` | `2.9192` | Lower is better |
| **`w_min_nm` / `AR` / `N`** | `48.66` / `2.388` / `790` | `47.3` / `—` / `732` | `70.8` / `—` / `728` | **`70.757`** / **`2.4350`** / **`728`** | `>= 40` / `<= 2.80` / `[40, 900]` (PASS) |

### Key Physical Takeaways
- **`best_ansatz.py` (`pinned_w1_modegap_hetero_c2v_t1_v1`)** eliminates the L3 baseline's catastrophic systematic-corner collapse (`Q_worst`: `286.6 -> 1510.0`, `5.27x`; `dVm_sys_max`: `1.0167 -> 0.1915`, `5.3x` reduction) while maintaining single-mode separation across every systematic corner (`Q0/Q1_sys_min = 6.093 >= 5.0`, `delta_lambda_sys_min = 6.158 nm >= 3.0 nm`), centering `Vm = 4.0134` inside `[1.5, 5.0]`, and maintaining generous fabrication margins (`2*r0 = 68.50 nm`, `w_min = 70.757 nm`, `AR = 2.4350`, `max_r = 2105.903 nm`).
- Neighboring Pareto trade-off variants in `eat/candidates/Track1_2D_Topo_Architect/generated/`:
  - `e14f_7_mg_dy_nm.py`: `Q_worst = 1835.13` (`6.40x` L3), `dVm_sys_max = 0.1519`, `SCORE = 0.408711`.
  - `e16_ny150.py` (`mg_ny_decay = 1.50`): `cm_drift_over_a = 0.2713` (`<= 0.50` PASS), `Q0/Q1_sys_min = 5.810`, `dVm_sys_max = 0.1894`, `Q_worst = 1448.86`, `SCORE = 0.559009`.
  - `e17_t1675_ny180.py`: `SCORE = 0.658203`, `Q_worst = 1500.80`, `Gamma_GaN = 0.7356`.

---

## Falsified Assumptions

1. **FALSIFIED — "`SC-DV-MBC` catalog parameters (`a0 = 180 nm, r0 = 38 nm, t = 150 nm`) resonate near `440 nm` as a mid-gap Dirac-vortex mode."**
   - *Evidence & Why*: `cand_sc_dv_mbc_init.py` (`Call #8267`) resonated at `411.345 nm` (`Vm = 59.85`, `Gamma_GaN = 0.4992`, `Q_ideal = 55.4`, `SCORE = 0.000166`) because `a0 = 180 nm` places the folded K-point dielectric band near `~520+ nm`, causing the solver to pick up a delocalized cladding/air band near `411 nm`. Scaling to `a0 = 142–152 nm` (`r0 = 33–40 nm`) with trimer centering places the mode at `435–452 nm` (`Gamma_GaN = 0.807–0.852`), yet Kekulé K-to-$\Gamma$ folding enforces `Q_rad ~ 1/u_v^2`: `u_v = 7–14 nm` caps `Q_rad` at `797–3656`, while `u_v = 2.5 nm` recovers `Q_rad = 24,791` (`Q_ideal = 4,589`) only with `delta_lambda = 0.70 nm` and `Q0/Q1 = 1.16` (`exp02`, `exp04`, `exp07`, `max SCORE = 0.013348`).
2. **FALSIFIED — "Thickening the slab (`t = 168–174 nm`) and widening the baseline W1 channel (`w1_dy0 >= +3 nm`) or decreasing `r0 <= 33 nm` monotonically raises `Gamma_GaN` and `Q_worst`."**
   - *Evidence & Why*: In `exp06` and `exp08`, reducing `r0` to `32–32.5 nm` dropped `r0 - 3 nm = 29–29.5 nm` at the negative global radius bias corner, shrinking the 2D photonic bandgap and collapsing `Q_lat` (`1216–1825`) and `Gamma_GaN` (`0.69–0.71`). Keeping `r0 >= 34.0 nm` (`r0 = 34.25 nm` in `best_ansatz.py`) is necessary so the $\Delta r = -3\text{ nm}$ corner preserves the lateral PBG. Similarly, combining `t >= 168 nm` with `w1_dy0 >= +3 nm` shifted `lambda0` red toward `445+ nm` and pushed `Q_rad` down (`393` at `w1r_t170_r35_a145_w3_mg11`).
3. **FALSIFIED — "Expanding the outer W1 slab cutoff (`R_max = 2320 nm`, `N = 894`) monotonically raises `Q_ideal` and `Q_worst`."**
   - *Evidence & Why*: `s1_R2320` (`exp12`) collapsed from `SCORE = 0.23544` (`Q_rad = 5633`) to `SCORE = 0.002153` (`Q_rad = 1313`, `delta_lambda = 0.284 nm`, `dVm_sys_max = 3.7346`). Because W1 leaves the `n=0` row open to the slab rim, changing `R_max` alters the waveguide-end truncation phase and Fabry-Perot coupling; shell-locking `R_max_nm = 2120.0 * (a_nm / 144.0)` (`N = 728`) was essential throughout `exp13`–`exp17`.
4. **FALSIFIED — "Deep negative-mirror wide-core W1 (`w1_dy0 = -12 nm, mg_dy = +26..+36 nm`) is systematic-corner safe once blue-shifted to `440 nm`."**
   - *Evidence & Why*: Although `w1C_m12_mg36_a141_r345` (`exp09`) and `w1C_m12_mg32_dxp5_a142` (`exp11`) achieved `Q_ideal = 5796–9592`, `Q_lat = 50.5k–83.8k`, `Gamma_GaN = 0.759–0.770`, and `cm_drift = 0.159–0.264`, the deep `32–36 nm` transverse potential bound multiple modes within `1.5–5.0 nm`, causing mode crossings at systematic corners (`dVm_sys_max = 0.69–10.56`, `Q0/Q1_sys_min = 0.07–1.23`).

---

## Next Steps

1. **Cross-Track Grounding & 3D FDTD Validation**: Benchmark `eat/candidates/Track1_2D_Topo_Architect/best_ansatz.py` (`SCORE = 0.660059`, `Q_worst = 1510.0`) and `e14f_7_mg_dy_nm.py` (`Q_worst = 1835.1`) against Track 2 (`DFM-1D`) and Track 3 (`MPL-WGM`) champions and the frozen L3 baseline (`0.095727`) in full 3D FDTD (Colab GPU / Z840 PyMeep).
2. **Closing Remaining `cm_drift <= 0.50` & `Gamma_GaN >= 0.75` Gaps on Track 1 W1**:
   - Note that `e16_ny150` (`mg_ny_decay = 1.50`) already cleared `cm_drift = 0.2713 <= 0.50`, `dVm_sys_max = 0.1894`, and `Q0/Q1_sys_min = 5.810`, while `best_ansatz.py` (`mg_ny_decay = 1.85`) sits at `cm_drift = 0.5597`, `Gamma_GaN = 0.7349`, `S_wall = 2.9192`.
   - Use 2.5D adjoint gradient optimization (`adjoint_25d.py`) initialized from `best_ansatz.py` (`N = 728` holes) to simultaneously (a) pull field off `|n|=1` hole sidewalls (`Gamma_GaN: 0.7349 -> >= 0.75`, `S_wall: 2.92 -> < 2.2`), (b) lock the central potential curvature (`cm_drift: 0.5597 -> <= 0.45`), and (c) push `Q_rad` from `5.5k` toward `> 20k` via multi-row (`|n|=1..4`) phase-matched apodization.
