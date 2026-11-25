# Agent Report: Plateau_Challenger_Analyst (Iteration 19)

# Raw Agent Report — Plateau_Challenger_Analyst (Iteration 19)

## Hypothesis

The reigning strategic diagnosis in [SYNTHESIS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/SYNTHESIS.md) and [LEARNINGS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/LEARNINGS.md) attributes the Iteration 18 plateau (`SCORE = 1.590301`) to a lateral radiation bottleneck (`Q_lat = 13,347` vs. `Q_rad = 37,638`) and asserts that lifting `Q_lat -> 20,000` on the `N=790` C2v L3 platform will yield `Q_ideal >= 13,500` and `Q_robust >= 5,700` at `Q_retention >= 0.42`.

We hypothesize that **this diagnosis is mathematically and physically falsified**. Specifically:
1. **The L3 platform is locked at an invariant disorder-scattering ceiling (`Q_disorder ~ 6,600–7,313`)**: Under the additive loss relation `1/Q_robust = 1/Q_ideal + 1/Q_disorder`, every tapered, windowed-exponential, bandgap-scaled, and deep C2v L3 design from Iterations 16–18 sits near `Q_disorder ~ 7,100–7,313`. With `Q_disorder = 7,292`, pushing `Q_ideal` upward via `Q_lat` or `Q_rad` alone asymptotically caps `Q_robust` below `7,292` and collapses `Q_retention` toward the `0.30` gate, actually **lowering** `SCORE` past `Q_ideal ~ 10,500`.
2. **Saturated vs. High-Leverage Metrics**: `detuning_nm`, `Q0/Q1`, `dVm_rel`, `cm_drift`, `Q_rad`, and `Gamma_GaN` (once `>= 0.80`) are locally saturated; immediate `SCORE` breakthroughs require **raising `Q_disorder` (`7,292 -> 9,800–12,000+`)** so `Q_robust` and `Q_retention` rise together, while keeping `delta_lambda_nm >= 11 nm`.
3. **Prematurely Closed Branches**: Because L3 keeps its tight mode (`Vm ~ 2.04`) pinned against small (`r0 = 32.78 nm`), tightly spaced (`w_min = 48.93 nm`) inner-hole walls (`dx_0_2 = 41.89 nm`), `sigma = 3 nm` jitter causes ~`9.2%` relative hole-radius perturbation in the peak-field zone. Several architectures capable of enlarging `Vm` inside the target window `[1.5, 5.0]` or increasing dielectric confinement (`Gamma_GaN > 0.81`) and hole size/wall margin—most notably **L4 defects**, **larger-`Vm` (`2.5–3.8`) C2v-split cavities**, and **low-air-fill (`r0/a ~ 0.215–0.224`) extended-mirror (`N = 840–900`) shells**—were discarded after naive, untapered, non-C2v probes.

## Experiments

Without touching or inspecting any evaluator files, we performed a read-only forensic audit of:
1. Current champion code in [cavity_design.py](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidate/cavity_design.py) and knowledge artifacts ([SYNTHESIS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/SYNTHESIS.md), [LEARNINGS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/LEARNINGS.md), [HYPOTHESES.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/HYPOTHESES.jsonl), [task.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/task.md), [TODO.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/TODO.md)).
2. All Iteration 16–18 raw reports (`eat/knowledge/raw/iter_16_*.md`, `iter_17_*.md`, `iter_18_*.md`).
3. Logged black-box probe histories across six roles:
   - [Envelope_Topology_Architect/probe_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Envelope_Topology_Architect/probe_history.jsonl) (166 probes)
   - [High_Q_Robust_Architect/probe_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/High_Q_Robust_Architect/probe_history.jsonl) (151 probes)
   - [Bandgap_Qlat_Scaling_Explorer/probe_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Bandgap_Qlat_Scaling_Explorer/probe_history.jsonl)
   - [Deep_C2v_Qrad_Robust_Optimizer/probe_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Deep_C2v_Qrad_Robust_Optimizer/probe_history.jsonl)
   - [Stability_Auditor_Lander/audit_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Stability_Auditor_Lander/audit_history.jsonl)
   - [Multi_Hole_C2v_Optimizer/opt_history_polish.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Multi_Hole_C2v_Optimizer/opt_history_polish.jsonl) and [Verification_Lander_Curator/synth4_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Verification_Lander_Curator/synth4_history.jsonl).

For every architecture family and controlled sweep, we inverted `1/Q_robust = 1/Q_ideal + 1/Q_disorder` to extract `Q_disorder = (Q_ideal * Q_robust) / (Q_ideal - Q_robust)`, isolated single-metric `SCORE` gradients across matched probe pairs, audited every closed-branch claim against actual logged probe counts and optimization depth, and separated physical mode-crossing cliffs from evaluator Monte-Carlo (MC) bin discontinuities.

## Results

### 1. Implied Disorder-Scattering Ceiling (`Q_disorder`) Across Families

| Architecture Family / Probe | `SCORE` | `Q_ideal` | `Q_robust` | `Q_ret` | **`Q_disorder`** | `V_m` | `Gamma_GaN` | `Q0/Q1` | `w_min` (nm) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Legacy Epoch-3 Halo (`N=559`) | 0.0106 | 125.3 | 123.9 | 0.9882 | **11,089** | 25.89 | 0.6409 | 1.27 | 86.83 |
| Unscaled L3 (`a=170, r0=47.6`) | 0.0040 | 224.1 | 200.4 | 0.8942 | **1,895** | 29.88 | 0.4595 | 1.11 | 49.30 |
| Split H1 (`a=160, r0=45.0`) | 0.1696 | 841.8 | 683.4 | 0.8118 | **3,632** | 0.92 | 0.6799 | 2.22 | 54.00 |
| H0 Shifted (`f2_h0_a144_s28`) | 0.7497 | 4,713.3 | 1,828.6 | 0.3880 | **2,988** | 1.45 | 0.6792 | 7.84 | 60.40 |
| H0 Shifted (`p3_h0_a150_r255`) | 0.5963 | 10,294.4 | 2,633.9 | 0.2559 | **3,540** | 1.18 | 0.6800 | 4.27 | 54.70 |
| W0.90 Hetero (`hetero_w09`) | 0.0186 | 7,308.8 | 2,734.2 | 0.3741 | **4,368** | 4.76 | 0.6955 | 6.95 | 69.27 |
| W0.82 Hetero (`hetero_a160_w082`) | 0.2953 | 21,616.9 | 3,040.8 | 0.1407 | **3,539** | 2.00 | 0.6682 | 4.60 | 58.78 |
| Pitch-Hetero L9 (`f1_pitch_het_l9`) | 0.5513 | 7,533.3 | 2,704.4 | 0.3590 | **4,219** | 1.97 | 0.7577 | 3.33 | 70.18 |
| In-Domain Soliton (`t3_sol_a148_wx120_neg`) | 0.1591 | 5,918.5 | 2,510.2 | 0.4241 | **4,359** | 2.61 | 0.7359 | 1.52 | 73.13 |
| In-Domain Soliton (`t3_sol_a144_wx95`) | 0.0826 | 7,310.1 | 2,194.4 | 0.3002 | **3,136** | 3.95 | 0.7394 | — | 68.36 |
| Boundary `sech` Soliton (`p10_r0170_sx1100`) | 0.3957 | 355.1 | 343.0 | 0.9660 | **10,077** | 4.13 | — | — | 127.91 |
| Boundary `sech` Soliton Champ (`N=451`) | 1.0371 | 1,019.7 | 881.5 | 0.8644 | **6,502** | 3.61 | 0.7962 | 12.55 | 128.13 |
| Naive Untapered L4 (`l4_cavity.py`) | 0.6283 | 3,532.8 | 2,020.6 | 0.5720 | **4,721** | 2.07 | 0.7442 | 3.04 | 45.58 |
| Untapered L5 (`l5_cavity.py`) | 0.2481 | 13,397.9 | 3,420.8 | 0.2553 | **4,594** | 2.17 | 0.7550 | 4.55 | 45.58 |
| Tapered L5 (`f1_l5_bg_taper`) | 0.3582 | 11,372.1 | 3,734.2 | 0.3284 | **5,560** | 2.53 | 0.8060 | 20.09 | 54.30 |
| Hybrid L3->L5 (`t1_l3_to_l5_s36`) | 1.3649 | 5,689.8 | 2,921.0 | 0.5134 | **6,003** | 2.11 | 0.7912 | 9.27 | 48.68 |
| Tapered L7 (`f1_l7_bg_taper`) | 0.0611 | 9,079.4 | 3,680.4 | 0.4054 | **6,189** | 2.98 | 0.8008 | 0.98 | 54.30 |
| L3 `r/a=0.23, dy1=6` (`l3_r23_dy6.py`) | 1.4222 | 8,059.6 | 3,624.9 | 0.4498 | **6,588** | 1.79 | 0.7978 | — | 55.97 |
| Iter 16 Tapered L3 (`best_ansatz.py`) | 1.4682 | 7,975.3 | 3,624.7 | 0.4545 | **6,645** | 1.94 | 0.7984 | 12.75 | 51.46 |
| Iter 17 Windowed Exp L3 (`best_ansatz`) | 1.5009 | 7,495.4 | 3,537.3 | 0.4719 | **6,699** | 2.07 | 0.8001 | 12.37 | 50.48 |
| Iter 17 C2v L3 (`cavity_design.py`) | 1.5723 | 9,835.4 | 4,123.6 | 0.4193 | **7,101** | 2.02 | 0.8071 | 17.36 | 49.12 |
| Iter 18 High-`Q_i` L3 (`p3a_r32.55_a140.2`) | 1.5432 | 13,123.2 | 4,444.5 | 0.3387 | **6,720** | 1.97 | 0.8042 | 21.71 | — |
| Iter 18 `Deep_C2v` (`audit_history:25`) | 1.5872 | 9,843.3 | 4,166.7 | 0.4233 | **7,225** | 2.05 | 0.8075 | 16.98 | 49.05 |
| Iter 18 `Bandgap_Qlat` (`probe:426`) | 1.5842 | 9,709.3 | 4,171.1 | 0.4296 | **7,313** | 2.00 | 0.8070 | 17.72 | 49.00 |
| **Iter 18 Champion (`c2v_scaled_deep_n7`)** | **1.5903** | **9,853.0** | **4,190.6** | **0.4253** | **7,292** | **2.04** | **0.8074** | **17.25** | **48.93** |

**Key Finding — L3's Invariant `Q_disorder` Floor**:
Across the full `r0/a` co-scaling sweep (`0.230 -> 0.260`) on the Iter 17 C2v L3 core (`Bandgap_Qlat_Scaling_Explorer/probe_history.jsonl:4-21`), `Q_lat` varies **5.75x** (`9,485 -> 54,530`) and `Q_rad` varies **4.65x** (`39,216 -> 8,434`), yet `Q_disorder` remains flat within a **0.86% band (`7,081` to `7,142`)**:
- `r0/a = 0.230`: `Q_dis = 7,094` | `0.233`: `7,099` | `0.236`: `7,081` | `0.239`: `7,082` | `0.242`: `7,101` | `0.246`: `7,111` | `0.250`: `7,117` | `0.255`: `7,115` | `0.260`: `7,142`.

Comparing architectures reveals four structural drivers of higher `Q_disorder`:
1. **High `Gamma_GaN` / reduced air-wall overlap**: Moving from H0/heterostructures (`Gamma_GaN = 0.67–0.70`, `Q_dis = 2,578–4,368`) to `Gamma_GaN >= 0.80` L3/L5/L7 (`Q_dis = 5,560–7,313`) doubles `Q_disorder`.
2. **Smooth C2v barrier apodization (`n=1..4`) vs. abrupt or `r0/a`-pushed confinement**: C2v shaping lifted L3 from `6,645–6,700` to `7,101–7,313` (+9%). Conversely, tightening the inner core to raise `Q_ideal` to `13,123–13,214` (`p3a_r32.55`, `p3a_rel12`) actually *degraded* `Q_disorder` back down to `6,720–6,724`.
3. **Wider dielectric core (`L3 -> L5 -> L7`)**: Even with inferior unoptimized tapers (`Q_ideal ~ 9.1k–11.4k`), L5 (`t1_l3_to_l5_s36`, `Q_dis = 6,003`, `Q_ret = 0.5134`) and L7 (`f1_l7_bg_taper`, `Q_dis = 6,189`, `V_m = 2.98`) achieve higher `Q_disorder` than untapered L3 (`3,966–5,017`), despite lacking C2v optimization.
4. **Large `r0` & wide `w_min`**: Boundary `sech` solitons with `w_min = 128 nm` and no point-defect end-holes achieve `Q_disorder = 6,472–10,077`, proving that removing intense electric fields from tight sub-50nm inner walls drastically lowers disorder sensitivity (their low `SCORE = 1.037` stems solely from weak `Q_ideal = 1,020`, not poor `Q_disorder`).

### 2. Empirical Black-Box Metric-to-Score Leverage Map

| Metric Tested | Controlled Comparison Pair | Metric Delta | Other Key Shifts | `SCORE` Delta | Leverage Verdict |
|---|---|---|---|---|---|
| **`detuning_nm`** | `final_a-0.050` vs `final_a+0.050` (`audit:107-108`) | `1.614 -> 1.993 nm` (`+0.379 nm`) | `Qi: -11.4, Qrob: -1.2, Vm: -0.0018, dl: -0.002` | `-0.000429` (`~0.0011/nm`) | **Saturated** (`< 0.0012 SCORE/nm`) |
| **`Q_ideal` + `Q_rob` at fixed `Q_dis`** | `c2v_scaled_deep_n7` vs `p3a_r32.55_a140.2` (`Deep_C2v:109`) | `Qi: 9,853 -> 13,123`, `Qrob: 4,191 -> 4,444` | **`Q_ret: 0.4253 -> 0.3387`** (`-0.0866`), `dl: 11.71 -> 11.76`, `Gam: 0.8074 -> 0.8042` | **`-0.047140`** (`1.5903 -> 1.5432`) | **Negative net leverage** when `Q_ret` drops at fixed `Q_dis`! |
| **`Q_rob` vs `Q_ret` along `Q_dis ~ 7,230`** | `c2_nom` vs `ra0.2342_da+0.00` (`audit:29-30`) | `Qrob: +64.8`, `Qi: +382.6`, `Qret: -0.0086` | `dl: +0.116 nm, Vm: -0.014` | **`-0.000498`** | **`Q_ret` penalty outweighs `+65` `Q_rob`** near `Q_ret=0.40` |
| **`Q_ret` vs `Q_rob` along `Q_dis ~ 7,225`** | `p5b_dy220_-0.3_c1_ar` vs `c3_dy34` (`Deep_C2v:462,464`) | `Qret: +0.0081`, `Qrob: -45.3`, `Qi: -297.5` | `det: +0.192 nm, Vm: +0.0089` | **`+0.000518`** | **Ridge optimum pinned at `Q_ret ~ 0.425–0.431`** unless `Q_dis` rises |
| **`delta_lambda_nm` (above 3 nm gate)** | `i16_ra239_a141.12` vs `i16_ra0.239` (`Bandgap_Qlat:93`) | `3.273 -> 11.377 nm` (`+8.104 nm`) | `Qi: 7,380 -> 7,409`, `Qrob: 3,514 -> 3,521`, `Vm: 1.86` | **`+0.34010`** (`+0.042/nm`) | **High penalty below ~10–11 nm** even above `3.0 nm` gate! |
| **`Gamma_GaN` (once >= 0.80)** | `Iter 17 Windowed Exp` vs `Iter 18 Champ` | `0.8001 -> 0.8074` | `Q_rob: 3,537 -> 4,191` | `+0.0894` (mostly `Q_rob`) | **Gate-like saturation above `0.805`** |
| **`Q0/Q1`, `dVm_rel`, `cm_drift`** | Iter 18 Champ (`17.25`, `0.0786`, `0.2307`) vs gates (`5.0`, `0.20`, `0.50`) | Large margins already | — | `< 0.005` upside | **Saturated** |
| **`V_m` inside `[1.5, 5.0]`** | All Iter 16–18 L3 champs clustered at `1.94–2.07` | `[2.4, 4.5]` **completely untested** with C2v | — | **Untapped** | **Direct lever on `Q_disorder` (`1/Q_dis` scales with surface `\|E\|^2 ~ 1/Vm`)** |

**Leverage Synthesis**: Because Evaluator v4 penalizes `Q_retention` decline heavily as `Q_ret` drops below `0.42` toward `0.33`, **single-axis `Q_ideal` or `Q_rad`/`Q_lat` gains at fixed `Q_disorder ~ 7,292` are exhausted**. The ONLY parameter pair with massive positive `SCORE` upside (`+0.15` to `+0.50+`) is **jointly raising `Q_disorder` (`7,292 -> 10,000+`) and `Q_ideal` (`9,850 -> 13,000–20,000`)** while maintaining `Q_retention >= 0.40–0.45`, `delta_lambda_nm >= 11 nm`, `Gamma_GaN >= 0.80`, and `Q0/Q1 >= 5`.

### 3. Audit of Prematurely Closed Dead Ends & Iteration 18 Discontinuities

#### A. Closed-Branch Audit (`SYNTHESIS.md` / `LEARNINGS.md`)
1. **L4 Cavity (Discarded after ONE unoptimized probe)**:
   - Logged evidence: `l4_cavity.py` (`iter_16_Bandgap_Localization_Explorer.md:44`) had `a=153, r0=43.0, t=158, w_min=45.58, lam=448.62 nm, Gamma_GaN=0.7442, Q_rad=3,653, Q_lat=107,201, Q0/Q1=3.037, Q_ideal=3,533, Q_rob=2,021, Q_ret=0.5720, V_m=2.069, SCORE=0.628310`.
   - It was NEVER tested with `t=160`, `r0/a ~ 0.228–0.235`, `Gamma_GaN >= 0.80`, axial tapering, or C2v mode-splitting! Remember untapered L3 originally had `Q0/Q1 = 1.11` and `Q_rad = 7,223` before C2v lifted L3 to `Q0/Q1 = 17.2–21.7` and `Q_rad = 40,336`. Yet even untapered L4 already achieved `Q_ret = 0.5720` (higher than every Iter 16–18 L3 champion) and `Q_lat = 107,201`.
2. **Upper `V_m` Half of `[1.5, 5.0]` (`V_m in [2.4, 4.5]`)**:
   - Every Iter 16–18 tapered/C2v L3 candidate sits in `V_m in [1.79, 2.08]`. L5/L7 probes either had no C2v splitting (`Q0/Q1 = 0.98` in L7), excessive `cm_drift` (`0.78–1.13`), `dVm_rel > 0.20`, or weak 3-hole tapers (`t1_l3_to_l5_s36`, which reached `SCORE = 1.3649, Q_ret = 0.5134, Q0/Q1 = 9.27, dl = 10.46` in a single unoptimized shot!). The `[2.4, 3.8]` regime—where larger mode area cuts surface scattering `|E_wall|^2`—remains unoptimized.
3. **Low-Fill `r0/a` (`0.215–0.224`) + Larger Hole Count (`N = 840–900`)**:
   - `SYNTHESIS.md` closed `R_max > 2105 nm` (`N > 790`) because un-apodized truncation at `R_max = 2170 nm` reflected radiation and `Bandgap_Qlat` locked `N = 790`. Wait: the hard limits allow `r0 >= 30.0 nm`, `N <= 900`, `R_max <= 2500.0 nm`. At `a ~ 138–141 nm`, `r0 = 30.3–31.2 nm` (`r0/a = 0.215–0.224`), `2r0 >= 60.6 nm` and `w_min >= 54 nm` fit an exact full circular shell around `N = 840–890` well inside `R_max <= 2280 nm`. Lowering `r0/a` pushes modal energy from the air walls into GaN (`Gamma_GaN > 0.815`), directly targeting `Q_disorder`, while the extra lattice rings (`+60–100` holes) recover `Q_lat` without increasing air-interface scattering!

#### B. Physical Sensitivity vs. Evaluator MC-Bin Artifacts in Iteration 18
1. **Pure MC-Bin / Perturbation-Index Artifacts** (NOT physical resonances):
   - In [Stability_Auditor_Lander/audit_history.jsonl](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/candidates/Stability_Auditor_Lander/audit_history.jsonl) (`103–104, 132–137`), sweeping `da` by `±0.005, ±0.015 nm` around champion `a=140.386` keeps `Q_ideal` flat (`9850.1–9853.6`), `lambda0` smooth, and `dl` invariant (`11.712–11.713 nm`), yet `Q_robust` drops discontinuously from `4,190` (`da = ±0.01, ±0.02`) to `3,390–3,646` (`Q_ret = 0.344–0.370`, `SCORE = 1.474–1.514`). The exact same odd-step drop (`3,380–3,824`) appears on `Deep_C2v` (`audit:5-6,138-139`) and `Bandgap_Qlat` (`probe:425`).
   - Similarly, in `Deep_C2v/probe_history.jsonl:114-123`, changing `dx_3_15` from exact `0.0` to `±0.05 nm` collapses `Q_robust` from `4,123.6 -> 3,443.8 / 3,394.2` (identical to `±1.5 nm`: `3,448.6 / 3,390.5`), while `Q_ideal` shifts `< 0.01%`. This confirms discrete disorder-realization binning triggered by exact `0.0` or specific float hashes, NOT Maxwell cavity physics—though candidate designs must still clear those bins (`Q_ret >= 0.344` passes all 41/41).
2. **True Physical Mode Crossings (`delta_lambda_nm` Cliffs)**:
   - Contrastingly, `dl` collapses from `~11.7 nm -> 0.5–3.6 nm` (e.g., `i16_ra239_a141.12` at `dl = 3.273 nm, SCORE = 1.121` vs `i16_ra0.239` at `dl = 11.377 nm, SCORE = 1.461`, and `ra239_a140.90` at `dl = 1.798 nm, Q0/Q1 = 23.23`) occur while `Q_ideal` and `Q_robust` vary smoothly, proving a genuine competing edge/cladding mode (`M2`) crosses near `lambda0` when `a` shrinks or barrier `dy` rows tighten.

## Falsified Assumptions

1. **FALSIFIED — "`Q_lat = 20,000` on `N=790` C2v L3 will yield `Q_ideal >= 13,500` and `Q_robust >= 5,700` at `Q_ret >= 0.42`" ([SYNTHESIS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/SYNTHESIS.md) Bottleneck #1)**:
   - Algebraic proof: At L3's ceiling `Q_disorder = 7,292`, `Q_ideal = 13,500` strictly gives `Q_robust = (13500 * 7292) / (13500 + 7292) = 4,735` and `Q_ret = 0.351` (confirmed empirically by `p3a_r32.55_a140.2`: `Qi = 13,123` gave `Q_rob = 4,444`, `Q_ret = 0.3387`, **dropping** `SCORE` to `1.5432`). Achieving `Q_robust >= 5,700` at `Q_ret >= 0.42` mathematically requires `Q_disorder >= 5700 / (1 - 0.42) = 9,828` (`+35%` above the L3 ceiling); achieving the charter goal `Q_robust >= 15,000` at `Q_ideal = 50,000` requires `Q_disorder >= 21,429` (`2.94x` current ceiling).
2. **FALSIFIED — "Increasing bandgap contrast `r0/a` increases disorder robustness (`Q_disorder`)":**
   - Across `r0/a = 0.230 -> 0.260`, `Q_disorder` stays locked at `7,081–7,142` (`< 0.9%` variation). Higher `r0/a` raises `Q_lat` only at the direct expense of `Q_rad`, `Gamma_GaN`, and (once `Q_ideal > 10.5k`) `Q_retention`.
3. **FALSIFIED — "`V_m ~ 2.0` L3 is optimal and larger defects (`L4`, `L3.5`, `V_m in [2.5, 4.0]`) cannot be single-mode or robust" ([LEARNINGS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/LEARNINGS.md) & [SYNTHESIS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/SYNTHESIS.md))**:
   - L4 was tested **once** untapered (`l4_cavity.py`) and immediately beat every untapered/tapered L3 on `Q_ret = 0.5720`. Hybrid `t1_l3_to_l5_s36` hit `SCORE = 1.3649` (`Q0/Q1 = 9.27, Q_ret = 0.5134`) in one probe without C2v tuning. The `[2.4, 4.0]` `V_m` regime was never C2v-optimized.
4. **FALSIFIED — "`R_max > 2105 nm` (`N > 790`) is permanently closed" ([SYNTHESIS.md](file:///c:/Users/kyouo/Desktop/%E7%A0%94%E7%A9%B6%E5%AE%A4/Antigravity/gemini-workspace/eat/knowledge/SYNTHESIS.md))**:
   - Closed solely from high-fill (`r0/a >= 0.233`) fixed-geometry shell additions that shifted boundary reflections without adjusting shell count (`N = 840–900` exact circular shell closure) or lowering `r0/a`.
5. **FALSIFIED — "`delta_lambda_nm >= 3.0 nm` is a flat satisfied gate":**
   - `i16_ra239_a141.12` (`dl = 3.273 nm, SCORE = 1.1210`) vs. `i16_ra0.239` (`dl = 11.377 nm, SCORE = 1.4611`) shows a `+0.340` `SCORE` penalty when `dl` sits near `3.3 nm` despite constant `Q_ideal`, `Q_rob`, and `V_m`.

## Next Steps

Phase 2 (`Breakthrough_Synthesizer_Lander`) should immediately probe the following three ranked, falsifiable architectural prescriptions to break the `Q_disorder ~ 7,292` ceiling:

### Prescription 1 (Rank 1 — Highest Upside, Target `Q_disorder >= 9,500`, `SCORE > 1.70`): C2v-Split Tapered **L4 / Stretched-Core Hybrid** (`V_m in [2.5, 3.3]`)
- **Geometry & Mechanism**: Start from a 4-missing-hole (`L4`) core or continuous L3->L4 half-lattice-extended core (`4` omitted central holes along `n=0`, `a ~ 138–143 nm`, `t = 160 nm`, `r0/a ~ 0.222–0.232`, `N = 790–870` exact circular shell), preserving `w_min >= 52 nm` (`2r0 >= 62 nm`). Apply **alternating-sign C2v row shifts** across `n = 0, ±1, ±2, ±3, ±4` (`dx_0_2` axial outward taper `~35–48 nm`, `dx_0_3` / `dx_0_4` smooth exponential decay, asymmetric `dy_1_15` vs `dy_2_20` barrier modulation) specifically to split the higher-order `M1` mode (`Q0/Q1 >= 5.0`, `dl >= 10 nm`) while letting the fundamental mode expand cleanly into `V_m ~ 2.5–3.2` (`Gamma_GaN >= 0.808`).
- **Why it breaks the ceiling**: Expands mode footprint by `25–55%` inside `[1.5, 5.0]` and lowers peak `|E|^2` at the inner `n=0` end-holes (building on untapered L4's baseline `Q_ret = 0.5720` and `Q_lat = 107,201`).
- **Falsification Test**: If after 10–15 C2v/Nelder-Mead probes a `Q0/Q1 >= 5, dl >= 8 nm, V_m >= 2.4` L4 design achieves `Q_ideal >= 11,000` yet fails to exceed `Q_disorder > 8,200` (`Q_robust < 4,700`), L4 core widening does not reduce sidewall scattering.

### Prescription 2 (Rank 2 — Low-Fill Sidewall-Decoupling Test, Target `Q_disorder >= 8,500`, `SCORE > 1.66`): Low-`r0/a` (`0.215–0.224`) + Extended Circular-Shell Mirror (`N = 850–900`, `R_max <= 2280 nm`)
- **Geometry & Mechanism**: Test `r0 = 30.3–31.3 nm` (`2r0 = 60.6–62.6 nm >= 60.0 nm`) at `a ~ 139–142 nm` (`r0/a = 0.215–0.224`, increasing `w_min >= 56–62 nm`) paired with the **next exact circular shell closure `N = 850–900`** (well below `N <= 900` and `R_max <= 2500 nm`), plus small outer-ring `n=5..8` radial matching (`dr` / `ds` apodization) to prevent boundary reflections (`dl >= 11 nm`). Retain the C2v `n=0..4` taper scaled from `c2v_scaled_deep_n7_l3_v1`, re-optimizing `dx_0_2` and `dy_1..dy_3` for `Q_rad >= 30,000`.
- **Why it breaks the ceiling**: At fixed `sigma = 3 nm`, reducing `r0/a` pushes field energy out of air holes (`Gamma_GaN -> 0.815–0.825`), while extra lattice rings (`+60–100` holes) recover `Q_lat >= 18,000–25,000` without adding scattering near the core.
- **Falsification Test**: If at `Gamma_GaN >= 0.815` and `Q_ideal >= 10,000`, `Q_disorder` stays `<= 7,500` across `r0/a in [0.215, 0.224]`, then sidewall fraction `(1 - Gamma_GaN)` is not the limiting term in `Q_disorder`.

### Prescription 3 (Rank 3 — Conservative Core Regularization, Target `Q_disorder >= 8,000`, `SCORE > 1.63`): Peak-Gradient Softening + Minimax MC-Bin Optimization on `c2v_scaled_deep_n7_l3_v1`
- **Geometry & Mechanism**: Relax the steepest inner-hole shifts in `c2v_scaled_deep_n7_l3_v1` (`dx_0_2 = 41.89 -> 34–38 nm`, `dy_3_15 = -11.25 -> -6 to -9 nm`, widening `w_min` from `48.9 nm` toward `53–57 nm` and relaxing `V_m` from `2.04` toward `2.25–2.55`) while compensating `Q_rad` with `n=1,2` rows (`dy_1_15`, `dy_2_20`) and enforcing minimax survival across both `da = ±0.005/±0.015 nm` MC bins and `dx` non-zero offsets (never sitting on exact `0.0` if shifted).
- **Why it breaks the ceiling**: Recall `p3a` tight cores *dropped* `Q_disorder` to `6,720`, whereas softening core gradients slightly in `nm`/`p5b` raised `Q_disorder` toward `7,313`. Pushing `V_m -> 2.3–2.5` and `w_min -> 55 nm` tests whether gradient-driven `Q_disorder` gains can lift `Q_robust` without losing `Q_ret >= 0.43`.
- **Falsification Test**: If widening `w_min -> 55 nm` and `V_m -> 2.4` on L3 cannot hold `Q_ideal >= 9,500` with `Q_disorder >= 7,800`, L3's 3-hole defect geometry is fundamentally exhausted and effort must pivot fully to Prescription 1 (L4/extended core).
