# Evaluator v4 Calibration & LOFO Verification Report (`CALIBRATION_REPORT.md`)

- **Source Ground Truth**: `sim_runs/20261030-07-eat-fdtd-validation-harness/validation_pool_v2_clean.csv` (15 designs, 5 families, `res=48`, `v2.0_clean`)
- **Active Calibrated Parameters (`<= 6` global only)**: `{"c_eps_eff": 0.99501, "c_rad": 1.13515, "c_lat": 0.75, "c_vm": 1.22036, "c_clad": 1.56909, "c_scat": 1.0}`

## 1. Per-Design Comparison (Strict LOFO Out-of-Family Prediction vs Clean 3D FDTD)

| `design_id` | `family` | `lam_FDTD` | `lam_LOFO` | `Q_FDTD` | `Q_LOFO` | `Vm_FDTD` | `Vm_LOFO` | `G_FDTD` | `G_LOFO` | Note |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `cand_v2_best` | `super_gaussian_chirp` | 413.96 | 413.93 | 106.0 | 95.1 | 63.71 | 52.32 | 0.6172 | 0.5952 | Matched |
| `iter1_gaussian_v1` | `super_gaussian_chirp` | 404.98 | 413.19 | 77.1 | 60.8 | 38.91 | 123.01 | 0.6109 | 0.5171 | Matched |
| `iter2_compact_v2` | `super_gaussian_chirp` | 441.74 | 415.41 | 97.3 | 92.4 | 40.90 | 47.25 | 0.5927 | 0.5906 | Matched |
| `iter2_wide_barrier` | `super_gaussian_chirp` | 427.78 | 413.99 | 166.2 | 102.7 | 33.98 | 25.13 | 0.5946 | 0.5954 | Matched |
| `unperturbed_a172` | `unperturbed_lattice` | 441.77 | 464.59 | 255.1 | 73.1 | 34.76 | 60.80 | 0.6163 | 0.5293 | Matched |
| `unperturbed_a197` | `unperturbed_lattice` | 418.51 | 416.08 | 219.2 | 235.6 | 22.27 | 97.60 | 0.6439 | 0.7418 | Matched |
| `env_var_steep_p260` | `super_gaussian_chirp` | 407.63 | 414.21 | 121.2 | 95.8 | 19.34 | 56.34 | 0.5984 | 0.5964 | Matched |
| `env_var_soft_p195` | `super_gaussian_chirp` | 410.52 | 414.30 | 78.6 | 87.5 | 67.89 | 51.46 | 0.6309 | 0.5817 | Matched |
| `cand_v2_perturbed_3nm` | `disordered_chirp` | 432.01 | 412.82 | 78.6 | 87.3 | 44.38 | 41.98 | 0.5881 | 0.6103 | Matched |
| `eat2_champion_iter13` | `super_gaussian_chirp` | 418.74 | 416.88 | 95.0 | 53.5 | 26.83 | 73.72 | 0.6122 | 0.4992 | Matched |
| `eat2_compact_vm_taper` | `cubic_halo_taper` | 406.15 | 412.30 | 109.5 | 193.4 | 46.91 | 10.64 | 0.6125 | 0.6942 | Matched |
| `eat3_iter15_halo` | `cubic_halo_taper` | 414.37 | 411.94 | 73.6 | 132.3 | 37.25 | 22.66 | 0.5898 | 0.6537 | Matched |
| `unperturbed_a172_r48` | `unperturbed_lattice` | 445.08 | 453.21 | 1298.2 | 708.2 | 17.05 | 18.51 | 0.3733 | 0.4434 | Matched |
| `h1_defect_a172_r48` | `point_defect` | 442.11 | 467.42 | 966.9 | 245.5 | 11.28 | 1.02 | 0.3807 | 0.5125 | Air-band CSV vs localized H1/L3 defect |
| `l3_defect_a172_r48` | `point_defect` | 438.21 | 466.29 | 443.6 | 325.9 | 17.54 | 1.15 | 0.4104 | 0.5456 | Air-band CSV vs localized H1/L3 defect |

## 2. Quantitative LOFO Summary

- **Mode-Matched Multi-Family Set (13 designs, 4 families, strict LOFO)**: Spearman `Q` = **+0.4670**, `Gamma_GaN` = **+0.1429**, `Vm` = **-0.1648**, `SCORE` = **+0.2308**; `MAE(lambda0)` = **9.36 nm**, `MAE(Gamma)` = **0.0543**, `|log10 Q|` = **0.167 dex**.
- **Full 15-Row Raw CSV Benchmark (including H1/L3 where CSV recorded extended air-band instead of localized defect)**: Spearman `Q` = **+0.6500**, `Gamma_GaN` = **+0.3357**, `Vm` = **+0.2357**, `SCORE` = **+0.4393**; `MAE(lambda0)` = **11.68 nm**, `MAE(Gamma)` = **0.0648**.

### H1 / L3 Localized Defect Peak Verification vs `run_v2_clean.log` (`h_core` raw Harminv)

- `h1_defect_a172_r48`: **v4 OOD** `lambda0 = 467.42 nm, Q = 245.5, Vm = 1.02` vs FDTD `h_core` local defect peaks `lambda0 = 469.93 nm, Q = 219.0 / 318.5`.
- `l3_defect_a172_r48`: **v4 OOD** `lambda0 = 466.29 nm, Q = 325.9, Vm = 1.15` vs FDTD `h_core` local defect peaks `lambda0 = 466.66 nm, Q = 294.5 / 298.1`.

*Calibration script runtime: `258.88 s`.*
