#!/usr/bin/env python3
"""E6 Data-Driven Ridge Regression Surrogate Evaluator for GaN 440nm Micro-Oscillator.

Implements feature extraction, independent fabrication gate verification,
standard-library Ridge regression over `validation_pool.csv`, and an analytical
monotonic cold-start physical model when training samples are fewer than 5.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path
from typing import Any


def check_gates(design: dict[str, Any]) -> tuple[bool, list[str], dict[str, float]]:
    violations: list[str] = []
    if not isinstance(design, dict):
        return False, ["design must be a dict"], {}

    t_val = design.get("slab_thickness_nm")
    r0_val = design.get("hole_radius_nm")
    holes_raw = design.get("holes_nm")

    if t_val is None or r0_val is None or not isinstance(holes_raw, list):
        return False, ["missing required keys (slab_thickness_nm, hole_radius_nm, holes_nm)"], {}

    t = float(t_val)
    r0 = float(r0_val)
    n_holes = len(holes_raw)

    if not (140.0 <= t <= 160.0):
        violations.append(f"slab_thickness_nm={t:.2f} outside [140.0, 160.0] nm")

    if 2.0 * r0 < 60.0 - 1e-9:
        violations.append(f"hole_diameter={2.0 * r0:.2f} nm < 60.0 nm (r0={r0:.2f} < 30.0 nm)")

    if not (40 <= n_holes <= 900):
        violations.append(f"n_holes={n_holes} outside [40, 900]")

    coords: list[tuple[float, float]] = []
    radii: list[float] = []
    for idx, h in enumerate(holes_raw):
        if isinstance(h, (list, tuple)) and len(h) >= 2:
            coords.append((float(h[0]), float(h[1])))
            if len(h) >= 3:
                radii.append(float(h[2]))
        elif isinstance(h, dict) and "x" in h and "y" in h:
            coords.append((float(h["x"]), float(h["y"])))
            if "r" in h:
                radii.append(float(h["r"]))
        else:
            violations.append(f"invalid hole format at index {idx}")

    if radii:
        max_dr = max(abs(r - r0) for r in radii)
        if max_dr > 0.05 + 1e-9:
            violations.append(f"hole radius non-uniformity {max_dr:.4f} nm > 0.05 nm")

    hole_radii_list = design.get("hole_radii_nm")
    if isinstance(hole_radii_list, list) and hole_radii_list:
        max_dr = max(abs(float(r) - r0) for r in hole_radii_list)
        if max_dr > 0.05 + 1e-9:
            violations.append(f"hole_radii_nm non-uniformity {max_dr:.4f} nm > 0.05 nm")

    if not coords:
        return False, violations or ["no valid hole coordinates"], {}

    max_outer_r = max(math.hypot(x, y) + r0 for x, y in coords)
    outer_diameter = 2.0 * max_outer_r
    if max_outer_r > 2500.0 + 1e-9:
        violations.append(f"outer_radius={max_outer_r:.2f} nm > 2500.0 nm (D={outer_diameter:.2f} > 5000.0 nm)")

    w_min = float("inf")
    n_c = len(coords)
    for i in range(n_c):
        xi, yi = coords[i]
        for j in range(i + 1, n_c):
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            w = d - 2.0 * r0
            if w < w_min:
                w_min = w

    if w_min < 40.0 - 1e-9:
        violations.append(f"min_wall_thickness={w_min:.2f} nm < 40.0 nm")

    summary = {
        "n_holes": float(n_c),
        "r0_nm": r0,
        "t_nm": t,
        "outer_radius_nm": max_outer_r,
        "outer_diameter_nm": outer_diameter,
        "w_min_nm": w_min,
    }
    return len(violations) == 0, violations, summary


def _quantile(sorted_vals: list[float], q: float) -> float:
    if not sorted_vals:
        return 0.0
    pos = q * (len(sorted_vals) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] * (hi - pos) + sorted_vals[hi] * (pos - lo)


def extract_features(design: dict[str, Any]) -> dict[str, float]:
    t = float(design.get("slab_thickness_nm", 150.0))
    r0 = float(design.get("hole_radius_nm", 38.7))
    holes_raw = design.get("holes_nm", [])

    coords: list[tuple[float, float]] = [
        (float(h[0]), float(h[1])) for h in holes_raw if isinstance(h, (list, tuple)) and len(h) >= 2
    ]
    n_holes = len(coords)
    if n_holes < 2:
        return {"n_holes": float(n_holes), "r0_nm": r0, "t_nm": t}

    radii_pos = [math.hypot(x, y) for x, y in coords]
    max_r_center = max(radii_pos) if radii_pos else 1.0
    outer_radius = max_r_center + r0
    outer_diameter = 2.0 * outer_radius

    nn_dists: list[float] = []
    nn_walls: list[float] = []
    w_min = float("inf")

    for i in range(n_holes):
        xi, yi = coords[i]
        d_nn = float("inf")
        for j in range(n_holes):
            if i == j:
                continue
            d = math.hypot(xi - coords[j][0], yi - coords[j][1])
            if d < d_nn:
                d_nn = d
            if j > i:
                w = d - 2.0 * r0
                if w < w_min:
                    w_min = w
        nn_dists.append(d_nn)
        nn_walls.append(d_nn - 2.0 * r0)

    nn_dists_sorted = sorted(nn_dists)
    nn_walls_sorted = sorted(nn_walls)
    a_eff = _quantile(nn_dists_sorted, 0.50)

    w_q10 = _quantile(nn_walls_sorted, 0.10)
    w_q25 = _quantile(nn_walls_sorted, 0.25)
    w_q50 = _quantile(nn_walls_sorted, 0.50)
    w_q75 = _quantile(nn_walls_sorted, 0.75)
    w_q90 = _quantile(nn_walls_sorted, 0.90)

    r_norm = [r / max(outer_radius, 1.0) for r in radii_pos]
    m0 = float(n_holes) / (math.pi * (outer_radius / 1000.0) ** 2)
    m1 = sum(r_norm) / n_holes
    m2 = sum(rn ** 2 for rn in r_norm) / n_holes
    m3 = sum(rn ** 3 for rn in r_norm) / n_holes
    m4 = sum(rn ** 4 for rn in r_norm) / n_holes

    outer_nn = [nn_dists[i] for i in range(n_holes) if radii_pos[i] >= 0.65 * max_r_center]
    a_base = _quantile(sorted(outer_nn), 0.50) if len(outer_nn) >= 6 else a_eff

    n_bins = 16
    r_max_bin = max(max_r_center, 1.0)
    bin_sum = [0.0] * n_bins
    bin_cnt = [0] * n_bins

    for i in range(n_holes):
        ri = radii_pos[i]
        if ri < 1e-3:
            continue
        u_est = max(0.0, (nn_dists[i] - a_base) * (ri / max(a_base, 1.0)) * 0.65)
        b = min(n_bins - 1, int((ri / r_max_bin) * n_bins))
        bin_sum[b] += u_est
        bin_cnt[b] += 1

    u_prof: list[float] = []
    r_prof: list[float] = []
    for b in range(n_bins):
        rb = (b + 0.5) * (r_max_bin / n_bins)
        r_prof.append(rb)
        if bin_cnt[b] > 0:
            u_prof.append(bin_sum[b] / bin_cnt[b])
        else:
            u_prof.append(0.0)

    fc0 = sum(u_prof) / n_bins
    fc1 = (2.0 / n_bins) * sum(u_prof[b] * math.cos(math.pi * (b + 0.5) / n_bins) for b in range(n_bins))
    fc2 = (2.0 / n_bins) * sum(u_prof[b] * math.cos(2.0 * math.pi * (b + 0.5) / n_bins) for b in range(n_bins))
    fs1 = (2.0 / n_bins) * sum(u_prof[b] * math.sin(math.pi * (b + 0.5) / n_bins) for b in range(n_bins))
    fs2 = (2.0 / n_bins) * sum(u_prof[b] * math.sin(2.0 * math.pi * (b + 0.5) / n_bins) for b in range(n_bins))

    u_total = sum(u_prof)
    if u_total > 1.0:
        r_mean_u = sum(r_prof[b] * u_prof[b] for b in range(n_bins)) / u_total
        r_var_u = sum(((r_prof[b] - r_mean_u) ** 2) * u_prof[b] for b in range(n_bins)) / u_total
        sigma_env = math.sqrt(max(r_var_u, 100.0)) * 1.65
    else:
        sigma_env = 0.35 * outer_radius

    r_core = max(2.8 * a_eff, 550.0)
    r_periph_in = max(r_core + a_eff, 0.55 * max_r_center)
    r_periph_out = max(r_periph_in + a_eff, 0.92 * max_r_center)

    n_core = sum(1 for r in radii_pos if r <= r_core)
    n_periph = sum(1 for r in radii_pos if r_periph_in <= r <= r_periph_out)

    hole_area = math.pi * (r0 ** 2)
    f_core = (n_core * hole_area) / (math.pi * (r_core ** 2))
    area_periph = math.pi * (r_periph_out ** 2 - r_periph_in ** 2)
    f_periph = (n_periph * hole_area) / max(area_periph, 1.0)
    fill_ratio_center_periph = f_core / max(f_periph, 1e-4)

    return {
        "a_eff_nm": round(a_eff, 4),
        "r0_nm": round(r0, 4),
        "t_nm": round(t, 4),
        "n_holes": float(n_holes),
        "outer_diameter_nm": round(outer_diameter, 4),
        "w_min_nm": round(w_min, 4),
        "w_q10_nm": round(w_q10, 4),
        "w_q25_nm": round(w_q25, 4),
        "w_q50_nm": round(w_q50, 4),
        "w_q75_nm": round(w_q75, 4),
        "w_q90_nm": round(w_q90, 4),
        "radial_moment_0_density_um2": round(m0, 4),
        "radial_moment_1": round(m1, 5),
        "radial_moment_2": round(m2, 5),
        "radial_moment_3": round(m3, 5),
        "radial_moment_4": round(m4, 5),
        "u_fourier_c0_nm": round(fc0, 4),
        "u_fourier_c1_nm": round(fc1, 4),
        "u_fourier_c2_nm": round(fc2, 4),
        "u_fourier_s1_nm": round(fs1, 4),
        "u_fourier_s2_nm": round(fs2, 4),
        "sigma_env_nm": round(sigma_env, 4),
        "fill_core": round(f_core, 5),
        "fill_periph": round(f_periph, 5),
        "fill_ratio_center_periph": round(fill_ratio_center_periph, 5),
    }


def _solve_linear_system(a_mat: list[list[float]], b_vec: list[float]) -> list[float]:
    n = len(b_vec)
    aug = [row[:] + [b_vec[i]] for i, row in enumerate(a_mat)]
    for col in range(n):
        pivot = col
        max_v = abs(aug[col][col])
        for row in range(col + 1, n):
            if abs(aug[row][col]) > max_v:
                max_v = abs(aug[row][col])
                pivot = row
        aug[col], aug[pivot] = aug[pivot], aug[col]
        div = aug[col][col]
        if abs(div) < 1e-12:
            div = 1e-12
        for j in range(col, n + 1):
            aug[col][j] /= div
        for row in range(n):
            if row != col:
                factor = aug[row][col]
                for j in range(col, n + 1):
                    aug[row][j] -= factor * aug[col][j]
    return [aug[i][n] for i in range(n)]


def _fit_ridge(
    x_rows: list[list[float]], y_vals: list[float], x_query: list[float], l2_lambda: float = 1.0
) -> tuple[float, list[str]]:
    n_samples = len(x_rows)
    n_feat = len(x_query)
    means = [sum(x_rows[i][j] for i in range(n_samples)) / n_samples for j in range(n_feat)]
    stds: list[float] = []
    mins = [min(x_rows[i][j] for i in range(n_samples)) for j in range(n_feat)]
    maxs = [max(x_rows[i][j] for i in range(n_samples)) for j in range(n_feat)]

    for j in range(n_feat):
        var = sum((x_rows[i][j] - means[j]) ** 2 for i in range(n_samples)) / max(1, n_samples - 1)
        stds.append(math.sqrt(var) if var > 1e-12 else 1.0)

    z_rows = [[(x_rows[i][j] - means[j]) / stds[j] for j in range(n_feat)] for i in range(n_samples)]
    z_query = [(x_query[j] - means[j]) / stds[j] for j in range(n_feat)]

    warnings: list[str] = []
    for j in range(n_feat):
        span = maxs[j] - mins[j]
        margin = 0.15 * span if span > 1e-9 else 1e-3
        if x_query[j] < mins[j] - margin or x_query[j] > maxs[j] + margin:
            warnings.append(f"feature[{j}]={x_query[j]:.3f} outside training range [{mins[j]:.3f}, {maxs[j]:.3f}]")

    y_mean = sum(y_vals) / n_samples
    y_centered = [y - y_mean for y in y_vals]

    xtx = [[0.0] * n_feat for _ in range(n_feat)]
    xty = [0.0] * n_feat
    for i in range(n_samples):
        zi = z_rows[i]
        yi = y_centered[i]
        for r in range(n_feat):
            xty[r] += zi[r] * yi
            for c in range(n_feat):
                xtx[r][c] += zi[r] * zi[c]

    for r in range(n_feat):
        xtx[r][r] += l2_lambda

    weights = _solve_linear_system(xtx, xty)
    pred = y_mean + sum(weights[j] * z_query[j] for j in range(n_feat))
    return pred, warnings


def _load_validation_pool(csv_path: Path | None) -> list[dict[str, float]]:
    if csv_path is None or not csv_path.is_file():
        return []
    rows: list[dict[str, float]] = []
    try:
        with csv_path.open("r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                holdout_str = str(row.get("holdout", "0")).strip().lower()
                if holdout_str in ("1", "true", "yes"):
                    continue
                try:
                    parsed = {
                        "a_nm": float(row["a_nm"]),
                        "r0_nm": float(row["r0_nm"]),
                        "t_nm": float(row["t_nm"]),
                        "n_holes": float(row["n_holes"]),
                        "Q_ideal_fdtd": float(row["Q_ideal_fdtd"]),
                        "Vm_fdtd": float(row["Vm_fdtd"]),
                        "Q0_over_Q1_fdtd": float(row["Q0_over_Q1_fdtd"]),
                        "Gamma_fdtd": float(row["Gamma_fdtd"]),
                        "delta_lambda_fdtd": float(row["delta_lambda_fdtd"]),
                    }
                    rows.append(parsed)
                except (KeyError, ValueError, TypeError):
                    continue
    except OSError:
        return []
    return rows


def _analytical_cold_start(feat: dict[str, float]) -> dict[str, float]:
    a_eff = feat["a_eff_nm"]
    r0 = feat["r0_nm"]
    t = feat["t_nm"]
    n_holes = feat["n_holes"]
    fs1 = max(0.0, feat["u_fourier_s1_nm"])
    sigma_env = feat["sigma_env_nm"]
    fill_core = feat["fill_core"]
    fill_ratio = feat["fill_ratio_center_periph"]

    r_over_a = r0 / max(a_eff, 1.0)
    n_rings_eff = math.sqrt(max(n_holes, 1.0) / math.pi)
    mod_depth = math.tanh(fs1 / 32.0) * math.tanh((1.0 - min(fill_ratio, 1.2)) * 2.5 + 0.4)

    log10_q = (
        3.55
        + 0.13 * min(n_rings_eff, 12.5)
        + 1.15 * max(0.0, mod_depth)
        + 1.80 * (r_over_a - 0.20)
        + 0.004 * (t - 150.0)
    )
    q_ideal = 10.0 ** max(2.5, min(7.0, log10_q))

    vm_base = 1.10 + 1.35 * ((sigma_env / 650.0) ** 1.35) + 0.45 * (1.0 - min(1.0, fs1 / 45.0))
    vm = max(0.85, min(8.0, vm_base))

    q0_q1 = max(1.5, min(25.0, 2.8 + 7.5 * max(0.0, mod_depth) + 1.2 * (sigma_env / 600.0)))
    delta_lambda = max(0.8, min(18.0, 2.2 + 5.5 * (r_over_a / 0.20) + 2.5 * max(0.0, 1.0 - fill_ratio)))
    gamma_gan = max(0.65, min(0.98, 0.945 - 0.42 * fill_core + 0.0008 * (t - 150.0)))

    return {
        "Q_ideal": q_ideal,
        "Vm_over_lambda_n_cubed": vm,
        "Q0_over_Q1": q0_q1,
        "delta_lambda_nm": delta_lambda,
        "Gamma_GaN": gamma_gan,
    }


def _estimate_disorder_retention(feat: dict[str, float]) -> tuple[float, dict[str, float]]:
    w_min = feat["w_min_nm"]
    a_eff = feat["a_eff_nm"]
    sigma_env = feat["sigma_env_nm"]
    fs1 = max(0.0, feat["u_fourier_s1_nm"])

    sigma_fab = 3.0
    wall_factor = math.exp(-((sigma_fab / max(w_min - 25.0, 10.0)) ** 1.6) * 4.5)
    lattice_factor = math.exp(-((sigma_fab / max(a_eff * 0.12, 12.0)) ** 2) * 1.2)
    pinning_bonus = 1.0 + 0.18 * math.tanh(fs1 / 30.0) * math.tanh(sigma_env / 550.0)

    retention = max(0.10, min(0.98, wall_factor * lattice_factor * pinning_bonus))
    details = {
        "sigma_fab_nm": sigma_fab,
        "wall_factor": round(wall_factor, 4),
        "lattice_factor": round(lattice_factor, 4),
        "pinning_bonus": round(pinning_bonus, 4),
    }
    return retention, details


def predict(
    design: dict[str, Any],
    validation_csv_path: str | Path | None = None,
    ridge_lambda: float = 1.0,
    seed: int = 42,
) -> dict[str, Any]:
    _ = seed
    gate_ok, gate_violations, gate_summary = check_gates(design)
    if not gate_ok:
        return {
            "Q_ideal": None,
            "Q_robust_sigma3": None,
            "Q_retention": None,
            "Vm_over_lambda_n_cubed": None,
            "Q0_over_Q1": None,
            "delta_lambda_nm": None,
            "Gamma_GaN": None,
            "gate_ok": False,
            "gate_violations": gate_violations,
            "diagnostics": {
                "cold_start": True,
                "n_training_samples": 0,
                "gate_summary": gate_summary,
                "extrapolation_warnings": [],
                "q_robust_estimation_method": "none (gate failed)",
            },
        }

    feat = extract_features(design)
    default_csv = Path(__file__).resolve().parent / "validation_pool.csv"
    csv_path = Path(validation_csv_path) if validation_csv_path else default_csv
    pool = _load_validation_pool(csv_path)
    n_train = len(pool)

    cold_start = n_train < 5
    extrap_warnings: list[str] = []
    cold_preds = _analytical_cold_start(feat)

    if cold_start:
        q_ideal = cold_preds["Q_ideal"]
        vm = cold_preds["Vm_over_lambda_n_cubed"]
        q0_q1 = cold_preds["Q0_over_Q1"]
        d_lam = cold_preds["delta_lambda_nm"]
        gamma = cold_preds["Gamma_GaN"]
        model_mode = "analytical_cold_start_monotonic_v1"
    else:
        x_rows = [[r["a_nm"], r["r0_nm"], r["t_nm"], r["n_holes"]] for r in pool]
        x_query = [feat["a_eff_nm"], feat["r0_nm"], feat["t_nm"], feat["n_holes"]]

        y_log_q = [math.log10(max(r["Q_ideal_fdtd"], 10.0)) for r in pool]
        y_vm = [r["Vm_fdtd"] for r in pool]
        y_log_q01 = [math.log10(max(r["Q0_over_Q1_fdtd"], 1.01)) for r in pool]
        y_dlam = [r["delta_lambda_fdtd"] for r in pool]
        y_gamma = [r["Gamma_fdtd"] for r in pool]

        pred_log_q, extrap_warnings = _fit_ridge(x_rows, y_log_q, x_query, ridge_lambda)
        pred_vm, _ = _fit_ridge(x_rows, y_vm, x_query, ridge_lambda)
        pred_log_q01, _ = _fit_ridge(x_rows, y_log_q01, x_query, ridge_lambda)
        pred_dlam, _ = _fit_ridge(x_rows, y_dlam, x_query, ridge_lambda)
        pred_gamma, _ = _fit_ridge(x_rows, y_gamma, x_query, ridge_lambda)

        mod_gain = math.log10(max(cold_preds["Q_ideal"], 10.0)) - 4.85
        q_ideal = 10.0 ** max(2.0, min(7.5, pred_log_q + 0.35 * mod_gain))
        vm = max(0.5, min(12.0, pred_vm))
        q0_q1 = 10.0 ** max(0.05, min(2.0, pred_log_q01))
        d_lam = max(0.2, min(30.0, pred_dlam))
        gamma = max(0.50, min(0.99, pred_gamma))
        model_mode = f"ridge_regression_n{n_train}_lambda{ridge_lambda}"

    q_retention, disorder_diag = _estimate_disorder_retention(feat)
    q_robust = q_ideal * q_retention

    return {
        "Q_ideal": round(q_ideal, 2),
        "Q_robust_sigma3": round(q_robust, 2),
        "Q_retention": round(q_retention, 4),
        "Vm_over_lambda_n_cubed": round(vm, 4),
        "Q0_over_Q1": round(q0_q1, 4),
        "delta_lambda_nm": round(d_lam, 4),
        "Gamma_GaN": round(gamma, 4),
        "gate_ok": True,
        "gate_violations": [],
        "diagnostics": {
            "cold_start": cold_start,
            "model_mode": model_mode,
            "n_training_samples": n_train,
            "validation_csv_path": str(csv_path),
            "extrapolation_warnings": extrap_warnings,
            "q_robust_estimation_method": (
                "feature_based_disorder_sensitivity_multiplier "
                "(FDTD validation pool currently provides ideal metrics only)"
            ),
            "disorder_sensitivity_factors": disorder_diag,
            "features": feat,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="E6 Ridge Regression Surrogate Evaluator")
    parser.add_argument("--csv", type=str, default=None, help="Path to validation_pool.csv")
    parser.add_argument("--lambda-reg", type=float, default=1.0, help="Ridge L2 regularization parameter")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    cand_dir = repo_root / "eat" / "candidate"
    if not cand_dir.is_dir():
        cand_dir = Path.cwd() / "eat" / "candidate"
    sys.path.insert(0, str(cand_dir))

    import cavity_design  # type: ignore

    design = cavity_design.build_cavity()
    result = predict(design, validation_csv_path=args.csv, ridge_lambda=args.lambda_reg, seed=args.seed)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
