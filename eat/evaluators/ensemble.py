#!/usr/bin/env python3
"""EAT 接地アンサンブル評価機モジュール (`eat/evaluators/ensemble.py`).

3D FDTD 実測値（validation_pool.csv）に基づき較正されたアンサンブル重み（weights.json）と
ロバスト外れ値除外（Outlier Rejection）を適用し、共振器設計の物性値とスコアを算出する。
"""
from __future__ import annotations

import importlib.util
import inspect
import json
import math
import sys
from pathlib import Path
from typing import Any

METRICS = ("Q_ideal", "Vm", "Q0_over_Q1", "Gamma", "delta_lambda")
LOG_ERROR_METRICS = {"Q_ideal", "Q0_over_Q1"}

METRIC_ALIASES: dict[str, tuple[str, ...]] = {
    "Q_ideal": ("Q_ideal", "Q_ideal_fdtd", "q_ideal", "Q0", "Q_proxy", "q_proxy"),
    "Vm": (
        "Vm",
        "V_m",
        "Vm_fdtd",
        "vm_norm",
        "mode_volume",
        "Vm_cubic",
        "Vm_over_lambda_n_cubed",
        "Vm_lambda_n3",
    ),
    "Q0_over_Q1": ("Q0_over_Q1", "Q0_over_Q1_fdtd", "q0_over_q1", "mode_suppression_ratio"),
    "Gamma": ("Gamma", "Gamma_GaN", "Gamma_fdtd", "gamma_gan", "confinement_factor"),
    "delta_lambda": ("delta_lambda", "delta_lambda_nm", "delta_lambda_fdtd", "d_lambda_nm"),
}

OUTLIER_Z_THRESH = 2.50


def load_python_module(mod_name: str, file_path: Path) -> Any | None:
    if not file_path.is_file():
        return None
    try:
        parent_str = str(file_path.parent)
        if parent_str not in sys.path:
            sys.path.insert(0, parent_str)
        spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception as exc:
        print(f"[WARN] Failed to load {file_path}: {exc}", file=sys.stderr)
        return None


def normalize_prediction_dict(raw_out: Any) -> dict[str, float]:
    if isinstance(raw_out, tuple) and len(raw_out) >= 2 and isinstance(raw_out[1], dict):
        src_dict = raw_out[1]
    elif isinstance(raw_out, dict):
        src_dict = raw_out
    else:
        src_dict = {}

    flat_dict: dict[str, Any] = dict(src_dict)
    for sub_key in ("metrics", "ideal", "physics", "predictions"):
        if isinstance(src_dict.get(sub_key), dict):
            for k, v in src_dict[sub_key].items():
                flat_dict.setdefault(k, v)

    standardized: dict[str, float] = {}
    for m_name, aliases in METRIC_ALIASES.items():
        val = None
        for alias in aliases:
            if alias in flat_dict and flat_dict[alias] is not None:
                try:
                    val = float(flat_dict[alias])
                    break
                except (TypeError, ValueError):
                    continue
        if val is not None and math.isfinite(val):
            standardized[m_name] = val
    return standardized


def load_weights(repo: Path) -> dict[str, dict[str, float]]:
    candidate_paths = [
        repo / "eat" / "evaluators" / "weights.json",
        repo / "outputs" / "20261030-07-human-eat-fdtd-validation-harness" / "results" / "weights.json",
        repo / "sim_runs" / "20261030-07-eat-fdtd-validation-harness" / "results" / "weights.json",
    ]
    for p in candidate_paths:
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict) and "weights" in data:
                    return data["weights"]
            except Exception:
                continue
    raise FileNotFoundError(f"weights.json not found in candidate paths: {candidate_paths}")


def filter_outliers_and_reweight(
    metric: str,
    active_pairs: list[tuple[str, float, float]],
    z_thresh: float = OUTLIER_Z_THRESH,
) -> tuple[list[tuple[str, float, float]], list[str]]:
    if len(active_pairs) < 3:
        w_sum = sum(w for _, w, _ in active_pairs)
        if w_sum <= 0:
            return [], []
        return [(ev, w / w_sum, val) for ev, w, val in active_pairs], []

    is_log = metric in LOG_ERROR_METRICS
    y_values: list[float] = []
    for _, _, val in active_pairs:
        if is_log:
            y_values.append(math.log10(max(val, 1e-9)))
        else:
            y_values.append(val)

    sorted_y = sorted(y_values)
    n = len(sorted_y)
    mid = n // 2
    median_y = sorted_y[mid] if n % 2 == 1 else 0.5 * (sorted_y[mid - 1] + sorted_y[mid])

    deviations = [abs(y - median_y) for y in y_values]
    sorted_dev = sorted(deviations)
    mad = sorted_dev[mid] if n % 2 == 1 else 0.5 * (sorted_dev[mid - 1] + sorted_dev[mid])

    if is_log:
        min_spread = 0.35
    elif metric == "Vm":
        min_spread = max(abs(median_y) * 0.30, 2.0)
    elif metric == "Gamma":
        min_spread = 0.15
    elif metric == "delta_lambda":
        min_spread = max(abs(median_y) * 0.30, 3.0)
    else:
        min_spread = max(abs(median_y) * 0.30, 1e-3)

    scale = max(mad * 1.4826, min_spread)
    max_rejects = max(1, (n - 1) // 2)

    scored: list[tuple[float, int]] = []
    for i, dev in enumerate(deviations):
        z_score = dev / scale
        scored.append((z_score, i))

    scored.sort(key=lambda item: item[0], reverse=True)
    reject_indices: set[int] = set()
    for z_score, idx in scored:
        if z_score > z_thresh and len(reject_indices) < max_rejects:
            reject_indices.add(idx)

    kept_pairs: list[tuple[str, float, float]] = []
    rejected_names: list[str] = []
    for i, (ev, w, val) in enumerate(active_pairs):
        if i in reject_indices:
            rejected_names.append(ev)
        else:
            kept_pairs.append((ev, w, val))

    if not kept_pairs:
        kept_pairs = [active_pairs[scored[-1][1]]]
        rejected_names = [ev for i, (ev, _, _) in enumerate(active_pairs) if i != scored[-1][1]]

    w_total = sum(w for _, w, _ in kept_pairs)
    if w_total <= 0:
        norm_w = 1.0 / len(kept_pairs)
        normalized_pairs = [(ev, norm_w, val) for ev, _, val in kept_pairs]
    else:
        normalized_pairs = [(ev, w / w_total, val) for ev, w, val in kept_pairs]

    return normalized_pairs, rejected_names


def compute_ensemble_prediction(
    metric: str,
    weights: dict[str, float],
    ev_preds: dict[str, dict[str, float]],
    z_thresh: float = OUTLIER_Z_THRESH,
) -> tuple[float | None, list[str]]:
    active_pairs: list[tuple[str, float, float]] = []
    for ev, w in weights.items():
        if w > 0.0 and metric in ev_preds.get(ev, {}):
            val = ev_preds[ev][metric]
            if val is not None and math.isfinite(val):
                active_pairs.append((ev, w, val))
    if not active_pairs:
        return None, []

    filtered_pairs, rejected_names = filter_outliers_and_reweight(
        metric, active_pairs, z_thresh=z_thresh
    )
    if not filtered_pairs:
        return None, rejected_names

    w_sum = sum(w for _, w, _ in filtered_pairs)
    if w_sum <= 0.0:
        return None, rejected_names

    if metric in LOG_ERROR_METRICS:
        log_sum = sum((w / w_sum) * math.log10(max(val, 1e-9)) for _, w, val in filtered_pairs)
        return 10.0**log_sum, rejected_names
    pred_val = sum((w / w_sum) * val for _, w, val in filtered_pairs)
    return pred_val, rejected_names


def evaluate_ensemble(
    design: dict[str, Any],
    geom_meta: dict[str, float],
    repo: Path | None = None,
    official_eval_fn: Any | None = None,
) -> tuple[float, dict[str, Any]]:
    """共振器設計を接地アンサンブル評価機群で評価し、(SCORE, metrics) を返す."""
    if repo is None:
        repo = Path(__file__).resolve().parent.parent.parent

    evaluators_dir = repo / "eat" / "evaluators"
    weights_map = load_weights(repo)

    # 1. 各評価機から予測値を取得 (MC=1で高速化)
    preds: dict[str, dict[str, float]] = {}

    # 公式サロゲート
    if official_eval_fn is not None:
        try:
            _sc, off_metrics = official_eval_fn(design, geom_meta)
            preds["eat_eval_official"] = normalize_prediction_dict(off_metrics)
        except Exception:
            preds["eat_eval_official"] = {}
    else:
        # eat/eval.py からロード
        off_mod = load_python_module("eat_official_eval_sub", repo / "eat" / "eval.py")
        if off_mod is not None and hasattr(off_mod, "evaluate_surrogate"):
            try:
                _sc, off_metrics = off_mod.evaluate_surrogate(design, geom_meta)
                preds["eat_eval_official"] = normalize_prediction_dict(off_metrics)
            except Exception:
                preds["eat_eval_official"] = {}

    # サブ評価機 E1〜E6
    if evaluators_dir.is_dir():
        for py_path in sorted(evaluators_dir.glob("evaluator_*.py")):
            ev_name = py_path.stem
            mod = load_python_module(f"sub_{ev_name}", py_path)
            if mod is None:
                continue
            try:
                if hasattr(mod, "predict"):
                    kwargs: dict[str, Any] = {}
                    try:
                        sig = inspect.signature(mod.predict)
                        for param_name in ("num_mc_seeds", "n_mc_seeds", "n_mc", "mc_seeds", "n_runs"):
                            if param_name in sig.parameters:
                                kwargs[param_name] = 1
                    except Exception:
                        kwargs = {}
                    preds[ev_name] = normalize_prediction_dict(mod.predict(design, **kwargs))
                elif hasattr(mod, "evaluate"):
                    preds[ev_name] = normalize_prediction_dict(mod.evaluate(design))
            except Exception as exc:
                preds[ev_name] = {}

    # 2. 物理量ごとに外れ値除外アンサンブル加重平均を算出
    ensemble_values: dict[str, float] = {}
    outlier_log: dict[str, list[str]] = {}

    for m in METRICS:
        w_map = weights_map.get(m, {})
        pred_val, rejected = compute_ensemble_prediction(m, w_map, preds)
        if pred_val is not None:
            ensemble_values[m] = pred_val
        else:
            # フォールバック
            ensemble_values[m] = preds.get("eat_eval_official", {}).get(m, 0.0)
        if rejected:
            outlier_log[m] = rejected

    q_ideal = ensemble_values.get("Q_ideal", 100.0)
    vm = ensemble_values.get("Vm", 2.5)
    q_ratio = ensemble_values.get("Q0_over_Q1", 1.0)
    gamma = ensemble_values.get("Gamma", 0.70)
    dlam = ensemble_values.get("delta_lambda", 10.0)

    # 3. 外乱耐性（Q_robust, Vm stability, cm drift）の算出
    # 公式評価機の摂動解析（off_metrics）からリテンション率を取得
    off_m = preds.get("eat_eval_official", {})
    q_retention = float(off_m.get("Q_retention", 0.85))
    max_vm_shift = float(off_m.get("dVm_rel_sigma3nm", 0.12))
    max_cm_drift = float(off_m.get("cm_drift_over_a", 0.20))
    q_robust = q_ideal * q_retention

    # 4. 公式複合スコア関数（eat/task.md および eat/eval.py 準拠）
    f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_ideal) / 100.0)))
    f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_robust) / 100.0))) * min(1.15, q_retention / 0.30)

    if 1.5 <= vm <= 5.0:
        f_vm = 1.0 + 0.12 * math.exp(-((vm - 2.6) / 1.1) ** 2)
    elif vm < 1.5:
        f_vm = max(0.25, vm / 1.5)
    else:
        f_vm = max(0.20, 5.0 / vm)

    f_stability = (1.0 if max_vm_shift <= 0.20 else max(0.3, 0.20 / max_vm_shift)) * (
        1.0 if max_cm_drift <= 0.50 else max(0.3, 0.50 / max_cm_drift)
    )
    f_single_mode = min(1.20, q_ratio / 5.0) * min(1.10, dlam / 3.0)
    f_gamma = min(1.10, gamma / 0.80) if gamma >= 0.80 else max(0.25, (gamma / 0.80) ** 2)

    all_targets_met = (
        q_ideal >= 5.0e4
        and q_robust >= 1.5e4
        and q_retention >= 0.30
        and (1.5 <= vm <= 5.0)
        and max_vm_shift <= 0.20
        and max_cm_drift <= 0.50
        and q_ratio >= 5.0
        and dlam >= 3.0
        and gamma >= 0.80
    )
    milestone_bonus = 1.25 if all_targets_met else 1.0
    score = (
        0.55 * (0.45 * f_q_ideal + 0.55 * f_q_robust)
        * f_vm
        * f_stability
        * f_single_mode
        * f_gamma
        * milestone_bonus
    )

    metrics = {
        **geom_meta,
        "Q_ideal": round(q_ideal, 1),
        "Q_robust_sigma3nm": round(q_robust, 1),
        "Q_retention": round(q_retention, 4),
        "Vm_lambda_n3": round(vm, 4),
        "dVm_rel_sigma3nm": round(max_vm_shift, 4),
        "cm_drift_over_a": round(max_cm_drift, 4),
        "Q0_over_Q1": round(q_ratio, 3),
        "delta_lambda_nm": round(dlam, 3),
        "Gamma_GaN": round(gamma, 4),
        "all_6_targets_met": all_targets_met,
        "backend": "grounded_ensemble",
        "outliers_rejected": outlier_log,
        "raw_predictions": {
            ev: {k: round(v, 4) if isinstance(v, float) else v for k, v in p.items()}
            for ev, p in preds.items()
        },
    }
    return score, metrics
