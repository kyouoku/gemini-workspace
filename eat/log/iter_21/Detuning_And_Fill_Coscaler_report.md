# Agent Report: Detuning_And_Fill_Coscaler (Iteration 21)

coscaled_c2v_n7_l3_v1 reached SCORE=1.622970 (a=141.02, r0=33.37, lambda0=442.228nm, Q_rad=34887.0, Q_ideal=10413.8, Q_robust=4447.7, 25/25 PASS).

# Raw Agent Report — Detuning_And_Fill_Coscaler (EAT Iteration 21)

## Hypothesis

In Iteration 20, `synthesized_c2v_n7_l3_v1` ([`eat/candidate/cavity_design.py`](../../candidate/cavity_design.py), `SCORE = 1.622585`) operated at high lattice pitch (`a_nm = 141.28 nm`) and high air-fill (`r0_nm = 33.53 nm`, `r0/a = 0.23733`), leaving `+2.741 nm` red detuning (`lambda0 = 442.741 nm` vs `440.0 nm`) and depressed vertical radiative Q (`Q_rad = 32,867.9` vs `37,637.9` at Iteration 18's `r0/a = 0.23350`), while naive downward `a_nm` scaling at fixed `r0/a` collided immediately with the lower `M2` mode crossing.

We hypothesized that:
1. **Diagonal `(a_nm, r0/a)` Co-Scaling Corridor**: Lowering `a_nm` blue-shifts `lambda0` away from the upper `M1` cladding mode (`~443.5 nm`) toward `440.0 nm`, while simultaneously lowering `r0/a` (`0.23733 -> 0.2355–0.2367`) raises `Q_rad`, widens the `M2` separation, and red-shifts `lambda0` slightly—creating a diagonal single-mode corridor in `(a_nm, r0/a)` space that avoids both `M2` and `M1`.
2. **Core & Barrier Re-Balancing to Recover `Q_lat` Without Collapsing `Q_dis`**: Lowering `r0/a` narrows the photonic bandgap and depresses `Q_lat` (`14.5k -> 11.5k–13.0k`), depressing net `SCORE` unless inner-taper (`dx_0_2`, `dx_2_10`), corridor-decoupling (`dy_2_10` moved inward from `2.02` to `0.45–0.90 nm`), and barrier (`dy_3_05`, `dy_3_15`, `dy_4_00`, `dy_5_05`) orbits are jointly re-balanced inside a corner-guarded (`nom + cc05 + co05`, plus `cc06 + co06`) loop—and without over-compressing all `dy_1..2` inner rows simultaneously, which shrinks `V_m` and drops `Q_dis`.
3. **Analytical Shell-Gap Re-Centering**: Whenever `(a_nm, r0_nm)` changes, centering `R_max_nm` midway between the 790th and 791st unperturbed hole outer edges keeps `N = 790` strictly invariant across `±0.06 nm` pitch/radius tolerances.

---

## Experiments

All experiments (`276` logged Evaluator v4 `ng = 201` black-box probes in [`eat/candidates/Detuning_And_Fill_Coscaler/probe_history.jsonl`](../../candidates/Detuning_And_Fill_Coscaler/probe_history.jsonl)) were executed strictly inside `eat/candidates/Detuning_And_Fill_Coscaler/` without reading or modifying `eat/eval.py`, `eat/evaluators/**`, or `eat/candidate/cavity_design.py`:

1. **Controlled Fixed-Fill vs. Co-Scaled `(a_nm, r0/a)` Sweeps (`exp1_coscale_grid.py`, `exp1b_diagonal_corridor.py`, `exp4_anchors_and_m2_decouple.py`)**:
   - Probed fixed-fill `r0/a = 0.23733` across `a_nm in [141.28, 140.00] nm` (`7` points), then mapped the diagonal single-mode corridor across `a_nm in [141.10, 140.20] nm` and `r0/a in [0.2332, 0.2368]` with automatic `N = 790` shell-gap re-centering and `±0.06 nm` invariance verification, plus proportional displacement scaling (`diag_a14080_r3322_sc`) and baseline `cc05`/`co05` corner checks.
2. **Orbit Sensitivity & Coupled Core/Barrier Re-Balancing (`exp2_rebalance_screen.py`, `exp3_coupled_rebalance_and_opt.py`, `exp5_three_regimes_polish.py`, `exp5b_fix_cc05.py`, `exp5c_quick_check.py`)**:
   - Measured 14 single-orbit sensitivities around `(a = 140.80, r0 = 33.22)` (`fill = 0.23594`), tested 4 coupled core+barrier combinations (`c1_core_in`..`c4_qdis_bal`), and evaluated `dy_2_10` inward decoupling (`0.00–1.70 nm`) and `dy_3_15` bounding across `a = 140.80, 141.00, 141.12 nm`.
3. **Corner-Guarded Multi-Stage Optimization & `±0.06 nm` Corner Buffering (`exp6_corner_guarded_nm.py`, `exp7_smart_coscale_opt.py`, `exp8_stage3_screen.py`, `exp9_sub2nm_and_final_synth.py`, `exp10_cc06_buffer.py`, `exp11_center_ridge.py`, `exp11b_polish_buf5.py`)**:
   - Ran corner-guarded Nelder-Mead (`nom + cc05 + co05` checked per step) at clean even-hundredth `a_nm = 140.96 nm` (`nm1_02` -> `nm2_14`), screened 9 untouched barrier/taper orbits around `nm2_14` (`p8_dy305_m60`), mapped sub-2.0 nm detuning candidates (`sub2_a14088_r3330`, `sub2_a14080_r3324`), buffered `cc06` (`buf1..buf5`), and polished `dy_3_05 = -6.30 nm` (`p5_d305_m630`).
4. **Winner Export & 25-Point Comprehensive Audit (`exp12_export_and_audit.py`)**:
   - Exported [`eat/candidates/Detuning_And_Fill_Coscaler/best_ansatz.py`](../../candidates/Detuning_And_Fill_Coscaler/best_ansatz.py) (`coscaled_c2v_n7_l3_v1`), verified standalone determinism / $C_{2v}$ symmetry / official `eat_ctl.py probe` (`Call #5559`), and ran a 25-point stress audit (`nom`, `cc05/co05`, `cc06/co06`, `r0 ± 0.05/±0.03`, `a ± 0.05/±0.02/±0.01/±0.005`, and 8 single-orbit perturbations).

---

## Results

### 1. Official Co-Scaled Winner: `coscaled_c2v_n7_l3_v1` ([`eat/candidates/Detuning_And_Fill_Coscaler/best_ansatz.py`](../../candidates/Detuning_And_Fill_Coscaler/best_ansatz.py), `Call #5559`)

| Metric | Iter 20 Champion (`synthesized_c2v_n7_l3_v1`) | Iter 21 Sub-2.0 nm Benchmark (`sub2_a14088_r3330`) | Iter 21 Winner (`coscaled_c2v_n7_l3_v1`, `p5_d305_m630`) | Delta vs. Iter 20 |
| :--- | :---: | :---: | :---: | :--- |
| **`SCORE` (Nominal)** | `1.622585` | `1.621881` | **`1.622970`** | **`+0.000385`** |
| **5-Axis Corners (`cc05` / `co05`)** | `1.622038` / `1.620944` | `1.623165` / `1.619742` | **`1.624203` / `1.621023`** | **`+0.002165` / `+0.000079`** |
| **5-Axis Corners (`cc06` / `co06`)** | `1.621814` / `1.620470` | — | **`1.624337` / `1.620520`** | **`+0.002523` / `+0.000050`** |
| **`a_nm` / `r0_nm` (`r0/a`)** | `141.28` / `33.53` (`0.23733`) | `140.88` / `33.30` (`0.23637`) | **`141.02` / `33.37` (`0.23663`)** | `-0.26` / `-0.16 nm` (`-0.00070`) |
| **`λ0` (`detuning_nm`)** | `442.741` (`+2.741 nm`) | **`441.923` (`+1.923 nm`)** | **`442.228` (`+2.228 nm`)** | **`-0.513 nm`** (`-18.7%` detuning) |
| **`Q_ideal` (`Q_rad` / `Q_lat`)** | `10,053.4` (`32,867.9` / `14,483.4`) | `10,182.5` (**`35,480.0`** / `14,281.1`) | **`10,413.8` (`34,887.0` / `14,845.1`)** | **`+360.4` (`+6.14% Q_rad`, `+2.50% Q_lat`)** |
| **`Q_robust` (`Q_ret` / `Q_dis`)** | `4,400.5` (`0.4377` / `7,826.1`) | `4,403.2` (`0.4324` / `7,757.8`) | **`4,447.7`** (`0.4271` / `7,763.5`) | **`+47.2 Q_robust`**, `-62.6 Q_dis` |
| **`Vm` / `dVm_rel` / `cm/a`** | `2.0726` / `0.0931` / `0.2001` | `2.090` / `—` / `—` | **`2.0804` / `0.0930` / `0.2013`** | All gates pass |
| **`Q0/Q1` (`Δλ nm`) / `Γ_GaN`** | `16.840` (`12.400`) / `0.8072` | `16.27` (`12.41`) / `0.8072` | **`16.771` (`12.477`) / `0.8070`** | `+0.077 nm Δλ` |
| **Shell Gap & Gates** | `R_max=2119.4987`, `w=48.634`, `N=790` | `R_max=2113.3628` (`±4.7708`), `w=48.08`, `N=790` | **`R_max=2115.4999` (`±4.7756`), `w=48.076`, `N=790`** | `25/25 PASS`, `N=790` inv across `±0.06 nm` |

- **25-Point Audit on `best_ansatz.py` (`audit_25pt_summary.json`)**: `25/25 PASS`, `non-half SCORE in [1.620520, 1.624337]` (`r0 ± 0.05 = 1.623597 / 1.622370`, `a ± 0.05 = 1.622971 / 1.623221`, `a ± 0.02 = 1.622893 / 1.623004`, `a ± 0.01 = 1.622955 / 1.622971`), `dl in [12.358, 12.571] nm`, `Q0/Q1 in [16.245, 17.222]`, `Q_ret in [0.3440, 0.4384]`, `Gamma_GaN in [0.8067, 0.8073]`, `dVm_rel <= 0.1562`, `cm_drift/a <= 0.3077`. Note `fin_dy210_p03` (`1.623507`) and `fin_dy305_m03` (`1.623121`) show remaining local headroom.

### 2. Controlled Detuning vs. `Q_rad` / `Q_lat` / `Q_dis` Trade-Off Decomposition

| Candidate / Stage | `a_nm` (`r0/a`) | `λ0` (`detune`) | `SCORE` | `Q_rad` | `Q_lat` | `Q_dis` | `Q_robust` | `Δλ (nm)` | Mechanism Isolated |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `CHAMP20` (`fixfill_a14128`) | `141.28` (`0.23733`) | `442.741` (`2.741`) | `1.622585` | `32,867.9` | `14,483.4` | `7,826.1` | `4,400.5` | `12.40` | Baseline |
| `fixfill_a14100_r3346` | `141.00` (`0.23733`) | `441.899` (`1.899`) | `0.782858` | `33,451.5` | `13,885.7` | `7,811.2` | `4,349.1` | `1.13` | Pitch drop at fixed fill hits `M2` |
| `cs_a14100_f2362` (unbalanced) | `141.00` (`0.23620`) | `442.409` (`2.409`) | `1.617735` | `34,985.2` | `12,999.3` | `7,803.5` | `4,279.8` | `12.23` | Lower fill clears `M2` & lifts `Q_rad +2,117`, drops `Q_lat -1,484` |
| `cs_a14100_f2352` (unbalanced) | `141.00` (`0.23520`) | `442.868` (`2.868`) | `1.611445` | `36,269.7` | `12,097.2` | `7,775.7` | `4,186.9` | `12.08` | Lower fill red-shifts `+0.46 nm` & drops `Q_lat -2,386` |
| `diag_a14080_r3322` (unbalanced) | `140.80` (`0.23594`) | `441.924` (`1.924`) | `1.614869` | `35,721.6` | `12,347.6` | `7,797.8` | `4,215.5` | `12.17` | Sub-2nm detuning, fails `cc05` (`dl=0.96`) & low `Q_lat` |
| `c1_core_in` (all `dy_1..2` inward) | `140.80` (`0.23594`) | `441.740` (`1.740`) | `1.612469` | `36,878.2` | `17,914.0` | `7,527.0` | `4,634.1` | `12.50` | Full inner pull spikes `Q_ideal` (`12,057`) but crashes `Q_dis -271` |
| `p08_safe` (`dy_2_10=0.60` re-bal) | `140.80` (`0.23594`) | `441.805` (`1.805`) | `1.619364` | `35,941.5` | `14,148.6` | `7,719.6` | `4,385.2` | `12.34` | `cc05=1.620865` (`dl=12.28` at `441.512`), `co05=1.617256` |
| `sub2_a14088_r3330` (re-balanced) | `140.88` (`0.23637`) | `441.923` (`1.923`) | `1.621881` | `35,480.0` | `14,281.1` | `7,757.8` | `4,403.2` | `12.41` | `cc05=1.623165` (`dl=12.35`), `co05=1.619742` |
| `nm2_14` (6D NM, `cc05` safe) | `140.96` (`0.23652`) | `442.118` (`2.118`) | `1.622877` | `35,345.7` | `14,478.4` | `7,769.1` | `4,423.3` | `12.41` | Beats Iter 20 at `-0.623 nm` detuning; `cc06` clips (`dl=1.01`) after `dy_3_05=-5.97` |
| **`coscaled_c2v_n7_l3_v1` (`best_ansatz.py`)** | `141.02` (`0.23663`) | `442.228` (`2.228`) | **`1.622970`** | `34,887.0` | `14,845.1` | `7,763.5` | **`4,447.7`** | `12.48` | **`cc05=1.624203, cc06=1.624337, co05=1.621023, co06=1.620520`** |

---

## Falsified Assumptions

1. **FALSIFIED — "Lowering Air-Fill `r0/a` Without Core Re-Balancing Monotonically Blue-Shifts `lambda0` and Improves `SCORE` via Higher `Q_rad`."**
   - *Why*: Lowering `r0/a` at fixed `a_nm = 141.00 nm` **red-shifts** `lambda0` (`+0.46 nm` per `-0.001` in `r0/a`: `441.899 -> 442.409 -> 442.868 -> 443.328 nm`), driving `r0/a = 0.2342` into the upper `M1` cladding wall (`Q0/Q1 = 2.38`). Simultaneously, the `Q_lat` drop from weaker bandgap confinement (`14,483 -> 11,496–12,999`) outweighs the `+2,117–3,900` `Q_rad` gain because `1/Q_ideal = 1/Q_rad + 1/Q_lat` is `Q_lat`-dominated, lowering `SCORE` (`1.6226 -> 1.6177 -> 1.6093`).
2. **FALSIFIED — "Pulling All Inner Core Rows (`dy_1_05, dy_1_15, dy_1_25, dy_2_00, dy_2_10, dy_2_30`) Inward Simultaneously Is the Optimal Way to Recover `Q_lat` and Lift `SCORE` at Low `r0/a`."**
   - *Why*: In `exp3`, `c1_core_in` and `c3_stronger` lifted `Q_ideal` to `12,057–13,242` (`Q_lat = 17,914–20,687`, `Q_robust = 4,634–4,754`), yet **dropped `SCORE`** (`1.612469` and `1.602328`) because compressing all inner rows shrank `V_m` (`2.109 -> 2.026`), lowering `Q_dis` (`7,798 -> 7,416`) and `Q_retention` (`0.459 -> 0.359`). Only selective `dx_0_2` (`+0.62`), `dx_2_10` (`+0.41`), `dy_2_10` (`-1.54`), and `dy_3_05` (`-0.93`) re-balancing lifted `Q_rad`, `Q_lat`, and `Q_robust` while preserving `Q_dis >= 7,763` and `SCORE = 1.622970`.
3. **FALSIFIED — "Passing `±0.05 nm` 5-Axis Corners (`cc05` / `co05`) and Deepening `dy_4_00` / `dy_5_05` / `dy_3_15` Below `-15.0 nm` Guarantees `±0.06 nm` (`cc06`) Clearance When `dy_2_10 <= 0.65 nm`."**
   - *Why*: `p10_pol`, `p12_pol`, `synA..D`, `fin1_b05`, `fin2_b04`, `fin3_d305_m10`, and `rc1..rc4` all cleared nominal (`1.6225–1.6237`) yet failed `cc05`/`cc06` (`dl = 0.94–1.05 nm`) whenever `dy_3_15 < -14.95 nm`, `dy_4_00 < -5.1 nm`, `dy_5_05 < -6.4 nm`, or `dy_1_05 >= 10.65 nm` combined; even `fin4_p305_only` passed `cc05 = 1.623866` yet failed `cc06` (`dl = 1.01`). Buffering `dy_2_10` to `0.48 nm` with `dy_3_05 = -6.30 nm` and `dy_3_15 = -14.838 nm` cleared all 5 points (`cc06 = 1.624337`).
4. **FALSIFIED — "Pushing `a_nm <= 140.80 nm` (`lam0 <= 441.8 nm`) Can Beat `SCORE = 1.6226` Across Full `cc06` Corners Without Additional Core/Barrier Redesign."**
   - *Why*: Below `a_nm = 140.88 nm` (`diag_a14060_r3310 = 1.6093`, `diag_a14040_r3292 dl = 0.85`, `sub2_a14080_r3324 cc05 dl = 0.99`, `sub2_a14088_buf cc06 dl = 1.01`), `M2` closes below `lam0 ~ 441.55 nm` faster than `dy_2_10` alone can compensate while maintaining `Q_dis >= 7,760`.

---

## Next Steps

1. **Promote & Jointly Polish `coscaled_c2v_n7_l3_v1` (`eat/candidates/Detuning_And_Fill_Coscaler/best_ansatz.py`)**:
   - Notice `fin_dy210_p03` (`1.623507`, `Q_dis = 7,766.9`) and `fin_dy305_m03` (`1.623121`) already point to immediate `SCORE >= 1.6236–1.6245+` headroom around `a_nm = 141.02–141.10 nm, r0_nm = 33.37–33.42 nm`.
   - Crucially, `coscaled_c2v_n7_l3_v1` has `Q_dis = 7,763.5` (vs `cc06 = 7,823.2` at `SCORE = 1.624337`), meaning corner-guarded (`nom + cc05 + cc06 + co05 + co06`) optimization of `dy_1_05`, `dy_1_15`, `dy_1_25`, `dy_3_05`, `dy_3_15`, `dy_4_00`, `dy_5_05`, `dx_0_3..5`, and `dy_6..7` from `best_ansatz.py` can lift `Q_dis` back toward `7,820–7,850` while preserving `Q_rad ~ 34.9k` and `Q_lat ~ 14.8k`.
2. **Full-Wave 3D FDTD (Meep) Cross-Validation of `coscaled_c2v_n7_l3_v1` vs. `synthesized_c2v_n7_l3_v1`**:
   - Verify whether the `+6.14%` `Q_rad` gain (`34,887` vs `32,868`), `-0.513 nm` detuning reduction (`442.228` vs `442.741 nm`), and `+47.2` `Q_robust` gain hold in 3D FDTD and multi-seed $\sigma = 3\text{–}5\text{ nm}$ Monte Carlo.
