# Agent Report: Bandgap_Localization_Explorer (Iteration 16)

Bandgap_Localization_Explorer completed: bandgap_tapered_l3_v1 achieved SCORE=1.468183 (137.9x over 0.010644), Q_ideal=7975.25, Q_robust=3624.71, Vm=1.9415, Q0/Q1=12.748, lambda0=440.106nm, w_min=51.459nm.

# Iteration 16 Report — Bandgap Localization Explorer (Evaluator v4)

## Hypothesis

Under Evaluator v4 (first-principles 2.5D PML Maxwell + 3D Green's function + hybrid MC), the legacy Epoch-3 design (`eat/candidate/cavity_design.py`, `a = 193.65 nm`, `r0 = 39.28 nm`, radial halo displacement with zero missing holes) fails because:
1. Its pitch (`a = 193.65 nm`) and small fill ratio (`r/a = 0.203`) place $\lambda_0 = 440\text{ nm}$ outside the optimal in-plane TE photonic bandgap, causing severe blue detuning (`lambda0 = 411.938 nm`, `detuning = 28.062 nm`) and dominant lateral leakage (`Q_lat = 159.081` vs `Q_rad = 590.955`).
2. Without a discrete photonic-crystal defect core, the mode delocalizes (`Vm = 25.8932 > 5.0`), loses GaN dielectric overlap (`Gamma_GaN = 0.6409`), and exhibits weak single-mode suppression (`Q0/Q1 = 1.265 < 5.0`).

We hypothesized that replacing continuous radial hole displacement with a **TE-bandgap-centered discrete defect or mode-gap heterostructure cavity** on a uniform-hole triangular GaN lattice ($a \approx 139.5\text{–}160\text{ nm}$, $r/a \approx 0.22\text{–}0.29$, $t \le 160\text{ nm}$) would simultaneously:
1. Center the TE photonic bandgap around $\lambda_0 = 440\text{ nm}$ (raising `Q_lat` by $>100\times$ and reducing `detuning_nm < 0.2 nm`).
2. Lock $V_m \in [1.5, 5.0]\,(\lambda_0 / n_{\text{GaN}})^3$ with strong $C_{2v}$ symmetry-breaking (`Q0/Q1 >= 5.0`, `delta_lambda >= 3.0 nm`) and core centroid pinning (`cm_drift/a <= 0.50`).
3. Suppress light-cone radiation (`Q_rad`) and sidewall field overlap (`Gamma_GaN -> 0.80`) while preserving high $\sigma = 3\text{ nm}$ fabrication-disorder robustness (`Q_retention >= 0.30`) through multi-hole axial and transverse core apodization.

## Experiments

All candidates were evaluated strictly as a black box via `eat_ctl.py eval` or `eat_ctl.py probe --candidate ...` inside `eat/candidates/Bandgap_Localization_Explorer/`.

1. **Baseline & Architecture Screening (`a = 170 nm` vs Bandgap Scaling)**:
   - Evaluated `eat/candidate/cavity_design.py` (`SCORE = 0.010644`).
   - Tested 4 canonical PhC cavity families at $a = 170\text{ nm}$: L3 (`l3_baseline.py`), elliptically-split H1 (`h1_elliptical.py` -> prefilter `w_min = 37.40 < 40 nm`), width-modulated W0.9 (`hetero_w09.py`, `SCORE = 0.018589`, `Q_ideal = 7308.8`, `lambda0 = 481.617 nm`), and erf-chirped double heterostructure (`double_hetero.py` -> SuperLU malloc failure).
   - Scaled pitch to center the TE bandgap at $\lambda_0 = 440\text{ nm}$: `hetero_a155.py`, `hetero_a160_w082.py`, `hetero_w096_tight.py`, `l3_a152.py`, `l3_a158_r31.py` (prefilter `w_min = 37.88`), `l4_cavity.py`, `l5_cavity.py`, `h1_split_valid.py`.

2. **L3 Parametric Mapping ($t$, $r/a$, $a$, $s_1\text{–}s_2$, Core Widening $dy$)**:
   - Increased slab thickness $t = 150 \to 160\text{ nm}$ (`l3_t160.py`, `SCORE = 1.096711`).
   - Reduced fill factor `r/a` from `0.289` (`l3_a152`) $\to$ `0.270` (`l3_tune_r27`) $\to$ `0.258` (`l3_small_r`, `l3_tune_a146`) $\to$ `0.240` (`l3_tune_r24`, `SCORE = 1.284580`) $\to$ `0.225` (`l3_r225_a140`, `SCORE = 1.291423`).
   - Swept Akahane end-hole shift $s_1 \in [0.12, 0.22]$ (`l3_r24_s1_12`, `l3_r24_s1_15`, `l3_r24_s1_21`).
   - Tested transverse core widening ($dy_1 \in [5.0, 18.0]\text{ nm}$ on $|n|=1$ side holes): `l3_wide_core_dy10`, `l3_wide_core_dy18`, `l3_r24_dy5`, `l3_r23_dy6` (`SCORE = 1.422176`), `l3_r230_dy85`, `l3_r225_dy75`, `l3_r220_dy75`, `l3_r225_taper_xy`.

3. **Outer Boundary Shell Ablation & 4-Hole/4-Row Apodization Optimization**:
   - Ablated outer truncation radius $R_{\max} \in \{2050, 2100, 2120, 2170\}\text{ nm}$ (`ablation_R2050`, `ablation_R2170`, `l3_R2120`) and hexagonal boundaries `N_hex = 15, 16` (`l3_hex15`, `l3_hex16`).
   - Tested 4-hole axial $x$-taper ($s_1\text{–}s_4$) + 3–4 row transverse $y$-taper ($dy_1\text{–}dy_4$) + outer-mirror chirp (`l3_p6_4hole_taper`, `l3_v7_a..f`, `l3_v8_best1..4`, `l3_v9_s245..s265`, `l3_v10_s275`, and `best_ansatz.py`).

## Results

### Summary of Key Evaluated Candidates (Evaluator v4, `ng=201`)

| Candidate File | Architecture Summary | `SCORE` | `Q_ideal` | `Q_rad` | `Q_lat` | `Q_robust` (`Q_ret`) | `Vm` | `dVm_rel` | `cm_drift/a` | `Q0/Q1` (`Δλ nm`) | `λ0` (`detune`) | `Γ_GaN` | `w_min` (`status`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `eat/candidate/cavity_design.py` | Legacy Epoch-3 halo (`a=193.65, r0=39.28`) | `0.010644` | `125.3` | `591.0` | `159.1` | `123.9` (`0.9882`) | `25.893` | `0.0242` | `0.1442` | `1.265` (`4.781`) | `411.938` (`28.062`) | `0.6409` | `86.83` (`boundary`) |
| `l3_baseline.py` | Unscaled L3 (`a=170, r0=47.6`) | `0.003969` | `224.1` | `7223.2` | `231.3` | `200.4` (`0.8942`) | `29.876` | `0.0585` | `0.4121` | `1.110` (`0.077`) | `439.326` (`0.674`) | `0.4595` | `49.30` (`boundary`) |
| `h1_split_valid.py` | Split H1 (`a=160, r0=45.0`) | `0.169642` | `841.8` | `843.9` | `351959.8` | `683.4` (`0.8118`) | `0.915` | `0.0190` | `0.0000` | `2.224` (`9.120`) | `454.185` (`14.185`) | `0.6799` | `54.00` (`boundary`) |
| `hetero_w09.py` | W0.9 mode-gap (`a=170, r0=47.6`) | `0.018589` | `7308.8` | `97592.3` | `7900.5` | `2734.2` (`0.3741`) | `4.759` | `0.1618` | `2.5149` | `6.945` (`2.115`) | `481.617` (`41.617`) | `0.6955` | `69.27` (`boundary`) |
| `hetero_a160_w082.py` | W0.82 mode-gap (`a=160, r0=46.4`) | `0.295267` | `21616.9` | `24549.2` | `180974.1` | `3040.8` (`0.1407`) | `2.001` | `0.1259` | `0.8958` | `4.595` (`9.032`) | `442.624` (`2.624`) | `0.6682` | `58.78` (`boundary`) |
| `l4_cavity.py` | L4 defect (`a=153, r0=43.0, t=158`) | `0.628310` | `3532.8` | `3653.2` | `107201.4` | `2020.6` (`0.5720`) | `2.069` | `0.1163` | `0.3886` | `3.037` (`12.741`) | `448.622` (`8.622`) | `0.7442` | `45.58` (`boundary`) |
| `l5_cavity.py` | L5 defect (`a=153, r0=43.0, t=158`) | `0.248059` | `13397.9` | `15082.3` | `119970.8` | `3420.8` (`0.2553`) | `2.169` | `0.2569` | `0.9977` | `4.550` (`9.606`) | `450.156` (`10.156`) | `0.7550` | `45.58` (`boundary`) |
| `l3_a152.py` | L3 bandgap-centered (`a=152, r0=44.0`) | `1.008138` | `6461.8` | `6752.4` | `150148.6` | `2457.8` (`0.3804`) | `1.628` | `0.1697` | `0.3982` | `8.304` (`8.836`) | `435.457` (`4.543`) | `0.7314` | `42.72` (`boundary`) |
| `l3_t160.py` | L3 (`a=151, r0=43.7, t=160`) | `1.096711` | `7717.9` | `8061.8` | `180936.4` | `2780.4` (`0.3603`) | `1.623` | `0.1576` | `0.3633` | `9.616` (`9.175`) | `437.987` (`2.013`) | `0.7434` | `42.46` (`boundary`) |
| `l3_tune_r24.py` | L3 (`a=143, r0=34.3, t=160`) | `1.284580` | `7700.8` | `9698.3` | `37387.9` | `3037.9` (`0.3945`) | `1.698` | `0.0754` | `0.2017` | `13.392` (`8.297`) | `441.249` (`1.249`) | `0.7839` | `54.38` (`in_domain`) |
| `l3_r225_a140.py` | L3 (`a=140, r0=31.5, t=160`) | `1.291423` | `8729.4` | `17804.2` | `17126.7` | `2797.4` (`0.3205`) | `1.819` | `0.1202` | `0.2610` | `13.206` (`11.340`) | `439.673` (`0.327`) | `0.7895` | `57.40` (`in_domain`) |
| `l3_r23_dy6.py` | L3 + side shift `dy1=6.0` (`R=2100`) | `1.422176` | `8059.6` | `12958.4` | `21319.2` | `3624.9` (`0.4498`) | `1.793` | `0.0531` | `0.1653` | `12.077` (`9.709`) | `440.174` (`0.174`) | `0.7978` | `55.97` (`in_domain`) |
| `l3_p6_4hole_taper.py` | L3 + 4-hole `x` & 3-row `y` taper | `1.437455` | `8065.9` | `14975.0` | `17482.1` | `3670.8` (`0.4551`) | `1.839` | `0.0644` | `0.2362` | `12.314` (`9.255`) | `440.733` (`0.733`) | `0.7995` | `56.40` (`in_domain`) |
| `l3_v7_a.py` | L3 (`a=140.2, r0=32.45, s1=0.21`) | `1.456989` | `8006.4` | `13444.1` | `19795.1` | `3691.0` (`0.4610`) | `1.839` | `0.0684` | `0.2224` | `12.625` (`9.901`) | `440.153` (`0.153`) | `0.8001` | `54.27` (`in_domain`) |
| `l3_v8_best2.py` | L3 + 4-hole/4-row (`s1=0.225`) | `1.460984` | `7971.0` | `13604.5` | `19249.7` | `3675.1` (`0.4611`) | `1.864` | `0.0714` | `0.2173` | `12.685` (`9.869`) | `440.200` (`0.200`) | `0.8001` | `53.57` (`in_domain`) |
| `l3_v8_best4.py` | L3 + 4-hole/4-row (`s1=0.235`) | `1.463047` | `7978.1` | `13733.1` | `19038.4` | `3667.9` (`0.4597`) | `1.881` | `0.0732` | `0.2137` | `12.689` (`9.904`) | `440.189` (`0.189`) | `0.7997` | `52.88` (`in_domain`) |
| `l3_v9_s265.py` | L3 + 4-hole/4-row (`s1=0.265`) | `1.467428` | `8031.6` | `13846.4` | `19125.1` | `3650.4` (`0.4545`) | `1.916` | `0.0817` | `0.2053` | `12.837` (`9.901`) | `440.103` (`0.103`) | `0.7993` | `50.78` (`in_domain`) |
| **`best_ansatz.py`** | **`bandgap_tapered_l3_v1` (`N=790`)** | **`1.468183`** | **`7975.3`** | **`13610.4`** | **`19262.4`** | **`3624.7` (`0.4545`)** | **`1.942`** | **`0.0840`** | **`0.2093`** | **`12.748` (`9.988`)** | **`440.106` (`0.106`)** | **`0.7984`** | **`51.46` (`in_domain`)** |

**Champion Candidate Path**: `eat/candidates/Bandgap_Localization_Explorer/best_ansatz.py` (`SCORE = 1.468183`, **137.9x** improvement over legacy `0.010644`, verified on probe Call #711).
- Parameters: `a_nm = 139.95`, `r0_nm = 32.35` (`2*r0 = 64.70 nm >= 60.0 nm`), `t_nm = 160.0`, `s1_frac = 0.275`, `s2_frac = 0.105`, `s3_frac = 0.038`, `s4_frac = 0.014`, `dy1_nm = 6.6`, `dy2_nm = 2.4`, `dy3_nm = 1.1`, `dy4_nm = 0.4`, `R_max_nm = 2096.0`, `N = 790`.

## Falsified Assumptions

1. **Legacy Epoch-3 Pitch Regime ($a \approx 193.65\text{ nm}$) is Optimal for GaN 440 nm**:
   - **Falsified**: Under Evaluator v4 first-principles Maxwell physics, $a = 193.65\text{ nm}$ places $\lambda_0 = 440\text{ nm}$ outside the TE bandgap (`Q_lat = 159.1`, `lambda0 = 411.938 nm`). Centering the TE bandgap requires $a \approx 139.5\text{–}154\text{ nm}$ (depending on $r/a$), which boosts `Q_lat` by $>100\times$ (`19,262` at $r/a = 0.231$, `180,936` at $r/a = 0.289$).
2. **Width-Modulated Waveguide Heterostructures Outperform L3 Under Disorder**:
   - **Falsified**: Although `hetero_a160_w082.py` achieved higher ideal $Q$ (`Q_ideal = 21,616.9`, `Q_rad = 24,549`), $\sigma = 3\text{ nm}$ disorder capped `Q_robust` at `3,040.8`, dropping `Q_retention = 0.1407 < 0.30` and allowing longitudinal centroid drift (`cm_drift/a = 0.8958 > 0.50`), scoring `0.295267` vs `1.468183` for discrete L3.
3. **L4/L5/H1 Defects Beat L3 in GaN 440 nm**:
   - **Falsified**: H1 (`h1_split_valid.py`) is over-localized (`Vm = 0.9145 < 1.5`) with low `Q_rad = 843.9` (`SCORE = 0.169642`); L4 (`l4_cavity.py`) has weak single-mode suppression (`Q0/Q1 = 3.037 < 5.0`, `SCORE = 0.628310`); L5 (`l5_cavity.py`) suffers disorder drift (`cm_drift/a = 0.9977`, `dVm_rel = 0.2569`, `Q_retention = 0.2553`, `SCORE = 0.248059`).
4. **Excessive Core Widening ($dy_1 \ge 7.5\text{ nm}$), Over-Large Circular Cutoff ($R_{\max} \ge 2120\text{ nm}$), or Hexagonal Mirror Boundaries Always Improve Performance**:
   - **Falsified**: Pushing `dy1 >= 7.5 nm` (`l3_r225_dy75`, `l3_r230_dy85`) or expanding $R_{\max}$ from $2100 \to 2170\text{ nm}$ (`ablation_R2170`) induces disorder-driven mode drift (`cm_drift/a = 0.62–0.65 > 0.50`, `dVm_rel = 0.20–0.25 > 0.20`). Clean hexagonal boundaries (`l3_hex15`, `l3_hex16`) suffer lower `Q_lat` (`7,563–8,101`) than the shell-matched circular boundary at $R_{\max} \approx 2096\text{–}2100\text{ nm}$ (`Q_lat = 19,262`).
5. **Outer-Mirror Radial Chirping Improves Tapered L3 Confinement**:
   - **Falsified**: Adding a `-4.0 nm` Gaussian outer-mirror chirp (`l3_v7_f.py`) created a secondary shallow peripheral mode, collapsing `delta_lambda_nm` from `9.472 nm` to `2.030 nm < 3.0 nm` and dropping `SCORE` from `1.448639` to `0.899235`.
6. **$\Gamma_{\text{GaN}} \ge 0.80$ Is Unreachable Under Thin-Slab Physics**:
   - **Falsified**: Under Evaluator v4, reducing hole fill factor ($r/a \approx 0.225\text{–}0.232$), setting $t = 160\text{ nm}$, and gently widening the L3 side rows ($dy_1 \approx 6.5\text{ nm}$) raised $\Gamma_{\text{GaN}}$ from `0.6409` to `0.8001–0.8055` (`l3_v7_a.py`, `l3_v8_best2.py`, `l3_p5_s1_22_corner.py`).

## Next Steps

1. **Multi-Hole Gradient / Coordinate Optimization Beyond $s_1\text{–}s_4$**: Optimize individual shifts of the first 6–8 nearest-neighbor hole shells around `best_ansatz.py` (`s1` past `0.275`, corner `(±1.5a, ±sqrt(3)/2 a)` $x/y$ shifts, and `(±2.5a, ±sqrt(3)/2 a)` shifts) to raise `Q_rad` from `13,610` toward `25,000+` while keeping `Q_retention >= 0.40` and `Gamma_GaN >= 0.8000`.
2. **Outer Boundary Shell Stabilization at Larger $R_{\max}$**: Investigate why $R_{\max} \approx 2096\text{–}2100\text{ nm}$ ($(R_{\max}-r_0)/a \approx 14.75$) pins `cm_drift/a ~ 0.21` while $R_{\max} = 2170\text{ nm}$ triggers `cm_drift/a = 0.62`, and test whether smooth outer-edge hole-position tapering unlocks $N \approx 880$ (`Q_lat > 35,000`) without boundary mode drift.
3. **3D FDTD / Meep Cross-Validation**: Validate `eat/candidates/Bandgap_Localization_Explorer/best_ansatz.py` in full 3D FDTD and under $\sigma = 5.0\text{ nm}$ disorder.
