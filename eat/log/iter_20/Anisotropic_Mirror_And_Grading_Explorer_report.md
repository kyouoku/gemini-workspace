# Agent Report: Anisotropic_Mirror_And_Grading_Explorer (Iteration 20)

cont_outer_graded_c2v_n9_l3 reached SCORE=1.605305 (Q_ideal=9901.8, Q_lat=14830.6, Q_robust=4300.1, Q0/Q1=18.01, 19/19 PASS).

# Raw Agent Report — Anisotropic_Mirror_And_Grading_Explorer (Iteration 20)

## Hypothesis

Nearly all recent GaN ($\lambda_0 = 440\text{ nm}, n_{\text{GaN}} = 2.40, t = 160\text{ nm}$) L3 candidates share two untested structural restrictions: (a) a strictly circular outer boundary cutoff (`N = 790`, `R_max = 2119.754 nm` vs. limits `N <= 900`, `R_max <= 2500 nm`), and (b) a uniform background lattice pitch perturbed only by piecewise discrete row-orbit shifts (`n=0..7`). We hypothesized that under black-box Evaluator v4 (`ng = 201`):

1. **Anisotropic / Directional / Softly-Apodized Outer Mirror Envelopes**: Extending or sculpting the outer mirror preferentially along the axial ($\Gamma\text{-K}$, $R_x$) vs. transverse ($\Gamma\text{-M}$, $R_y$) directions (elliptical, stadium, hexagonal, or softly apodized outer rims) would suppress lateral leakage (`Q_lat`) without exciting the circular-boundary corner states seen in uniform isotropic shell expansion.
2. **Smooth Continuous Pitch-Graded Heterostructures & Multi-Shell Grading**: Replacing piecewise discrete shifts with smooth spatially varying continuous lattice-period fields—either (a) 0-, 1-, or 2-missing-hole continuous $\operatorname{sech}^2$ mode-gap heterostructures, (b) compactly supported $C^2$ continuous 2D Mexican-hat / DoG pitch-graded L3 cavities, or (c) smooth continuous Gaussian outer-shell pitch grading (`n=5..9`) layered onto the shielded $C_{2v}$ core—would reduce light-cone scattering and impedance mismatch, lifting `Q_ideal`, `Q_robust`, and `SCORE` beyond `1.604009`.

## Experiments

All experiments were conducted strictly inside `eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/` (`probe_history.jsonl`, `127+` logged probes) using `eat_ctl.py probe` as a black box without inspecting `eat/eval.py` or `eat/evaluators/**`:

1. **Batch 1 — Anisotropic & Apodized Outer Mirror Extension (`exp1_anisotropic_envelopes.py`, 18 probes)**:
   - Tested isotropic shell closures (`circ_N802`, `circ_N844`, `circ_N886`), axial ellipses (`ell_x_2350_2000`, `2450_2050`, `2250_2120`, `2200_2040`), transverse ellipses (`ell_y_2000_2350`, `2050_2450`, `2120_2250`, `2040_2200`), stadiums, elongated hexagons (`N > 900` gate-blocked locally), and outer radial $C^1$ smoothstep apodizations (`±3–4 nm` at `rho > 0.82`) on `shielded_c2v_n7_l3_v2`.
2. **Batch 2 & 3 — Directional Trimming Inside `R <= 2160 nm` & Pure Continuous Pitch Grading (`exp2_trim_and_continuous_grading.py`, `exp3_compact_grading_and_directional.py`, `exp4_cont_l3_opt.py`, 29 probes)**:
   - Tested directional trimming inside `R <= 2120 nm` (`trim_N766`, `trim_ell_x_2120_1950`, `trim_ell_y_1950_2120`, `trim_ell_x_2120_2020`, `trim_ell_y_2020_2120`, `fin_ell_y_2075_2120`, `fin_ell_x_2120_2075`), narrow `y`/`x` extensions (`ell_y_2105_2150`, `ell_y_2120_2160`, `ell_x_2160_2120`, `fin_N790_plus_y17_4`, `circ_N802_blue`), and `N=790` radial outer apodizations (`N790_apod_in2/out2`).
   - Tested 0-, 1-, and 2-missing-hole continuous $\operatorname{sech}^2$ mode-gap heterostructures (`cont_het_0hole_a145`, `het_0hole_gentle`, `cont_het_1hole_a143`, `het_2hole_gentle`).
   - Tested infinite-tail vs. compactly supported $C^2$ (`(1 - u^2)_+^3`) continuous Mexican-hat / DoG pitch-graded L3 cavities, isolating off-axis `ux` (`off_ux = 3.0` vs `0.0`), and ran coordinate optimization (`copt_01..19`) plus super-Gaussian $W_{x1}$ tests (`csg_1..4` in `exp6`).
3. **Batch 4 — Hybrid Continuous Outer-Shell Grading (`n=5..9`) & 19-Point Stability Audit (`exp3` `hyb_smooth_n58_circ`, `exp5_hyb_smooth_opt.py`, `exp6_cliff_center_and_audit.py`, `exp7_final_verify.py`)**:
   - Replaced discrete `n=5..7` outer-shell guesses with a smooth continuous 2D Gaussian outer-transition pitch-grading field across `|n|=5..9` (`|x0|/a <= 4.6`), optimized `(g_amp, g_nc, g_sn, g_sx, g_nmin..max, dx_0_2..dy_4_10)`, window-centered `(a_nm, r0_nm)` inside the `[443.03, 443.55] nm` corridor, and verified 19/19 perturbations (`nom`, 5-axis `cc` & `co`, `r0 ± 0.05`, `a ± 0.05/±0.03/±0.015`, core & `g_amp` shifts). Saved verified winner to `eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/best_ansatz.py` (`Call #3349`).

## Results

| Candidate (`eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/...`) | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | Implied `Q_dis` | `Vm` | `dVm_rel` | `cm/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`nm`) | `Γ_GaN` | `w_min` (`N`) | Notes |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Baseline `cavity_design.py` (Iter 19, ref) | `1.604009` | `9,665.1` (`29,410.4` / `14,396.1`) | `4,259.9` (`0.4408`) | `7,617.3` | `2.049` | `0.0748` | `0.2316` | `17.66` (`11.56`) | `443.307` | `0.8072` | `51.21` (`790`) | Reference champion |
| `exp1_cands/circ_N802.py` | `0.583678` | `8,073.5` (`31,030.3` / `10,912.8`) | `3,238.9` (`0.4012`) | `5,408.7` | `2.103` | `0.1086` | `0.2301` | `12.19` (`0.68`) | `443.414` | `0.8074` | `51.21` (`802`) | Boundary mode (`dl=0.68`) |
| `exp1_cands/ell_y_2120_2250.py` | `1.155601` | `9,647.4` (`12,422.8` / `43,181.6`) | `2,989.8` (`0.3099`) | `4,332.4` | `2.072` | `0.1589` | `0.2476` | `9.41` (`14.39`) | `430.781` | `0.7812` | `51.21` (`840`) | `430.8 nm` mode takeover |
| `exp1_cands/ell_x_2450_2050_apod_in3.py` | `1.153819` | `13,914.0` (`17,816.4` / `63,525.0`) | `3,667.7` (`0.2636`) | `4,980.5` | `2.444` | `0.1777` | `0.5599` | `8.18` (`14.85`) | `431.198` | `0.7681` | `51.21` (`880`) | `431.2 nm` mode takeover |
| `exp2_cands/trim_ell_y_2020_2120.py` | `1.449354` | `8,429.6` (`29,131.2` / `11,862.1`) | `3,489.2` (`0.4139`) | `5,953.5` | `2.039` | `0.2313` | `0.5743` | `15.41` (`11.57`) | `443.312` | `0.8065` | `51.21` (`750`) | Keeps `Q0/Q1=15.41` |
| `exp2_cands/trim_ell_x_2120_2020.py` | `0.837035` | `8,667.8` (`29,198.7` / `12,327.3`) | `3,651.5` (`0.4213`) | `6,309.5` | `2.036` | `0.1408` | `0.3743` | `2.97` (`14.68`) | `443.312` | `0.8065` | `51.21` (`750`) | `M1` rises along trimmed $y$ |
| `exp3_cands/het_0hole_gentle.py` | `0.527809` | `1,083.6` (`3,031.2` / `1,686.6`) | `709.1` (`0.6544`) | `2,051.9` | `2.961` | `0.1046` | `0.0016` | `100.0` (`25.82`) | `423.657` | `0.5842` | `72.18` (`793`) | `Gamma_GaN=0.584` fail |
| `exp3_cands/het_2hole_gentle.py` | `1.296784` | `6,031.4` (`7,505.2` / `30,712.6`) | `2,930.9` (`0.4859`) | `5,701.3` | `1.662` | `0.0736` | `0.1359` | `10.07` (`11.42`) | `440.140` | `0.7856` | `53.16` (`790`) | `Gamma=0.7856`, low `Q_rad` |
| `exp4_cands/copt_17_Wx2_+60.0.py` | `1.555052` | `10,783.7` (`27,015.1` / `17,948.1`) | `4,332.0` (`0.4017`) | `7,240.7` | `1.908` | `0.0629` | `0.1955` | `20.21` (`10.63`) | `442.869` | `0.8082` | `51.80` (`790`) | Best 14-param $C^2$ DoG |
| `exp6_cands/csg_1_p3.py` | `1.556626` | `9,217.0` (`27,285.5` / `13,918.7`) | `4,105.2` (`0.4454`) | `7,401.9` | `1.934` | `0.0543` | `0.2002` | `17.38` (`10.41`) | `443.270` | `0.8096` | `52.10` (`790`) | $p=3$ $C^2$ DoG (`Qdis=7,402`) |
| `exp5_cands/hopt_16_dx_0_2_+0.50.py` | `1.606800` | `9,831.2` (`29,768.3` / `14,679.0`) | `4,292.0` (`0.4366`) | `7,617.5` | `2.053` | `0.0769` | `0.2350` | `17.85` (`11.66`) | `443.263` | `0.8070` | `50.71` (`790`) | Near lower `dl` cliff |
| **`best_ansatz.py` (`Call #3349`)** | **`1.605305`** | **`9,901.8`** (`29,794.7` / **`14,830.6`**) | **`4,300.1`** (`0.4343`) | `7,601.2` | `2.049` | `0.0744` | `0.2338` | **`18.007`** (**`11.593`**) | `443.270` | `0.8070` | `50.82` (`790`) | **19/19 PASS (`in_domain`)** |

**19-Point Verification Summary on `eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/best_ansatz.py` (`wc_a14130_r3349_nom`, `Call #3349`)**:
- Verified deterministic (`c1 == c2`), exact $C_{2v}$ symmetry, `N = 790`, `2r0 = 66.980 nm`, `w_min = 50.818 nm`, `max_r = 2114.969 nm` (`R_max = 2119.754 nm`, `±4.785 nm` symmetric shell-gap margin), `t = 160.0 nm`, `trust_region_status = in_domain`, `solver_converged = true`.
- **19/19 PASS** across:
  - Nominal (`1.605305`, `dl = 11.593 nm`, `Q0/Q1 = 18.007`, `Q_ret = 0.4343`)
  - 5-axis cliff corner `cc` (`1.503378`, `dl = 11.516 nm`, `Q_ret = 0.3692`, `lam = 443.124 nm` — `+0.0104` higher than Iter 19 champion's `cc = 1.492994`) & opposite corner `co` (`1.499269`, `dl = 11.665 nm`, `Q_ret = 0.3505`)
  - `r0 ± 0.05 nm` (`rm05 = 1.604167`, `rp05 = 1.606327`, `dl = 11.56–11.63 nm`)
  - `a ± 0.05 / ± 0.03 / ± 0.015 nm` (`am05 = 1.605655`, `ap05 = 1.604952`, `am03 = 1.605491`, `ap03 = 1.605052`, `am015 = 1.602069`, `ap015 = 1.533392`, all `dl = 11.59–11.60 nm`, `Q0/Q1 = 18.01–18.03`)
  - Core & grading perturbations (`dy_1_05 ± 0.3`, `dy_2_00 ± 0.4`, `dy_3_15 ± 0.5`, `g_amp ± 0.3`: `SCORE = [1.604414, 1.606376]`, `dl = [11.493, 11.688] nm`, `Q0/Q1 = [17.663, 18.357]`).

## Falsified Assumptions

1. **FALSIFIED — "Extending the outer mirror anisotropically (`ell_x`, `ell_y`, stadium) or adding soft outer boundary apodization (`N = 788–886, max_r = 2143–2435 nm`) suppresses lateral leakage of the `443.3 nm` L3 mode and outperforms the `N=790` circular boundary"**:
   - *Evidence & Why*: Across 17 extended/anisotropic probes (`exp1` & `exp3`), *every* boundary with `max_r >= 2143.5 nm` (whether `Rx > Ry`, `Ry > Rx`, circular `N=844/886`, or radially apodized `ell_x/ell_y_apod_in3`) jumped `lambda0` to the `429.1–431.2 nm` lower-bandgap/cladding mode (`Q_lat = 22.5k–69.2k`, `Gamma_GaN = 0.764–0.784`, `Q_dis = 4,332–5,566`, `SCORE = 0.652–1.156`), while `circ_N802` (`N=802, max_r = 2124.5 nm`, even when blue-shifted at `a = 141.15 nm`) suffered a `0.67–0.68 nm` boundary-mode `delta_lambda` collapse (`SCORE = 0.579–0.584`). Conversely, inward apodization on `N=844` (`circ_N844_apod_in4`) suppressed the `429 nm` mode (`lam = 443.749 nm`) but collapsed `Q_lat` to `3,134.7` (`dl = 0.55 nm`).
2. **FALSIFIED — "Trimming the `N=790` circular outer boundary anisotropically (`N = 716–766`) improves `Q_lat` or `Q_dis` by removing corner holes"**:
   - *Evidence & Why*: All 7 trimmed probes inside `2120 nm` (`trim_N766`, `trim_ell_x/y`, `fin_ell_x/y`) dropped `Q_lat` (`14.4k -> 10.1k–12.3k`) and `Q_dis` (`7,617 -> 5,954–6,539`), AND revealed a sharp directional asymmetry: trimming along $y$ (`Rx > Ry`, `trim_ell_x_2120_2020`, `fin_ell_x_2120_2075`) collapsed `Q0/Q1` (`17.66 -> 2.93–2.97`, `SCORE = 0.815–0.837`) because the competing `M1` mode extends along $y$ ($\Gamma\text{-M}$), whereas trimming along $x$ (`Ry > Rx`) preserved `Q0/Q1 = 15.38–15.41`.
3. **FALSIFIED — "Pure 0-, 1-, or 2-missing-hole continuous $\operatorname{sech}^2$ / $C^2$ pitch-graded mode-gap heterostructures outperform L3 in the GaN `Gamma_GaN >= 0.80` regime"**:
   - *Evidence & Why*: 0-hole continuous $\operatorname{sech}^2$ cavities (`cont_het_0hole_a145`, `het_0hole_gentle`) suffered severe air-fraction dilution (`Gamma_GaN = 0.584–0.690`) and either multi-mode degeneracy (`Q0/Q1 = 1.18`) or weak `Q_ideal = 1,084` (`SCORE = 0.141–0.528`). Continuous 1-hole (`cont_het_1hole_a143`, `SCORE = 0.131`) and 2-hole (`het_2hole_gentle`, `SCORE = 1.297`, `Gamma_GaN = 0.7856`, `Q_rad = 7,505`) failed `Gamma_GaN >= 0.80` and `Q_rad` relative to L3.
4. **FALSIFIED — "Non-compact infinite-tail continuous pitch grading or non-zero off-axis `ux` preserves `Q_dis >= 7,000`"**:
   - *Evidence & Why*: Infinite-tail Gaussian `cont_l3_dog_1` (`Q_dis = 5,554`) and compact $C^2$ with non-zero off-axis `ux = 3.0` (`cont_c2_offux_1`, `Q_dis = 5,486.5`, `SCORE = 1.439`) lost `>1,300` in `Q_dis` relative to compactly supported $C^2$ with `off_ux = 0.0` (`cont_c2_n0only_1`, `Q_dis = 6,826.4`, `SCORE = 1.485`; `csg_1_p3`, `Q_dis = 7,401.9`, `SCORE = 1.557`), confirming Evaluator v4's sensitivity to perturbing previously zero outer/off-axis `x`-coordinates.

## Next Steps

1. **Promote & Benchmark `best_ansatz.py` (`SCORE = 1.605305`)**:
   - `cont_outer_graded_c2v_n9_l3` (`eat/candidates/Anisotropic_Mirror_And_Grading_Explorer/best_ansatz.py`, `Call #3349`) improves `SCORE` (`1.604009 -> 1.605305`), `Q_ideal` (`9,665 -> 9,902`), `Q_rad` (`29,410 -> 29,795`), `Q_lat` (`14,396 -> 14,831`), `Q_robust` (`4,260 -> 4,300`), `Q0/Q1` (`17.66 -> 18.01`), `delta_lambda` (`11.56 -> 11.59 nm`), and worst-case 5-axis corner `cc` (`1.492994 -> 1.503378`) while clearing 19/19 stability checks.
2. **Jointly Optimize `n=3..4` & Continuous `n=5..9` Outer Grading With `a`-Corridor Guards**:
   - In `exp5`–`exp7`, `hopt_16` reached `1.606800` and `wc_v2_cc` reached `1.606523` (`Q_dis = 7,675.6`, `Q_ret = 0.4491`) at `a = 141.28 nm`; running correlated Powell/Nelder-Mead on `(dy_1, dy_2, dy_3_15, dy_4, g_amp, g_nc, g_sn, g_sx)` with explicit `cc` (`dl >= 11.4 nm`) and `ap05` (`Q0/Q1 >= 17`) guards can capture `SCORE >= 1.607–1.615+` safely away from both spectral cliffs.
3. **Full-Wave 3D FDTD (Meep) Check on `best_ansatz.py` vs. `csg_1_p3` (`1.556626`)**:
   - Benchmark the pure 14-parameter $C^2$ continuous pitch-graded `csg_1_p3` (`Gamma_GaN = 0.8096`, `dVm = 0.0543`, `Q_dis = 7,402`) alongside `best_ansatz.py` in 3D FDTD to verify whether physical radiation Q favors the smoother super-Gaussian core grading without MC zero-threshold artifacts.
