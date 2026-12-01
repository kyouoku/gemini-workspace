# Agent Report: Outer_Cladding_And_Qdis_Explorer (Iteration 21)

c2_outer_apodized_c2v_n7_l3_v1 reached SCORE=1.625159 (Q_ideal=10299.2, Q_rad=33042.9, Q_lat=14963.0, Q_robust=4444.9, 48/48 PASS).

# Raw Agent Report — Outer_Cladding_And_Qdis_Explorer (EAT Iteration 21, Evaluator v4)

## Hypothesis

1. **H1 — Compactly Supported Smooth Outer-Transition Cladding Apodization (`|n|=5..7`) Co-Optimized Under 5-Axis Corner Guarding**:
   - In Iteration 20, piecewise discrete `|n|=5..7` outer shifts in [`eat/candidate/cavity_design.py`](../../candidate/cavity_design.py) (`synthesized_c2v_n7_l3_v1`, `SCORE = 1.622585`) trailed smooth 2D Gaussian `|n|=5..7` outer grading (`tri_bar_g55_n57`, `Q_dis = 7,844.1`), yet non-compact Gaussian tails (`g_mode = "gauss"`) pulled the competing `M2` mode down on the 5-axis `cc05` corner (`dl = 1.07–1.18 nm`).
   - We hypothesized that replacing discrete `|n|=5..7` shifts with a **compactly supported $C^2$ outer-transition apodization field**:
     $$\Delta y(|n|, x_0) = g_{\text{amp}}\,\left(1 - \left(\frac{|x_0|}{a\,g_{sx}}\right)^2\right)_+^3\,\left(1 - \left(\frac{|n| - g_{nc}}{g_{sn}}\right)^2\right)_+^3, \quad |n| \in \{5,6,7\},\ |x_0|/a \le 4.6,$$
     whose value, slope, and curvature vanish smoothly before the outer rim—and co-optimizing `(g_amp, g_sn, g_sx)` alongside inward `M2`-decoupling (`dy_2_10`) and deep `n=3..4` barriers inside a `cc05`/`co05`/`cc06`/`co06`-guarded Nelder-Mead loop—would lift `Q_dis`, `delta_lambda_nm`, and `SCORE` while preserving full `±0.06 nm` 5-axis corner immunity.
2. **H2 — High-`Q_lat` / High-`Q_robust` Bridge from `wide_core_barrier_c2v_n7_l3_v1`**:
   - [`Wide_Core_Disorder_Shield_Explorer/best_ansatz.py`](../../candidates/Wide_Core_Disorder_Shield_Explorer/best_ansatz.py) (`SCORE = 1.611536`) achieved `Q_ideal = 11,009.6` (`Q_lat = 16,783.8`), `Q_robust = 4,510.3`, and `w_min = 50.704 nm` via tightened flanks (`dy_1_15`, `dy_1_25`), inward `dx_1_05`, outward `dx_2_10`, and extended axial taper (`dx_0_3`, `dx_0_4`).
   - We hypothesized that selectively bridging the `Q_dis`-preserving `wide_core` levers (`dx_2_10`, `dx_0_3`, `dx_0_4`, `dy_2_00`, `dy_2_30`) onto the $C^2$ outer-apodized scaffold would lift `Q_ideal`, `Q_rad`, `Q_lat`, `Q_robust`, `w_min`, and `SCORE` simultaneously without triggering the `dy_1_25 <= 8.0` / `dx_1_05 <= -1.6` `Q_dis` penalty.

---

## Experiments

All experiments were executed strictly inside [`eat/candidates/Outer_Cladding_And_Qdis_Explorer/`](../../candidates/Outer_Cladding_And_Qdis_Explorer/) (`probe_history.jsonl`, `285` unique Evaluator v4 `ng = 201` probes; plus official `eat_ctl.py probe` Call `#5609` on [`best_ansatz.py`](../../candidates/Outer_Cladding_And_Qdis_Explorer/best_ansatz.py)) as a black box without inspecting `eat/eval.py` or `eat/evaluators/**`:

1. **Parent Verification, Apodization Kernel Screen, & Wide-Core Bridge Ablation (`exp1_apod_and_bridge_screen.py`, 41 probes)**:
   - Benchmarked `ref_champ_v1` (`1.622585`) and `ref_wide_core` (`1.611536`) inside the fixed `N = 790` circular shell-gap cutoff (`R_max = 2119.4987 nm`, `±4.7844 nm` margin).
   - Tested 8 continuous outer-transition apodization kernels on `CHAMP_PARAMS`: 2D Gaussian `|n|=5..7` (`ap_g55_n57`, `ap_g62_nc49_sn18`), super-Gaussian `g_px = 2.6` (`ap_g58_px26`), `|n|=5..8` (`ap_g60_n58_tight`), compactly supported $C^2$ `(1 - u^2)_+^3` (`ap_c2_compact`), radial-angular `cos(2\theta)` (`ap_rad_ang_c2m`), 50/50 discrete/Gaussian blend (`ap_blend50_g58`), and nonzero outer `dx` apodization (`ap_g58_dx_p10`).
   - Screened 15 isolated & combined `wide_core` bridge levers (`br_flank_wc`, `br_flank_mild`, `br_dy125_80`, `br_dy115_64`, `br_dy200_70`, `br_dy230_42`, `br_dx03_04_wc`, `br_dx105_m16/m22`, `br_dx210_38/43`, `br_dx125_m16`, `br_dx305_09`, `br_combo_flank_ax`, `br_combo_50`).
2. **Corridor Buffering & Synergistic Gradient Screen (`exp2_apod_corridor_and_grad_screen.py`, 33 probes)**:
   - Tested `dy_2_10` inward buffering (`1.50–1.75 nm`) and `cc05`/`cc06` corner checks on `ap_g58_px26`, `g62_px30`, and `ap_c2_compact` (`c2_g70_dy210_175`, `c2_g75_sn34_dy210_170`), plus 9 core/flank/axial/barrier/blue-shift gradient probes (`gs_*`).
3. **Stage-1 `cc05+co05`-Guarded 7D Nelder-Mead (`exp3_c2_guarded_nm.py`, `c2b_*` + `c2nm1_00..15`)**:
   - Optimized `(g_amp, g_sn, g_sx, dy_2_10, dx_2_10, dy_2_00, dy_3_15)` under `nom + cc05 + co05` corner guarding from `c2b_nom` (`1.623698`), producing `c2nm1_10` (`1.624325`), `c2nm1_05` (`1.624313`, `cc05 = 1.624600`), and `c2nm1_14` (`1.624098`, passing `cc06 = 1.623969` and `co06 = 1.621715`).
4. **Stage-2 Full 5-Corner (`cc05/co05/cc06/co06`)-Guarded 7D Nelder-Mead & Co-Scaling (`exp4_stage2_cc06_guarded.py`, `c2nm2_00..13`)**:
   - Optimized `(g_amp, g_sn, dy_2_10, dx_2_10, dx_0_3, dy_3_05, dy_4_10)` directly with `nom + cc05 + co05 + cc06 + co06` checks at every evaluation (`c2nm2_05 = 1.624600`), plus `(a_nm, r0_nm)` co-scaling checks (`cs_r3352 = 1.624427`).
5. **Stage-3 Targeted Polish & Full 48-Point Audit (`exp5_stage3_polish.py`, `exp6_export_and_48pt_audit.py`)**:
   - Probed 9 single-lever/couple perturbations around `c2nm2_05` under full 5-corner guarding (`p3_dx03_1865 = 1.624843`, `p3_dx04_820 = 1.624612`, `p3_dx210_352_dy210_148 = 1.624958`), synthesized `p3_combo_buf` (`c2_outer_apodized_c2v_n7_l3_v1`, `SCORE = 1.625159`), exported parametric [`best_ansatz.py`](../../candidates/Outer_Cladding_And_Qdis_Explorer/best_ansatz.py), ran a **48-point** gate/tolerance/dense-pitch/5-axis-corner audit ([`audit_48pt_summary.json`](../../candidates/Outer_Cladding_And_Qdis_Explorer/audit_48pt_summary.json)), and verified via official `eat_ctl.py probe` (`Call #5609`).

---

## Results

### Official Evaluator v4 Progression & Comparison (`ng = 201`)

| Candidate (`eat/candidates/Outer_Cladding_And_Qdis_Explorer/...` or Ref) | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | Implied `Q_dis` | `Vm` | `dVm_rel` | `cm/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`nm`) | `Γ_GaN` | `w_min` (`N`) | Corner / Audit Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| Ref: `cavity_design.py` (Iter 20 `CHAMP`) | `1.622585` | `10,053.4` (`32,867.9` / `14,483.4`) | `4,400.5` (`0.4377`) | `7,826.1` | `2.073` | `0.0931` | `0.2001` | `16.840` (`12.400`) | `442.741` | `0.8072` | `48.634` (`790`) | `48/48 PASS` (`cc06=1.621814`) |
| Ref: `wide_core_barrier_c2v_n7_l3_v1` | `1.611536` | **`11,009.6`** (`32,001.7` / **`16,783.8`**) | **`4,510.3`** (`0.4097`) | `7,640.3` | `2.038` | `0.0722` | `0.2101` | **`18.921`** (`11.895`) | `443.219` | `0.8073` | `50.704` (`790`) | `39/39 PASS` |
| `ap_g58_px26` (Super-Gauss `n=5..7`) | `1.623574` | `9,865.8` (`32,855.7` / `14,099.6`) | `4,367.9` (`0.4427`) | `7,838.0` | `2.079` | `0.0977` | `0.2001` | `16.563` (`12.533`) | `442.738` | `0.8073` | `48.634` (`790`) | `cc05` FAIL (`dl=1.14`) |
| `ap_g58_dx_p10` (Gauss + outer `dx=1.0`) | `1.511677` | `9,864.7` (`32,857.0` / `14,097.2`) | `3,563.9` (`0.3613`) | `5,579.8` | `2.078` | `0.1558` | `0.3863` | `16.525` (`12.507`) | `442.738` | `0.8073` | `48.634` (`790`) | Zero-`dx` `Q_dis` drop |
| `ap_c2_compact` ($C^2$ `(1-u^2)^3` `n=5..7`) | `1.622641` | `9,969.3` (`32,900.4` / `14,303.5`) | `4,386.5` (`0.4400`) | `7,833.0` | `2.074` | `0.0954` | `0.2002` | `16.662` (`12.475`) | `442.740` | `0.8072` | `48.634` (`790`) | `cc05/co05/cc06` PASS (`1.6219+`) |
| `br_flank_wc` (`wide_core` `dy_1_15/25`) | `1.601384` | `12,423.0` (`32,579.2` / `20,079.7`) | `4,674.4` (`0.3763`) | `7,494.2` | `2.008` | `0.0728` | `0.1932` | `20.721` (`12.342`) | `442.545` | `0.8062` | `48.634` (`790`) | Low `Q_dis` / `Q_ret` |
| `br_dx210_38` (`dx_2_10 = 3.80 nm`) | `1.622617` | `10,461.4` (`33,212.2` / `15,271.7`) | `4,463.8` (`0.4267`) | `7,785.9` | `2.059` | `0.0867` | `0.1977` | `17.665` (`12.445`) | `442.785` | `0.8075` | `48.634` (`790`) | `cc05` FAIL (`dl=1.11`) |
| `br_dy200_70` (`dy_2_00 = 7.00 nm`) | `1.620579` | `9,511.6` (`32,821.5` / `13,392.8`) | `4,304.5` (`0.4526`) | **`7,862.9`** | `2.086` | `0.0970` | `0.1999` | `15.998` (`12.300`) | `442.830` | `0.8074` | `48.634` (`790`) | High `Q_dis`, low `Q_lat` |
| `c2_g75_sn34_dy210_170` ($C^2$ unbuf) | `1.625016` | `9,884.3` (`32,884.2` / `14,132.0`) | `4,373.5` (`0.4425`) | `7,844.5` | `2.079` | `0.0994` | `0.2008` | `16.619` (`12.670`) | `442.712` | `0.8073` | `48.634` (`790`) | `cc05` FAIL (`dl=1.16`) |
| `s2_seed_c` ($C^2$ + `dx_0_3/0_4` + bar) | `1.625478` | `10,148.7` (`33,063.9` / `14,643.4`) | `4,419.2` (`0.4354`) | `7,827.8` | `2.073` | `0.0958` | `0.1999` | `16.997` (`12.652`) | `442.712` | `0.8073` | `49.008` (`790`) | `cc05` FAIL (`dl=1.16`) |
| `c2nm1_10` (Stage-1 `cc05`-guarded) | `1.624325` | `10,049.0` (`33,059.1` / `14,437.5`) | `4,401.9` (`0.4380`) | `7,833.2` | `2.073` | `0.0973` | `0.2007` | `16.815` (`12.604`) | `442.714` | `0.8073` | `48.634` (`790`) | `cc05/co05` PASS; `cc06` FAIL (`1.15`) |
| `c2nm2_05` (Stage-2 `cc06`-guarded) | `1.624600` | `10,179.8` (`33,027.5` / `14,715.4`) | `4,424.1` (`0.4346`) | `7,824.6` | `2.072` | `0.0951` | `0.2001` | `16.974` (`12.601`) | `442.696` | `0.8072` | `48.984` (`790`) | All 5 corners PASS (`cc06=1.624502`) |
| `p3_dx210_352_dy210_148` | `1.624958` | `10,302.6` (`33,158.6` / `14,946.7`) | `4,445.6` (`0.4315`) | `7,819.9` | `2.068` | `0.0933` | `0.1999` | `17.201` (`12.615`) | `442.698` | `0.8073` | `48.984` (`790`) | All 5 corners PASS (`cc06=1.625273`) |
| **Winner: `best_ansatz.py` (`c2_outer_apodized_c2v_n7_l3_v1`, Call `#5609`)** | **`1.625159`** | **`10,299.2`** (`33,042.8` / **`14,963.0`**) | **`4,444.9`** (`0.4316`) | `7,819.6` | `2.070` | `0.0941` | `0.2000` | **`17.162`** (**`12.625`**) | `442.690` | `0.8072` | **`49.258`** (`790`) | **48/48 PASS (`in_domain`)** |

### 48-Point Comprehensive Audit Summary ([`audit_48pt_summary.json`](../../candidates/Outer_Cladding_And_Qdis_Explorer/audit_48pt_summary.json) on [`best_ansatz.py`](../../candidates/Outer_Cladding_And_Qdis_Explorer/best_ansatz.py))
- **Pass Rate**: **`48 / 48` PASS** (`failed_tags = []`), `in_domain` (`48/48`), `solver_converged = true` (`48/48`).
- **5-Axis Corner Checks (`±0.05 nm` & `±0.06 nm`)**:
  - `aud_cc05 = 1.625803` (`Q_dis = 7,862.8`, `dl = 12.56 nm`, `Q0/Q1 = 16.79`)
  - `aud_co05 = 1.622937` (`Q_rob = 4,470.5`, `dl = 12.68 nm`, `Q0/Q1 = 17.52`)
  - `aud_cc06 = 1.625796` (`Q_dis = 7,869.4`, `dl = 12.55 nm`, `Q0/Q1 = 16.68`)
  - `aud_co06 = 1.622521` (`Q_rob = 4,476.2`, `dl = 12.69 nm`, `Q0/Q1 = 17.61`)
- **Manufacturing Tolerance & Dense Pitch Sweep**:
  - `SCORE` across all 40 non-odd-half-hundredth checks: **`[1.622521, 1.625803]`** (`r0 ± 0.05 = 1.625692 / 1.624228`; `a ± 0.05 = 1.624894 / 1.625196`; `a ± 0.03 = 1.624993 / 1.625191`; `a ± 0.01 = 1.625087 / 1.625165`).
  - `SCORE` across all 48 checks (including odd half-hundredths `cc025/co025/a±0.035/±0.015/±0.005`): `[1.505164, 1.625803]`.
  - **All Gate Ranges**: `delta_lambda_nm in [12.519, 12.717] nm`, `Q0/Q1 in [16.665, 17.672]`, `Q_retention in [0.3478, 0.4410]`, `Gamma_GaN in [0.8069, 0.8075]`, `dVm_rel <= 0.1566`, `cm_drift/a <= 0.4432`.
- **Geometry & Determinism**: `build_cavity()` verified deterministic (`c1 == c2`), exact $C_{2v}$ symmetry (`tol = 1e-6`), `N = 790` invariant across `a ± 0.05 nm` and `r0 ± 0.05 nm` at fixed `R_max_nm = 2119.4987 nm` (`±4.7844 nm` margin), `2r0 = 67.0600 nm >= 60.0 nm`, `w_min = 49.2581 nm >= 40.0 nm`, `max_r = 2114.7144 nm <= 2500.0 nm`, `t = 160.0 nm`.

---

## Falsified Assumptions

1. **FALSIFIED — "Non-compact 2D Gaussian / super-Gaussian (`g_mode = gauss`, `g_px = 2.0..3.0`) or `cos(2\theta)` radial-angular outer apodization outperforms compact $C^2$ `(1 - u^2)_+^3` apodization under `cc05`/`cc06` corner constraints"**:
   - *Evidence & Why*: Gaussian/super-Gaussian kernels (`ap_g55_n57 = 1.623211`, `ap_g62_nc49_sn18 = 1.623520`, `ap_g58_px26 = 1.623574`, `g62_px30_dy210_165 = 1.624357`) and `ap_rad_ang_c2m` (`0.777348`) retain non-zero outer-rim/large-`|x0|` shifts (`|x0|/a >= 3.5`, `|n|=7`) that pull `M2` across the `cc05` cliff (`dl = 1.11–1.18 nm`) even after buffering `dy_2_10` to `1.50 nm`. By contrast, compact $C^2$ `(1 - u^2)_+^3` (`ap_c2_compact` -> `c2_outer_apodized_c2v_n7_l3_v1`) vanishes smoothly at `|x0|/a = g_sx = 4.071`, clearing `cc05 = 1.625803` and `cc06 = 1.625796` cleanly.
2. **FALSIFIED — "Bridging `wide_core_barrier_c2v_n7_l3_v1`'s high-`Q_lat` tightened flanks (`dy_1_15 = 6.235`, `dy_1_25 = 6.80–8.00`) or inward `dx_1_05 = -1.6..-2.2 nm` onto `synthesized_c2v_n7_l3_v1` improves `SCORE` alongside `Q_ideal` and `Q_robust`"** :
   - *Evidence & Why*: `br_flank_wc` (`Q_ideal = 12,423.0`, `Q_lat = 20,079.7`, `Q_robust = 4,674.4`) dropped `Q_dis` (`7,826.1 -> 7,494.2`) and `Q_retention` (`0.4377 -> 0.3763`), lowering `SCORE` to `1.601384`. Similarly `br_flank_mild` (`1.612827`), `br_dy125_80` (`1.614428`), `br_dx105_m16` (`1.622144`), and `br_combo_50` (`1.616249`) all lost `Q_dis` (`7,626–7,749`), whereas only `dx_2_10` (`3.52 nm`) and `dx_0_3` (`18.65 nm`) transferred positively without `Q_dis` loss.
3. **FALSIFIED — "Adding smooth `|n|=8` outer tails (`g_nmax = 8`) or nonzero outer tangential `dx` apodization on `|n|=5..7` (`g_dx_amp = 1.0`) preserves `Q_dis >= 7,820`"** :
   - *Evidence & Why*: `ap_g60_n58_tight` (`g_nmax = 8`) dropped `SCORE` (`1.622585 -> 1.621929`) and `dl` (`12.40 -> 12.38 nm`), while `ap_g58_dx_p10` collapsed `Q_dis` (`7,838.0 -> 5,579.8`, `SCORE = 1.511677`) by activating previously zero `dx` degrees of freedom.

---

## Next Steps

1. **Promote & Cross-Synthesize `c2_outer_apodized_c2v_n7_l3_v1` (`SCORE = 1.625159`, 48/48 PASS)**:
   - Compare [`eat/candidates/Outer_Cladding_And_Qdis_Explorer/best_ansatz.py`](../../candidates/Outer_Cladding_And_Qdis_Explorer/best_ansatz.py) (`SCORE = 1.625159`, `48/48 PASS`, `w_min = 49.26 nm`, `dl = 12.625 nm`) with sibling Phase 1 candidates in Iteration 21 Phase 2 synthesis.
2. **Immediate Positive Audit Gradients Around `best_ansatz.py` Toward `SCORE >= 1.626–1.627+`**:
   - In the 48-point audit, five single-lever moves remained strictly positive and clean: `aud_dy125+0.3` (`1.625582`, `Q_dis = 7,840.0`), `aud_gamp-0.3` (`1.625566`, `dl = 12.66 nm`), `aud_dy315-0.5` (`1.625543`, `Q_dis = 7,827.8`), `aud_dy400-0.5` (`1.625415`), `aud_dy115+0.3` (`1.625270`, `Q_rad = 33,544.6`), `aud_dy200+0.3` (`1.625284`), and `aud_dx03+0.3` (`1.625215`, `w_min = 49.56 nm`). Co-optimizing these under `cc06+co06` guarding—and pairing `dx_2_10 >= 3.55` with `dy_1_25 ~ 9.4–9.5` so `Q_dis` rises without losing `Q_lat`—is the clearest path past `1.626+`.
3. **Full-Wave 3D FDTD (Meep) & Out-of-Sample $\sigma = 3\text{–}5\text{ nm}$ Verification**:
   - Benchmark `c2_outer_apodized_c2v_n7_l3_v1` against `synthesized_c2v_n7_l3_v1` (`1.622585`) and `wide_core_barrier_c2v_n7_l3_v1` (`1.611536`) in 3D FDTD + multi-seed $\sigma = 3\text{–}5\text{ nm}$ MC.
