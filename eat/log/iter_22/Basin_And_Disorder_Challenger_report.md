# Agent Report: Basin_And_Disorder_Challenger (Iteration 22)

# Raw Agent Report — Basin_And_Disorder_Challenger (Iteration 22)

## Hypothesis

1. **H-C22-1 (`cc06 = 1.630428 > nom = 1.627787` Ridge & Immediate `M2` Cliff)**: On `eat/candidate/cavity_design.py` (`synthesized_c2_outer_apod_c2v_n7_l3_v1`, `f7_c2`), the `+0.002641` `SCORE` jump at the negative-detuning / higher-fill corner `cc06` does **not** come from ideal confinement (`Q_ideal` actually drops `-388.2`, `Q_lat` `-783.4`), but from the linear sum of three positive geometry slopes (`dy_2_10 +0.36`, `r0 +0.06`, `dy_3_15 -0.48`, `dy_1_05 +0.36`) boosting `Q_dis` (`+85.8`) and `Q_retention` (`+0.0120`) while dropping `detuning_nm` (`-0.355 nm`). However, chasing that `cc06` vector directly via `r0`/`-a` or positive `dy_2_10` hits the hard lower competing-mode (`M2`, `delta_lambda_nm < 3.0`) cliff almost immediately—before `~+0.0007` nominal `SCORE` gain—unless decoupled by negative `dy_2_10` or inward `dx_0_3`, while smooth/aliased `dVm_rel` approaches `0.20` independently.
2. **H-C22-2 (Two-Component `dVm_rel` Escalation: Manifold Climb + Parity-Locked `.xx5` Spike)**: The `dVm_rel` worst-corner climb (`0.1123` Iter 19 → `0.1564` Iter 20 → `0.1566` Iter 21 Ph1 `OCQ` → `0.1921` Iter 21 Ph2 `f7_c2`) reflects two separable effects: (a) a `+0.0114` smooth-manifold rise (`0.0941 -> 0.1055`) dominated by pushing `dy_1_25` (`9.257 -> 9.741 nm`) and deepening `n=3,4` barriers (`dy_3_05/15/25`, `dy_4_00/10/20`) without applying counteracting `dVm_rel`-reducing shifts (`dx_2_10+`, `dx_0_2+`), compounded by (b) a `+0.0646/+0.0657` amplification specifically on odd half-hundredth offsets `ap015`/`ap035` (`141.295`/`141.315 nm`) that escapes any 5-corner (`±0.05/±0.06 nm`) optimization loop.
3. **H-C22-3 (Basin A Dominance & Structural Tradeoff on `Q_dis > 8,000` / Axial $C^2$)**: Basin B (`d_dafc_c2_synth`, `1.626158`) trails Basin A (`1.627787`) because its lower fill (`r0/a = 0.23663`) + unpolished inner orbits surrender `-992.9 Q_lat` and `-39.7 Q_dis`, masking `+2,845.6 Q_rad` and `-0.350 nm` detuning; yet Basin B already sits within `~0.6 nm` of the `sub-441.55 nm` `M2` wall, giving less remaining corner leverage than Basin A. Meanwhile, escaping `Q_dis ~ 7,825–7,911` past `8,000` via central pocket widening (`wc_pocket_med`) triggers `M2` waveguide collapse (`dl = 0.209 nm`), flank pinching (`WC_FlankBridge`/`WC_Combo`) drops `Q_dis` (`7,296–7,598`), and smooth global `C^2` axial `dx` profiles (`csg_1_p3`, `cont_c2_n0only_1`) surrender discrete `dx_0_2..5` phase cancellation (`Q_rad = 11.7k–27.3k`, `Q_dis = 6,826–7,402`).

## Experiments

Read-only forensic audit conducted strictly without inspecting `eat/eval.py` or `eat/evaluators/**` (`WriteTools: false`):
- **Champion & Parameterization Audit**: `eat/candidate/cavity_design.py` (`synthesized_c2_outer_apod_c2v_n7_l3_v1`, `c2_compact`), `eat/candidates/Synthesis_Auditor_Lander/iter21_common.py` (`make_cc05`..`make_co25`), `Detuning_And_Fill_Coscaler/best_ansatz.py`, `Joint_Core_Barrier_Q_Optimizer/best_ansatz.py`.
- **48-Point Stress & Historical Trajectory Logs**: `Synthesis_Auditor_Lander/audit_48pt_summary_i21.json`, `audit_48pt_summary.json` (Iter 20), `Outer_Cladding_And_Qdis_Explorer/audit_48pt_summary.json`, `Synthesis_Auditor_Lander/probe_history_i21.jsonl` (Stage 1 `s1`/`r1`/`snm1`, Stage 2 `r2`/`snm2`/`c2_base`/`snm3`, Stage 3 `f6`/`f7_c1`/`f7_c2`, and all 48-point + single-axis FD probes `L482–534`), and `OCQ/probe_history.jsonl` (`L243–258`).
- **Cross-Family & Historical Knowledge Synthesis**: `Wide_Core_Disorder_Shield_Explorer/probe_history.jsonl` (`wc_pocket_med`, `WC_FlankBridge`, `WC_Combo`), `Anisotropic_Mirror_And_Grading_Explorer/probe_history.jsonl` (`cont_c2_n0only_1`, `csg_1_p3`, `wc_v2`), `LEARNINGS.md`, `SYNTHESIS.md`, `HYPOTHESES.jsonl`, `EVOLUTION_HISTORY.md`, and raw reports (`iter_19..21`).

## Results

### 1. Why `cc06` (`1.630428`) Beats Nominal (`1.627787`) & Quantified Ridge Ceiling

In `iter21_common.py`, `make_cc06` shifts `(r0 +0.06, a -0.06, dy_1_05 +0.36, dy_2_10 +0.36, dy_3_15 -0.48)`, raising fill fraction `r0/a` (`0.23733 -> 0.23786`, `+0.00053`). Using central finite differences logged around `f7_c2` (`probe_history_i21.jsonl` `L482–534`):

| `cc06` Component | Step (`cc06 - nom`) | Local Slope (`∂SCORE/∂x`) | Linear `ΔSCORE` | Primary Metric Mechanism (`L494–529`) |
|---|---:|---:|---:|---|
| `dy_2_10` | `+0.36 nm` | `+0.002633 / nm` (`1.628305` vs `1.627252`) | **`+0.000948`** | `Q_dis +6.2` (`7,831.5`), `dVm -0.0004`, core gain without red-shift |
| `r0_nm` | `+0.06 nm` | `+0.012690 / nm` (`1.628294` vs `1.627025`) | **`+0.000761`** | `detuning -0.191 nm`, `+r0/a` `+Q_lat`, `Q_dis +3.1`, `dVm -0.0021` |
| `dy_3_15` | `-0.48 nm` | `+0.001317 / nm` (`1.628121` vs `1.627331` for `-dy`) | **`+0.000632`** | `Q_dis +9.1` (`7,834.5`), stronger `|n|=3` mode confinement (`dVm +0.0013`) |
| `dy_1_05` | `+0.36 nm` | `+0.001478 / nm` (`1.627890` vs `1.627299`) | **`+0.000532`** | `Q_dis +28.9` (`7,854.3` at `+0.2`), `dl -0.063 nm`, `dVm +0.0010` |
| `a_nm` | `-0.06 nm` | `+0.000540 / nm` (`1.627799` vs `1.627745` for `-a`) | **`+0.000032`** | `detuning -0.225 nm`, near-zero net `SCORE` (`dVm +0.0008`) |
| **Linear Sum vs. Observed** | — | — | **`+0.002905`** (fwd `+0.002273`) | **Observed `ΔSCORE = +0.002641`** (`1.627787 → 1.630428`) |

- **Physical Tradeoff at `cc06` (`L482` vs `L483`)**: `SCORE` increases despite **`Q_ideal` falling `-388.2`** (`10,418.8 -> 10,030.6`, driven by `-783.4 Q_lat` and `-200.1 Q_rad`) and **`Q_robust` falling `-46.0`** (`4,468.9 -> 4,422.9`) because **`Q_dis` rises `+85.8`** (`7,825.4 -> 7,911.2`, lifting `Q_retention` `0.4289 -> 0.4409`), **`detuning_nm` shrinks `-0.355 nm`** (`2.534 -> 2.179 nm`), and `Gamma_GaN` edges up (`0.8068 -> 0.8072`).
- **Exact Ridge Ceiling (`M2` Cliff vs `dVm_rel`)**:
  - `f7_c2` (`dy_2_10 = 0.04, r0 = 33.53, dy_3_15 = -15.30`) passes `cc06` at `lam0 = 442.179 nm` (`dl = 12.675 nm`). Yet stepping `r0` up by just `+0.01..+0.02 nm` immediately breaks `cc06`: `f6_r3354_g728_dx03_1940_d210_10_cc06` (`L466`, `r0 = 33.54 -> 33.60`, `lam0 = 442.150 nm`) **collapses `dl = 1.293 nm`** (`SCORE = 0.832286`), and `f6_r3355_d210_08_cc06` (`L464`, `r0 = 33.55 -> 33.61`, `lam0 = 442.114 nm`) **collapses `dl = 1.302 nm`** (`SCORE = 0.834757`), even when `dy_2_10` is `0.08–0.10 nm`.
  - Holding `(a = 141.28, r0 = 33.53)` fixed, `f6_dx03_1940_dy315_1530_d210_18_cc06` (`L454`, `dy_2_10 = 0.18 -> 0.54`) still passes cleanly (`cc06 = 1.630102, dl = 12.651 nm`), proving `f7_c2` holds **`~+0.14 nm` of unused `dy_2_10` headroom** (`+0.00037 SCORE`) before `cc06` `M2`. Pushing nominal *directly* along the 5-axis `cc` vector (`+0.015 r0, -0.015 a, +0.09 dy_2_10`) puts the shifted `cc06` test point past the `lam0 ≈ 442.15 nm` `M2` threshold, capping uncompensated `cc`-direction nominal gain at **`~+0.0004 to +0.0007 SCORE` (`~1.6282–1.6285`)**—never `1.6304`—unless `dx_0_3` or `dy_2_10 < 0` compensates `M2`.

### 2. Rising `dVm_rel` Risk (`0.1123 → 0.1564/0.1566 → 0.1921`): Manifold Drift vs. `.xx5` Aliasing Spike

| Champion / Variant | Nom `dVm_rel` | Worst 48/37-pt `dVm_rel` (Tag) | `ap015` / `ap035` (`dVm`, `cm`, `q_dis`) | `am015` / `am035` (`dVm`, `cm`, `q_dis`) |
|---|---:|---|---|---|
| Iter 19 (`shielded_c2v_n7_l3_v2`) | `0.0748` | **`0.1123`** (`37/37`) | — | — |
| Iter 20 (`synthesized_c2v_n7_l3_v1`) | `0.0931` | **`0.1564`** (`48/48`) | — | — |
| Iter 21 Ph1 `OCQ` (`c2_outer_apodized`) | `0.0941` | **`0.1566`** (`am015`/`am035`) | `0.1268`/`0.1264` (`cm=0.379/0.375`, `q_dis=5622/5637`) | `0.1566`/`0.1566` (`cm=0.319`, `q_dis=5487`) |
| **Iter 21 Ph2 `f7_c2` (Basin A)** | **`0.1055`** | **`0.1921`** (`ap035`, `48/48`) | **`0.1914`/`0.1921`** (`cm=0.371/0.368`, `q_dis=5658/5641`) | `0.1671`/`0.1678` (`cm=0.317`, `q_dis=5552`) |
| Basin B `d_dafc_c2_synth` (`a=141.02`) | **`0.0997`** | `0.1059` (`cc06`, half-pt unaudited) | Unaudited in Iter 21 | Unaudited in Iter 21 |

1. **Smooth-Manifold `dVm_rel` Drivers (`OCQ 0.0941 → f7_c2 0.1055`, `+0.0114`)**:
   - **Primary culprit — `dy_1_25` (`9.257 → 9.741 nm`, `+0.483 nm`)**: On `OCQ`, `r1_dy125_p03/+06` (`L10, L12`) jumped `dVm_rel` `0.0941 → 0.0977 → 0.1020` (`+0.0079`); on `f7_c2` (`L520–521`), `dy_1_25 ±0.2` moves `dVm_rel` `0.1077 / 0.1011` (`+0.0165/nm` slope; pulling `dy_1_25` `-0.2 nm` cuts `dVm_rel` **`-0.0044`**).
   - **Secondary climbers**: Deepening `dy_3_15` (`-14.83 → -15.30`, `+0.0058/nm` in `-dy` `L528–529`, `~+0.0028`), `dy_3_05`/`dy_3_25`/`dy_4_*` (`-0.5` to `-0.6 nm` deepening `n=3,4` barriers), `g_amp` (`-6.91 → -7.28`, `~+0.0011`, `L532–533`), `dy_1_15` (`L518–519`, `+0.0120/nm`), and inward `dy_2_10` (`1.36 → 0.04`, `L522–523`, `-0.0015/nm`).
   - **Win-Win `dVm_rel`-Reducing Levers Already Logged**: `dx_2_10 +0.2` (`L534`: `SCORE 1.627787 → 1.628218`, **`dVm 0.1055 → 0.1028 [-0.0027]`**, `Q_robust = 4,500.3`), `dx_0_2 +0.2` (`L512`: `SCORE → 1.628214`, **`dVm → 0.1036 [-0.0019]`**), and lowering `dy_2_20`/`dy_2_30` (`L524–527`, `L14/19`).
2. **Half-Hundredth Aliasing Amplification (`ap015 = 0.1914`, `ap035 = 0.1921`, only `0.0079` below `0.20`)**:
   - On `f7_c2`, all `0.01 nm`-grid pitches (`ap/am010, 020, 030`) keep `dVm in [0.1050, 0.1060]`, `cm = 0.1930`, and `q_dis ≈ 7,825`, whereas **every `.xx5` pitch** crashes `q_dis` (`5,552–6,179`) and doubles `cm` (`0.278–0.435`).
   - Comparing `OCQ → f7_c2` proves why `ap015/035` surged `+0.0646/+0.0657` while `am015/035` only crept `+0.0105/+0.0112`: shifting inner core/barrier coordinates (`dy_1_25 +0.483`, `dy_3_05..25 -0.47..-0.60`, `dy_2_10 -1.32`) made modal volume `Vm` **specifically hypersensitive** to the `141.295 / 141.315 nm` (`ap015/ap035`) disorder realization. Thus any Phase 2 search optimizing only on `nom + cc/co05/06` (`0.01/0.02`-grid) risks breaching `0.20` invisibly at `ap015/ap035`.

### 3. Basin A vs. Basin B (`d_dafc_c2_synth`) & `Q_dis > 8,000` / Axial-$C^2$ Escape Assessment

| Candidate / Family | `SCORE` | `Q_ideal` (`Q_rad` / `Q_lat`) | `Q_robust` (`Q_ret`) | `Q_dis` | `Vm` / `dVm` | `dl` (`nm`) | `lam0` (`w_min`) | Bottleneck |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Basin A `f7_c2`** (`L482`) | **`1.627787`** | `10,418.8` (`32,642` / **`15,304`**) | **`4,468.9`** (`0.4289`) | **`7,825.4`** | `2.082` / `0.1055` | `12.732` | `442.534` (`49.88`) | `ap035 dVm = 0.1921`; `cc06 M2` |
| **Basin B `d_dafc_c2_synth`** (`L242`) | `1.626158` | `10,198.1` (**`35,487`** / `14,311`) | `4,415.0` (`0.4329`) | `7,785.6` | `2.096` / **`0.0997`** | `12.602` | **`442.184`** (`48.85`) | `-993 Q_lat`, `-40 Q_dis`; near `441.55` `M2` wall |
| `wc_pocket_med` (`Wide_Core` `L5`) | `0.380659` | `3,807.3` (`27,394` / `4,422`) | — | **`8,462.8`** | `2.316` / `0.0751` | **`0.209`** | — | Pocket acts as leaky multi-mode guide |
| `br_flank_a0.80` (`L43`) | `0.867838` | `12,851.8` (`27,020` / **`24,510`**) | `4,654.0` (`0.3621`) | `7,296.2` | `1.982` / `0.0449` | **`1.519`** | `441.839` (`50.89`) | Flank pinch kills `Q_dis` & `dl` |
| `WC_Combo c_dx1m3_fl05` (`L44`) | `1.585652` | `12,489.4` (`29,231` / `21,806`) | `4,667.9` (`0.3737`) | `7,453.7` | `2.007` / `0.0692` | `10.707` | `442.141` (`50.89`) | `dx_1_05=-3` + tight flanks hurt `Q_dis`/`Q_ret` |
| `cont_c2_n0only_1` (`AMGE` `L40`) | `1.485272` | `8,107.8` (`11,707` / `26,372`) | — | `6,826.4` | — / `0.0488` | `11.447` | — | Smooth `n=0` loses `Q_rad` phase tuning |
| `csg_1_p3` (`AMGE` `L95`) | `1.556626` | `9,217.0` (`27,286` / `13,919`) | — | `7,401.9` | — / `0.0543` | `10.415` | — | Best continuous `n=0`, still `-423 Q_dis` |

- **Basin A vs. Basin B (`d_dafc_c2_synth`)**: Basin B yields `+2,845.6 Q_rad`, `-0.350 nm` lower detuning (`cc06` down to `~441.83 nm`), and `-0.0058` lower nominal `dVm_rel` (`0.0997`), plus remains completely unpolished beyond transplant. However, its `r0/a = 0.23663` sacrifices `-992.9 Q_lat` and `-39.7 Q_dis`, its `cc06` corner lift is already half exhausted (`+0.001465` vs Basin A's `+0.002641`), and `H-E7-sub441p5nm-m2-wall-at-n790` proves a hard `M2` wall near `lam0 ~ 441.55 nm` at `N=790` (`a <= 140.88`). Basin A remains structurally superior if `dVm_rel` is buffered.
- **`Q_dis` Ceiling (`~7,825–7,911`) & Axial $C^2$**: Breaking `Q_dis > 8,000` via wide pockets (`wc_pocket_med`, `BC2v`) collapses `Q_lat` and `dl`, while flank compression (`WC_FlankBridge`/`WC_Combo`) rescues `Q_lat` (`20k–24.5k`) and `dVm` (`0.045–0.069`) only by driving high-$|E|^2$ into `n=1` sidewalls (`Q_dis -> 7,296–7,598`) and triggering harmonic retention dilution. Replacing the non-monotonic `dx_0_2..5` phase array with continuous `n=0` $C^2$ apodization (`csg_1_p3`, `cont_c2_n0only_1`) loses both `Q_rad` and `Q_dis`, and nonzero `|n|=5..7` `dx` apodization triggers severe `Q_dis` drops (`5,580–6,487`). Realistic `Q_dis` ceiling-lifting *inside* the high-`SCORE` basin (`7,825 -> 7,870–7,930`, as already hit at `cc06 = 7,911.2`) comes from **selective `(0,±1)` core expansion (`dy_1_05`, `dy_2_00`) balanced by stronger `n=3,4` barriers**, not pocket waveguides or global axial $C^2$ replacement.

## Falsified Assumptions

1. **FALSIFIED — "`cc06 = 1.630428` Demonstrates Unclipped +0.00264 Nominal Headroom Along the `(r0, -a, dy_1_05, dy_2_10, -dy_3_15)` Direction."**: Stepping `r0` up just `+0.01..+0.02 nm` (`33.54..33.55`) fails `cc06` `M2` (`dl = 1.29–1.30 nm` at `lam0 = 442.11–442.15`, `L464/L466`), capping pure `cc`-direction nominal progress near `~+0.0004–0.0007` unless `dy_2_10` or `dx_0_3` compensates `M2`.
2. **FALSIFIED — "5-Corner (`nom, cc05, co05, cc06, co06`) Guarding Guarantees Safe `dVm_rel` Across the 48-Point Audit."**: Every `0.01/0.02`-grid corner of `f7_c2` sits in `[0.0959, 0.1104]`, yet `ap015` (`0.1914`) and `ap035` (`0.1921`) surged `+0.065` above `OCQ` (`0.1268/0.1264`)—to within `0.0079` of the `0.20` kill gate.
3. **FALSIFIED — "Replacing Discrete Axial `dx_0_2..7` With Compact $C^2$ Axial Apodization or Adding Smooth `dx` Apodization on `|n|=5..7` Breaks `Q_dis > 8,000`."**: Continuous `n=0` $C^2$ (`csg_1_p3`, `cont_c2_n0only_1`) stays at `Q_dis = 6,826–7,402` and `SCORE <= 1.557`, while `|n|=1..7` nonzero `dx` shifts (`ap_g58_dx_p10`, `r3_dx115..315_p06`) consistently collapse `Q_dis` (`5,580–6,487`).

## Next Steps

Three ranked, falsifiable Phase 2 prescriptions for `Synthesis_Auditor_Lander`, ordered by expected `SCORE` gain over `cavity_design.py` (`1.627787`):

1. **Rank #1 (Expected `ΔSCORE`: `+0.0008 to +0.0015`, Target `nom >= 1.6286–1.6293`, `max dVm_rel <= 0.175`) — `dVm_rel`-Buffered Basin A Ridge Climb (`dx_2_10+`, `dx_0_2+`, `dy_2_10` Corridor Push + Partial `dy_1_25` Relief Under `ap015/ap035` Guard)**:
   - **Action**: Start from `f7_c2` and exploit the two verified win-win axes that simultaneously boost `SCORE` and cut `dVm_rel` (`dx_2_10: 3.70044 -> 3.90..4.10`, `L534` `+0.000431, dVm -0.0027`; `dx_0_2: 43.72 -> 43.88..44.00`, `L512` `+0.000427, dVm -0.0019`), add the remaining `+0.10–0.14 nm` `dy_2_10` corner headroom (`0.04 -> 0.14..0.18`, `L454/522`), and pull `dy_1_25` back moderately (`9.74079 -> 9.45–9.58`, `L521` `-0.0044` smooth `dVm`) to crush `ap015`/`ap035`. Run bounded Nelder-Mead over `{dx_0_2, dx_0_3, dx_2_10, dy_1_05, dy_1_25, dy_2_00, dy_2_10, dy_3_15, dy_4_00, g_amp}` with **7-point guarding** (`nom, cc06, co06, cc05, co05, ap015, ap035`) enforcing `max(dVm_rel) <= 0.175` and `dl >= 11.8 nm`.
   - **Kill Criterion**: Abort/clamp `dy_1_25 <= 9.40` or `dy_3_15 >= -15.05` if after 30 guarded evals `max(dVm_rel across nom, corners, ap015, ap035) > 0.175` OR `SCORE < 1.6284`.

2. **Rank #2 (Expected `ΔSCORE`: `+0.0006 to +0.0014` above `1.6278`, or `>= 1.6282` Low-Detuning Dual-Basin Champion) — Audit & Optimize Basin B (`d_dafc_c2_synth`) + `dx_0_3` Cross-Basin `M2` Transfer**:
   - **Action**: (a) Immediately audit 48-pt `ap015/ap035/am015/am035/cc025` on `d_dafc_c2_synth` (`1.626158`, `a=141.02, r0=33.37, dVm=0.0997, Q_rad=35,487`). (b) Run 10D 7-point-guarded (`5-corner + ap015/ap035`) Nelder-Mead over `{dx_0_2, dx_0_3, dx_2_10, dy_1_05, dy_1_15, dy_1_25, dy_2_10, dy_3_15, dy_4_00, g_amp, g_sn}`, testing gentle upward fill re-centering (`r0: 33.37 -> 33.40..33.43`, `a: 141.02 -> 141.06..141.10`) to recover `Q_lat >= 15,100` and `Q_dis >= 7,820` while keeping `lam0 in [442.20, 442.35]` above the `441.55 nm` `M2` wall. (c) If Basin A stalls near `M2`, test porting inward `dx_0_3` (`19.38 -> 18.4..18.8`) + `(+0.02 r0, -0.02 a)` onto Rank #1.
   - **Kill Criterion**: Kill standalone Basin B promotion if 45 guarded evals stall `< 1.6276` OR exceed `max(dVm_rel) > 0.180`; retain Basin A and port only `M2`-opening `(dx_0_2, dx_0_3)` adjustments.

3. **Rank #3 (Expected `ΔSCORE`: `+0.0002 to +0.0009` incremental `Q_dis` gain) — Constrained Inner-Pocket + Outer-Barrier Co-Expansion (`dy_1_05, dy_2_00` vs `dy_3..4, g_amp`)**:
   - **Action**: Test paired `(dy_1_05 +0.2..+0.4, dy_2_00 +0.2..+0.4)` pocket widening compensated by `M2`-safe `dy_2_10` (`-0.10..-0.25`), deepened `n=3,4` barriers (`dy_3_15 -0.3..-0.5, dy_4_00/10 -0.2..-0.4, g_amp -0.2`), and optional `dx_0_8` (`0.2..0.4` bracketed across `±0.15 nm`) on top of Rank #1 to chase `Q_dis >= 7,860–7,920` without flank pinching (`dx_1_05 <= -1.5`, `dy_1_25 < 9.0` strictly forbidden; `|n|=1..7` `dx` apodization and global `n=0` $C^2$ replacement strictly skipped).
   - **Kill Criterion**: Kill within 20 probes if `Q_ideal < 10,300`, `cc06 dl < 11.5 nm`, `ap035 dVm_rel > 0.175`, or net `ΔSCORE < +0.0002` over Rank #1.
