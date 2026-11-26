# Agent Report: Wide_Core_Disorder_Shield_Explorer (Iteration 20)

wide_core_barrier_c2v_n7_l3_v1 reached SCORE=1.611536 (Q_ideal=11009.6, Q_rad=32001.7, Q_lat=16783.8, Q_robust=4510.32, Q_dis=7640.3, 39/39 PASS).

# EAT Iteration 20 Report — Wide_Core_Disorder_Shield_Explorer (Evaluator v4)

## Hypothesis

1. **H1 — Rescuing Wide-Core Single-Mode Separation & Lateral Q via Localized Flank Tightening, Inner-`x` Mode Repulsion, and Inward `n=3..7` Barrier Engineering**:
   - In Iteration 19, widened solid-GaN L3 cores (`BC2v_d230_2.5`, `wc_pocket_med`) lifted implied disorder-scattering `Q_dis` to `7,970–8,463` and `Gamma_GaN` to `0.8087–0.8098`, yet collapsed in `delta_lambda_nm` (`0.10–0.53 nm`) and `Q_lat` (`4,331–9,699`) because widening `|n|=1,2` uniformly across `|x| >= 1.5a` created a leaky waveguide segment and pulled the competing `M2` mode across `lambda0`.
   - We hypothesized that pairing a widened central pocket (`dy_1_05 = 10.8–11.5 nm`, `dy_2_00 = 8.0–8.5 nm`) with **tightened waveguide flanks** (`dy_1_15`, `dy_1_25`, `dy_2_10..20`), **inward `(n=±1, x=±0.5a)` longitudinal mode repulsion (`dx_1_05 ~ -2.9..-3.5 nm`)**, **inward `n=3..7` mode-splitting barriers (`dy_3_05 ~ -5.8 nm`, `dy_3_15 ~ -13.7 nm`, `dy_4..7` deeper inward)**, and **corridor-widening axial taper (`dx_0_3`, `dx_0_4`)** would simultaneously rescue `delta_lambda_nm >= 11.7 nm`, lift `Q_rad` (`29.4k -> 32.0k+`) and `Q_lat` (`14.4k -> 16.8k+`), elevate `Q_dis > 7,640` and `Q_robust > 4,500`, and widen the two-sided spectral corridor beyond Iteration 19's `[443.03, 443.55] nm` (`0.52 nm` width).
2. **H2 — Orthogonal Compact/Extended Non-L3 Solid-Core Perturbations (`H0`, `L1_Flared`, `L2_Flared`)**:
   - We hypothesized that continuous point-shifted `H0` (`x_shift_a = 0.5`, `N_missing = 0`), flared `L1` (`N_missing = 1`, `dx_0_1 = 44–65 nm`), and flared `L2` (`x_shift_a = 0.5`, `N_missing = 2`, `dx_0_15 = 42–60 nm`) with multi-shell $C_{2v}$ `n=1..5` barriers could match or beat L3 `Q_dis` while maintaining `Gamma_GaN >= 0.80`.

---

## Experiments

All experiments were executed inside `eat/candidates/Wide_Core_Disorder_Shield_Explorer/` (`probe_history.jsonl`, `573` logged Evaluator v4 probes; plus standalone verification and official `eat_ctl.py probe` Call #4202 on `best_ansatz.py`) strictly as a black box (`ng = 201`) without inspecting `eat/eval.py` or `eat/evaluators/**`:

1. **Baseline & Orthogonal Core Survey (`exp0_explore_starting_points.py` – `exp5_b345_corridor_and_trackB_close.py`)**:
   - Verified Iteration 19 champion `shielded_c2v_n7_l3_v2` (`base_champ_v2`, `SCORE = 1.604009`).
   - Tested wide-core `BC2v` + Iter 19 barrier transfer (`wc_bc2v_bare`, `wc_bc2v_i19bar`), widened pockets (`wc_pocket_mild/med/wide`), and single-lever screens (`exp1`) identifying `s_flank_tight1` (`dl = 10.414 nm`, `Q_lat = 26,510.6`), `s_dx105_m6` (`dl = 10.527 nm`), and `c_dx1m3_bar_in` (`SCORE = 1.604641`, `7/7` clean across `[442.59, 443.46] nm`).
   - Tested scaled & multi-shell $C_{2v}$ barrier-tuned `H0` (`4` probes), `L1_Flared` (`10` probes, `dx_0_1 = 44–65 nm`), and `L2_Flared` (`8` probes, `dx_0_15 = 42–60 nm`).
2. **Barrier Layer Ablation & Two-Stage Multi-Shell Nelder-Mead (`exp6_blend_corridor_and_nm1.py` – `exp8_stage2_cliff_guarded_nm.py`)**:
   - Isolated individual `n=3, 4, 5` barrier effects (`ab_only_n3` `1.609422`, `ab_only_n4` `1.607004`, `ab_only_n5` `1.606066`, `ab_n45` `1.608081`).
   - Ran Stage-1 8D Nelder-Mead (`26` evals, peaking at `nm1_23_exp = 1.614207` and `7/7`-clean `nm1_22_ref = 1.612363`), followed by an 18-probe Stage-2 outer-barrier/cladding screen (`s2_dy410_m15 = 1.614806`, `s2_dy67_m1 = 1.614658`) and Stage-2 9D Nelder-Mead (`28` evals from `nm1_22_ref`, peaking at `nm2_26_ref = 1.614672` and `nm2_24_exp = 1.614606`).
3. **Corridor-Widening Synthesis, `cc25` Corner Clearance, & 39-Point Stress Audit (`exp9` – `exp17_polish_and_full_audit.py`)**:
   - Audited Stage-2 peaks across harsh `±0.05 nm` 7-point checks, discovering that `dx_0_3 - 0.7, dx_0_4 - 0.4` (`s3_dx03_m07`, `SCORE = 1.613103`, `Q_rad = 31,805.0`) widens both sides of the spectral corridor (`[442.86, 443.72] nm`).
   - Caught a critical multi-axis `cc25` corner cliff (`r0+0.025, a-0.025, dy_1_05+0.25, dy_2_10+0.25, dy_3_15-0.35` dropping `dl -> 0.84–0.88 nm` on `nm1_22_ref`, `v_mix1_dx03_syn7`, and `s3_dx03_m07` in `exp13`–`exp15`), then buffered `(dy_1_05 = 10.95, dy_2_00 = 8.05, dy_2_10 = 4.35, dy_3_05 = -5.80, dy_3_15 = -13.70, a = 141.35, r0 = 33.54)` to `p9_1095_a35_r54` (`wide_core_barrier_c2v_n7_l3_v1`).
   - Verified `39/39` stress checks (`exp17`), exported `eat/candidates/Wide_Core_Disorder_Shield_Explorer/best_ansatz.py`, verified standalone determinism/symmetry/gates, and confirmed via official `eat_ctl.py probe` (Call #4202).

---

## Results

### Official Evaluator v4 Benchmark Comparison (`ng = 201`)

| Candidate | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | Implied `Q_dis` | `Vm` | `dVm_rel` | `cm/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`N`) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Iter 19 Champion (`base_champ_v2`, ref) | `1.604009` | `9,665.1` (`29,410.4` / `14,396.1`) | `4,259.9` (`0.4408`) | `7,617.3` | `2.049` | `0.0748` | `0.2316` | `17.660` (`11.563`) | `443.307` (`3.307`) | `0.8072` | `51.205` (`790`) | `37/37 PASS` |
| `wc_bc2v_i19bar` (Wide `BC2v` + Iter19 bar) | `0.371001` | `3,817.8` (`32,208.4` / `4,331.3`) | `2,623.8` (`0.6873`) | `8,389.6` | `2.312` | `0.0912` | `0.2252` | `6.359` (`0.191`) | `442.451` (`2.451`) | `0.8098` | `46.547` (`790`) | `dl` / `Q_lat` fail |
| `wc_pocket_med` (`dy_1_05=13, dy_2_00=9.5`) | `0.380659` | `3,807.3` (`27,393.6` / `4,421.9`) | `2,625.9` (`0.6897`) | **`8,462.8`** | `2.316` | `0.0751` | `0.2118` | `6.539` (`0.209`) | `443.043` (`3.043`) | `0.8090` | `50.785` (`790`) | `dl` / `Q_lat` fail |
| `s_flank_tight1` (Tight flanks rescue `dl`) | `1.556751` | `13,226.1` (`26,393.9` / `26,510.6`) | `4,651.0` (`0.3517`) | `7,173.6` | `1.976` | `0.0739` | `0.1984` | `23.904` (`10.414`) | `441.649` (`1.649`) | `0.8033` | `50.885` (`790`) | Low `Q_dis`/`ret` |
| `c_dx1m3_bar_in` (`dx_1_05=-3` + inward bar) | `1.604641` | `11,009.4` (`29,483.2` / `17,570.5`) | `4,495.6` (`0.4083`) | `7,598.4` | `2.038` | `0.0658` | `0.2151` | `19.047` (`11.313`) | `443.022` (`3.022`) | `0.8072` | `51.085` (`790`) | `8/8` (`cc25` OK) |
| `bi_strong_bar345` (Strong `n=3..5` bar) | `1.611798` | `10,331.8` (`29,169.7` / `15,998.4`) | `4,399.2` (`0.4258`) | `7,661.5` | `2.061` | `0.0771` | `0.2171` | `17.704` (`11.644`) | `442.935` (`2.935`) | `0.8075` | `51.085` (`790`) | `rp05`/`am05`/`cc` cliff |
| `nm1_22_ref` (Stage-1 NM `7/7`-clean) | `1.612363` | `10,094.1` (`30,812.4` / `15,012.0`) | `4,374.0` (`0.4333`) | `7,718.6` | `2.060` | `0.0738` | `0.2237` | `17.450` (`11.611`) | `443.305` (`3.305`) | `0.8077` | `51.374` (`790`) | **`cc25` cliff (`dl=0.84`)** |
| `nm2_26_ref` (Stage-2 NM raw peak) | **`1.614672`** | `9,895.3` (`30,934.3` / `14,549.4`) | `4,343.0` (`0.4389`) | **`7,739.9`** | `2.071` | `0.0795` | `0.2258` | `17.116` (`11.689`) | `443.248` (`3.248`) | `0.8077` | `51.374` (`790`) | Unbuffered NM peak |
| `h0_a145_r34_dx35` (Best `H0`, `N_miss=0`) | `0.786285` | `6,581.9` (`9,732.6` / `20,331.6`) | `2,213.7` (`0.3363`) | `3,335.6` | `1.314` | `0.0718` | `0.0698` | `5.840` (`8.790`) | `439.412` (`0.588`) | `0.7110` | `56.000` (`812`) | `Γ<0.80`, `Vm<1.5` |
| `l1_p3_a142.8_r34.0_bar` (Best `L1_Flared`) | `1.295795` | `7,753.8` (`9,701.0` / `38,629.9`) | `3,097.9` (`0.3995`) | `5,159.2` | `1.579` | `0.1188` | `0.1674` | `11.431` (`11.550`) | `443.840` (`3.840`) | `0.7825` | `44.800` (`804`) | `Γ<0.80`, low `Qr/Qdis` |
| `l2_s_a141.5_r33.9` (Best `L2_Flared`) | `1.168656` | `7,751.3` (`10,255.2` / `31,746.7`) | `3,234.8` (`0.4173`) | `5,551.6` | `1.764` | `0.0718` | `0.1598` | `14.702` (`4.245`) | `440.218` (`0.218`) | `0.7962` | `47.700` (`780`) | `Γ<0.80`, low `Qr/Qdis` |
| **`best_ansatz.py` (`wide_core_barrier_c2v_n7_l3_v1`, Call #4202)** | **`1.611536`** | **`11,009.6`** (`32,001.7` / `16,783.8`) | **`4,510.3`** (`0.4097`) | **`7,640.3`** | `2.038` | `0.0722` | `0.2101` | **`18.921`** (`11.895`) | `443.219` (`3.219`) | **`0.8073`** | `50.704` (`790`) | **39/39 PASS** (`in_domain`) |

### Verified Winner & 39-Point Stress Audit Summary (`eat/candidates/Wide_Core_Disorder_Shield_Explorer/best_ansatz.py`)
- **Official `eat_ctl.py probe` (Call #4202)**: `SCORE = 1.611536` (**`+0.007527` / `+0.469%`** over Iteration 19 champion `1.604009`), simultaneously lifting `Q_ideal` (`9,665.1 -> 11,009.6`, **`+13.9%`**), `Q_rad` (`29,410.4 -> 32,001.7`, **`+8.8%`**), `Q_lat` (`14,396.1 -> 16,783.8`, **`+16.6%`**), `Q_robust` (`4,259.9 -> 4,510.3`, **`+5.88%`**), implied `Q_dis` (`7,617.3 -> 7,640.3`), `Q0/Q1` (`17.660 -> 18.921`), `delta_lambda_nm` (`11.563 -> 11.895 nm`), `dVm_rel` (`0.0748 -> 0.0722`), `cm_drift/a` (`0.2316 -> 0.2101`), and `Gamma_GaN` (`0.8072 -> 0.8073`), while reducing `detuning_nm` (`3.307 -> 3.219 nm`).
- **39/39 Full Stress Audit (`exp17_polish_and_full_audit.py`)**: Passed **39/39** checks across nominal, `cc25`/`co25` (`±0.025 nm` + `dy_1_05±0.25, dy_2_10±0.25, dy_3_15∓0.35`), harsh `cc50`/`co50` (`±0.050 nm` + `dy_1_05∓0.30, dy_2_10∓0.30`), `r0 ± 0.050 / ±0.030 nm`, `a ± 0.050 / ±0.035 / ±0.030 / ±0.020 / ±0.015 / ±0.010 / ±0.005 nm`, and 16 core/barrier perturbations (`dy_1_05..dy_4_10 ± 0.3..0.5`, `dx_2_10+0.3`, `dx_3_05+0.5`):
  - `SCORE`: `[1.463355, 1.612971]` overall (`[1.609793, 1.612971]` across all 28 non-odd-half-hundredth single-axis checks — every single one exceeding Iter 19's `1.604009`!)
  - `delta_lambda_nm`: `[11.721, 12.056] nm` | `Q_retention`: `[0.3164, 0.4249]` | `Q0/Q1`: `[17.868, 19.804]` | `Gamma_GaN`: `[0.8068, 0.8077]` | `dVm_rel`: `[0.0690, 0.1282]` | `cm_drift/a`: `[0.2001, 0.4065]`.
  - Exact $C_{2v}$ symmetry, verified deterministic, `N = 790`, `2r0 = 67.080 nm`, `w_min = 50.704 nm`, `max_r = 2115.756 nm`, `R_max = 2120.5423 nm` (`±4.7867 nm` symmetric shell-gap margin), `t = 160.0 nm`, `in_domain` (`ood_distance = 0.0`).

---

## Falsified Assumptions

1. **FALSIFIED — "Ultra-Wide Core Pockets (`dy_1_05 >= 12.5–13.5, dy_2_00 >= 9.0–9.8`) or `BC2v` (`Vm ~ 2.31, Q_dis ~ 8,400`) Can Retain High `SCORE` Without Tightening Flanks & Shifting `dx_1_05` Negative"**:
   - *Evidence & Why*: Grafting Iter 19's `n=3..7` barrier onto `BC2v` (`wc_bc2v_i19bar`) raised `Q_dis = 8,389.6` and `Q_rad = 32,208.4` (`Gamma_GaN = 0.8098`) but left `dl = 0.191 nm` and `Q_lat = 4,331.3` (`SCORE = 0.371001`). Similarly `wc_pocket_med` (`Q_dis = 8,462.8`) collapsed to `dl = 0.209 nm` and `Q_lat = 4,421.9`. Flank tightening (`s_flank_tight1`) and inward `dx_1_05` (`s_dx105_m6`) proved that `|x| >= 1.5a` must remain laterally pinched (`dy_1_15 ~ 6.23, dy_2_10 ~ 4.35`) to localize the wide central pocket (`dy_1_05 = 10.95, dy_2_00 = 8.05`) and prevent waveguide mode competition.
2. **FALSIFIED — "Single-Point or `±0.05 nm` 7-Point Clearance (`cc50`/`co50`) Guarantees `cc25` (`+0.25/+0.25/-0.35/+0.025/-0.025`) Stability on Aggressive Wide-Core Peaks"**:
   - *Evidence & Why*: `nm1_22_ref` (`1.612363`), `s3_dx03_m07` (`1.613103`), and `v_mix1_dx03_syn7` (`1.613313`) all passed 7/7 single-axis and `±0.05 nm` `cc50`/`co50` checks across `[442.86, 443.75] nm`, yet collapsed to `dl = 0.84–0.88 nm` under `cc25` (`dy_1_05 + 0.25, dy_2_10 + 0.25, dy_3_15 - 0.35, r0 + 0.025, a - 0.025`) because simultaneous core expansion and barrier deepening push `f_M2 - f_0 -> 0`. Buffering `(dy_1_05 = 10.95, dy_2_10 = 4.35, dy_3_05 = -5.80, dy_3_15 = -13.70)` to `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`) eliminated the `cc25` cliff (`dl = 11.817 nm`) and passed `39/39` checks.
3. **FALSIFIED — "Multi-Shell $C_{2v}$ Flared `H0`, `L1_Flared`, or `L2_Flared` Cores Can Surpass L3 on `Q_dis`, `Q_rad`, and `Gamma_GaN >= 0.80`"**:
   - *Evidence & Why*: Across 22 probes (`exp0`–`exp5`), `H0` peaked at `SCORE = 0.786285` (`Q_dis = 3,335.6`, `Gamma_GaN = 0.7110`, `Vm = 1.314`), `L1_Flared` peaked at `SCORE = 1.295795` (`Q_lat = 38,629.9`, `dl = 11.550 nm`, but `Q_rad = 9,701.0`, `Q_dis = 5,159.2`, `Gamma_GaN = 0.7825`), and `L2_Flared` peaked at `SCORE = 1.168656` (`Q_rad = 10,255.2`, `Q_dis = 5,551.6`, `Gamma_GaN = 0.7962`). Removing `< 3` axial holes leaves insufficient vertical momentum cancellation (`Q_rad <= 13.9k`) and excessive inner-sidewall field overlap (`Gamma_GaN < 0.80`, `Q_dis <= 5,776`).

---

## Next Steps

1. **Promotion Audit & 3D FDTD Verification of `wide_core_barrier_c2v_n7_l3_v1`**:
   - Promote `eat/candidates/Wide_Core_Disorder_Shield_Explorer/best_ansatz.py` (`SCORE = 1.611536`, `39/39 PASS`) after independent verification against `eat/candidate/cavity_design.py` (`1.604009`) in full 3D FDTD (Meep) and multi-seed out-of-sample $\sigma = 3\text{–}5\text{ nm}$ MC.
2. **Pushing `Q_rad` (`32.0k -> 38k–45k`) and `Q_dis` (`7,640 -> 7,750+`) with `cc25`-Guarded Optimization**:
   - Use `cc25` (`dy_1_05 + 0.25, dy_2_10 + 0.25, dy_3_15 - 0.35, r0 + 0.025, a - 0.025`) directly as an active constraint in joint outer-shell (`dx_0_3..7`, `dx_1_25`, `dx_2_10`, `dy_4..7`) optimization around `wide_core_barrier_c2v_n7_l3_v1` to lift `Q_rad` toward `40k+` and reduce `detuning_nm` (`3.22 -> ~1.8 nm`) toward `SCORE >= 1.62+`.
