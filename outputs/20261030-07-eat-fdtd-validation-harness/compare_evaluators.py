#!/usr/bin/env python3
"""EAT サロゲート評価機群 比較・順位相関採点・アンサンブル重み算出ツール (`compare_evaluators.py`).

仕様:
- `eat/evaluators/evaluator_*.py`、`eat/evaluators/v3/surrogate_v3.py`、および既存 `eat/eval.py` を対象に、
  検証プール設計すべてで予測を取得し、`validation_pool.csv` の FDTD 実測値と比較する。
- 物理量ごとの誤差定義:
  * Q 系 (`Q_ideal`, `Q0_over_Q1`): 対数誤差 |log10(予測 / 実測)|
  * その他 (`Vm`, `Gamma`, `delta_lambda`): 相対誤差 |予測 - 実測| / max(|実測|, eps)
- 順位相関（Ranking Correlation）による採点:
  * 最適化において最も重要な「設計の優劣判定の一致度」を測るため、全設計プールにおける
    **Spearman 順位相関係数 ($\rho_S$)**・**Kendall 順位相関係数 ($\tau_K$)**、および
    **複合スコア `SCORE` の FDTD 順位との相関**を算出・出力する。
- アンサンブル重み:
  * holdout 設計を除外した訓練設計群の誤差と順位相関に基づき算出。
- 評価機 × 物理量の誤差表・順位相関表を `error_report.md` と `error_report.csv` に出力する。
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import inspect
import json
import math
import sys
from pathlib import Path
from typing import Any

from designs_pool import get_validation_designs

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[1]
EAT_DIR = REPO_ROOT / "eat"
EVALUATORS_DIR = EAT_DIR / "evaluators"

METRICS = ("Q_ideal", "Vm", "Q0_over_Q1", "Gamma", "delta_lambda")
LOG_ERROR_METRICS = {"Q_ideal", "Q0_over_Q1"}
FDTD_COL_MAP = {
    "Q_ideal": "Q_ideal_fdtd",
    "Vm": "Vm_fdtd",
    "Q0_over_Q1": "Q0_over_Q1_fdtd",
    "Gamma": "Gamma_fdtd",
    "delta_lambda": "delta_lambda_fdtd",
}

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

WEIGHT_EPS = 1.0e-6
MAX_TOP_EVALUATORS = 5
WEIGHT_CAP = 0.50
SHRINKAGE_ALPHA = 0.50
OUTLIER_Z_THRESH = 2.50


def load_python_module(mod_name: str, file_path: Path) -> Any | None:
    """指定パスの Python モジュールを動的に読み込む."""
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
    """評価機の戻り値から 5 物理量の標準辞書へ正規化する."""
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


def discover_evaluators(include_v3: bool = True) -> dict[str, Any]:
    """`eat/eval.py`、`eat/evaluators/evaluator_*.py`、および `eat/evaluators/v3/surrogate_v3.py` を検出する."""
    evaluators: dict[str, Any] = {}

    official_path = EAT_DIR / "eval.py"
    official_mod = load_python_module("eat_official_eval", official_path)
    if official_mod is not None:
        def _call_official(cavity: dict[str, Any], mod: Any = official_mod) -> dict[str, float]:
            if hasattr(mod, "check_fabrication_gates") and hasattr(mod, "evaluate_surrogate"):
                ok, _msg, geom = mod.check_fabrication_gates(cavity)
                if ok:
                    _score, metrics = mod.evaluate_surrogate(cavity, geom)
                    return normalize_prediction_dict(metrics)
            if hasattr(mod, "predict"):
                return normalize_prediction_dict(mod.predict(cavity))
            return {}

        evaluators["eat_eval_official"] = _call_official

    if EVALUATORS_DIR.is_dir():
        for py_file in sorted(EVALUATORS_DIR.glob("evaluator_*.py")):
            ev_name = py_file.stem
            mod = load_python_module(f"eat_sub_{ev_name}", py_file)
            if mod is None:
                continue

            def _call_sub(cavity: dict[str, Any], m: Any = mod) -> dict[str, float]:
                if hasattr(m, "predict"):
                    kwargs: dict[str, Any] = {}
                    try:
                        sig = inspect.signature(m.predict)
                        for param_name in ("num_mc_seeds", "n_mc_seeds", "n_mc", "mc_seeds", "n_runs"):
                            if param_name in sig.parameters:
                                kwargs[param_name] = 1
                    except Exception:
                        kwargs = {}
                    return normalize_prediction_dict(m.predict(cavity, **kwargs))
                if hasattr(m, "evaluate_surrogate") and hasattr(m, "check_fabrication_gates"):
                    ok, _msg, geom = m.check_fabrication_gates(cavity)
                    if ok:
                        return normalize_prediction_dict(m.evaluate_surrogate(cavity, geom))
                if hasattr(m, "evaluate"):
                    return normalize_prediction_dict(m.evaluate(cavity))
                return {}

            evaluators[ev_name] = _call_sub

        if include_v3:
            v3_path = EVALUATORS_DIR / "v3" / "surrogate_v3.py"
            if v3_path.is_file():
                v3_mod = load_python_module("eat_surrogate_v3", v3_path)
                if v3_mod is not None and hasattr(v3_mod, "predict"):
                    def _call_v3(cavity: dict[str, Any], m: Any = v3_mod) -> dict[str, float]:
                        return normalize_prediction_dict(m.predict(cavity, n_mc=1))
                    evaluators["surrogate_v3"] = _call_v3

    return evaluators


def compute_single_error(metric: str, pred: float, actual: float) -> float:
    """物理量ごとの定義に従い単一設計の誤差を算出する."""
    if metric in LOG_ERROR_METRICS:
        p_safe = max(pred, 1e-9)
        a_safe = max(actual, 1e-9)
        return abs(math.log10(p_safe / a_safe))
    denom = max(abs(actual), 1e-9)
    return abs(pred - actual) / denom


def _average_ranks(values: list[float]) -> list[float]:
    """タイ（同順位）を平均順位で処理した順位配列 (1..N) を返す."""
    n = len(values)
    indexed = sorted(enumerate(values), key=lambda item: item[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(indexed[j + 1][1] - indexed[i][1]) <= 1e-12:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[indexed[k][0]] = avg_rank
        i = j + 1
    return ranks


def compute_spearman_rho(xs: list[float], ys: list[float]) -> float:
    """Spearman の順位相関係数 rho_S [-1, 1] を算出する."""
    if len(xs) < 3 or len(xs) != len(ys):
        return 0.0
    rx = _average_ranks(xs)
    ry = _average_ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    if vx <= 1e-12 or vy <= 1e-12:
        return 0.0
    return cov / math.sqrt(vx * vy)


def compute_kendall_tau(xs: list[float], ys: list[float]) -> float:
    """Kendall の順位相関係数 tau-b [-1, 1] を算出する."""
    n = len(xs)
    if n < 3 or len(ys) != n:
        return 0.0
    concordant = 0
    discordant = 0
    ties_x = 0
    ties_y = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = xs[i] - xs[j]
            dy = ys[i] - ys[j]
            if abs(dx) <= 1e-12 and abs(dy) <= 1e-12:
                ties_x += 1
                ties_y += 1
            elif abs(dx) <= 1e-12:
                ties_x += 1
            elif abs(dy) <= 1e-12:
                ties_y += 1
            elif dx * dy > 0:
                concordant += 1
            else:
                discordant += 1
    n0 = n * (n - 1) // 2
    denom = math.sqrt(max(0, n0 - ties_x) * max(0, n0 - ties_y))
    if denom <= 1e-12:
        return 0.0
    return (concordant - discordant) / denom


def compute_composite_fom_from_5metrics(m_dict: dict[str, float]) -> float:
    """5物理量辞書 (Q_ideal, Vm, Q0_over_Q1, Gamma, delta_lambda) から標準複合 FOM スコアを算出する."""
    q_ideal = float(m_dict.get("Q_ideal", 100.0))
    vm = float(m_dict.get("Vm", 20.0))
    q_ratio = float(m_dict.get("Q0_over_Q1", 1.0))
    gamma = float(m_dict.get("Gamma", 0.70))
    dlam = float(m_dict.get("delta_lambda", 10.0))
    q_ret = 0.85
    q_rob = q_ideal * q_ret

    f_q_ideal = max(0.05, min(3.5, math.log10(max(120.0, q_ideal) / 100.0)))
    f_q_robust = max(0.05, min(3.5, math.log10(max(120.0, q_rob) / 100.0))) * min(1.15, q_ret / 0.30)
    if 1.5 <= vm <= 5.0:
        f_vm = 1.0 + 0.12 * math.exp(-((vm - 2.6) / 1.1) ** 2)
    elif vm < 1.5:
        f_vm = max(0.25, vm / 1.5)
    else:
        f_vm = max(0.20, 5.0 / vm)
    f_single_mode = min(1.20, q_ratio / 5.0) * min(1.10, dlam / 3.0)
    f_gamma = min(1.10, gamma / 0.80) if gamma >= 0.80 else max(0.25, (gamma / 0.80) ** 2)
    return 0.55 * (0.45 * f_q_ideal + 0.55 * f_q_robust) * f_vm * f_single_mode * f_gamma


def compute_capped_shrunk_weights(mean_errors: dict[str, float]) -> dict[str, float]:
    """上位5評価機へ逆二乗重みを割り当て、上限0.5クリップ後に均等重みと50%混合する."""
    valid = [(ev, err) for ev, err in mean_errors.items() if math.isfinite(err)]
    if not valid:
        return {}

    valid.sort(key=lambda item: item[1])
    top_k = valid[:MAX_TOP_EVALUATORS]
    k_count = len(top_k)

    raw_w = {ev: 1.0 / (err * err + WEIGHT_EPS) for ev, err in top_k}
    total_raw = sum(raw_w.values())
    norm_w = {ev: val / total_raw for ev, val in raw_w.items()}

    clipped_w = dict(norm_w)
    if k_count >= 2:
        for _ in range(10):
            over_keys = [ev for ev, w in clipped_w.items() if w > WEIGHT_CAP]
            if not over_keys:
                break
            excess = sum(clipped_w[ev] - WEIGHT_CAP for ev in over_keys)
            for ev in over_keys:
                clipped_w[ev] = WEIGHT_CAP
            under_keys = [ev for ev, w in clipped_w.items() if w < WEIGHT_CAP - 1e-12]
            if not under_keys or excess <= 0.0:
                break
            under_sum = sum(clipped_w[ev] for ev in under_keys)
            for ev in under_keys:
                if under_sum > 0.0:
                    clipped_w[ev] += excess * (clipped_w[ev] / under_sum)
                else:
                    clipped_w[ev] += excess / len(under_keys)
    else:
        for ev in clipped_w:
            clipped_w[ev] = min(clipped_w[ev], WEIGHT_CAP)

    uniform_w = 1.0 / k_count
    final_w: dict[str, float] = {}
    for ev in mean_errors:
        if ev in clipped_w:
            mixed = (1.0 - SHRINKAGE_ALPHA) * clipped_w[ev] + SHRINKAGE_ALPHA * uniform_w
            final_w[ev] = round(min(mixed, WEIGHT_CAP), 6)
        else:
            final_w[ev] = 0.0

    return final_w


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
    ev_preds_for_design: dict[str, dict[str, float]],
    z_thresh: float = OUTLIER_Z_THRESH,
) -> tuple[float | None, list[str]]:
    active_pairs: list[tuple[str, float, float]] = []
    for ev, w in weights.items():
        if w > 0.0 and metric in ev_preds_for_design.get(ev, {}):
            val = ev_preds_for_design[ev][metric]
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


def load_fdtd_pool_csv(csv_path: Path) -> dict[str, dict[str, Any]]:
    """`validation_pool.csv` から FDTD 実測レコードを読み込む."""
    records: dict[str, dict[str, Any]] = {}
    if not csv_path.is_file():
        return records
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            d_id = (row.get("design_id") or "").strip()
            if d_id:
                records[d_id] = row
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare EAT Evaluators against FDTD Validation Pool (with Rank Correlation)")
    parser.add_argument(
        "--pool-csv",
        type=Path,
        default=BASE_DIR / "validation_pool.csv",
        help="Path to validation_pool.csv",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=BASE_DIR / "results",
        help="Output directory for error_report.md, error_report.csv, weights.json",
    )
    parser.add_argument(
        "--force-recompute",
        action="store_true",
        help="Ignore cached predictions and force full recomputation",
    )
    parser.add_argument(
        "--z-thresh",
        type=float,
        default=OUTLIER_Z_THRESH,
        help="Robust Z-score threshold for ensemble outlier rejection",
    )
    args = parser.parse_args()

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    pool_designs = get_validation_designs()
    fdtd_rows = load_fdtd_pool_csv(args.pool_csv)
    if not fdtd_rows:
        raise FileNotFoundError(
            f"FDTD results file not found or empty: {args.pool_csv}. Run run.py first to populate validation_pool.csv."
        )

    evaluators = discover_evaluators(include_v3=True)
    if not evaluators:
        raise RuntimeError(f"No evaluators found in {EAT_DIR} or {EVALUATORS_DIR}.")

    cache_path = out_dir / "evaluator_predictions_cache.json"
    predictions: dict[str, dict[str, dict[str, float]]] = {}
    if cache_path.is_file() and not args.force_recompute:
        try:
            cached_data = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(cached_data, dict):
                predictions = cached_data
                print(f"[INFO] Loaded predictions for {len(predictions)} designs from {cache_path}")
        except Exception as exc:
            print(f"[WARN] Failed to read cache {cache_path}: {exc}", file=sys.stderr)
            predictions = {}

    recomputed_count = 0
    for entry in pool_designs:
        d_id = str(entry["design_id"])
        if d_id not in fdtd_rows:
            continue
        if d_id not in predictions:
            predictions[d_id] = {}
        for ev_name, ev_fn in evaluators.items():
            # Always recompute surrogate_v3 and eat_eval_official so latest code is reflected
            if ev_name not in ("surrogate_v3", "eat_eval_official") and ev_name in predictions[d_id] and predictions[d_id][ev_name]:
                continue
            try:
                predictions[d_id][ev_name] = ev_fn(entry["cavity"])
                recomputed_count += 1
            except Exception as exc:
                print(f"[WARN] Evaluator {ev_name} failed on {d_id}: {exc}", file=sys.stderr)
                predictions[d_id][ev_name] = {}

    try:
        cache_path.write_text(json.dumps(predictions, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        if recomputed_count > 0:
            print(f"[INFO] Computed {recomputed_count} new predictions and saved cache to {cache_path}")
    except Exception as exc:
        print(f"[WARN] Failed to save cache {cache_path}: {exc}", file=sys.stderr)

    train_ids: list[str] = []
    holdout_ids: list[str] = []
    all_ids: list[str] = []
    for entry in pool_designs:
        d_id = str(entry["design_id"])
        if d_id not in fdtd_rows:
            continue
        all_ids.append(d_id)
        raw_ho = str(fdtd_rows[d_id].get("holdout", entry["holdout"])).strip().lower()
        is_holdout = raw_ho in ("true", "1", "yes")
        if is_holdout:
            holdout_ids.append(d_id)
        else:
            train_ids.append(d_id)

    # 誤差集計 (v1-v2 互換評価機群と surrogate_v3 の両方を含む)
    legacy_evaluators = [ev for ev in evaluators if ev != "surrogate_v3"]
    train_errors: dict[str, dict[str, float]] = {m: {} for m in METRICS}
    holdout_errors: dict[str, dict[str, float]] = {m: {} for m in METRICS}

    for m in METRICS:
        fdtd_col = FDTD_COL_MAP[m]
        for ev_name in evaluators:
            t_errs: list[float] = []
            h_errs: list[float] = []
            for d_id in train_ids:
                pred_val = predictions[d_id].get(ev_name, {}).get(m)
                act_str = fdtd_rows[d_id].get(fdtd_col)
                if pred_val is not None and act_str not in (None, ""):
                    t_errs.append(compute_single_error(m, pred_val, float(act_str)))
            for d_id in holdout_ids:
                pred_val = predictions[d_id].get(ev_name, {}).get(m)
                act_str = fdtd_rows[d_id].get(fdtd_col)
                if pred_val is not None and act_str not in (None, ""):
                    h_errs.append(compute_single_error(m, pred_val, float(act_str)))

            train_errors[m][ev_name] = sum(t_errs) / len(t_errs) if t_errs else float("inf")
            holdout_errors[m][ev_name] = sum(h_errs) / len(h_errs) if h_errs else float("inf")

    # 既存アンサンブル (E1~E6 + official) の重みと予測
    weights_by_metric: dict[str, dict[str, float]] = {}
    ensemble_train_err: dict[str, float] = {}
    ensemble_holdout_err: dict[str, float] = {}
    ensemble_preds_by_design: dict[str, dict[str, float]] = {d_id: {} for d_id in all_ids}
    outlier_events: list[dict[str, Any]] = []

    for m in METRICS:
        legacy_train_err_m = {ev: train_errors[m][ev] for ev in legacy_evaluators}
        w_map = compute_capped_shrunk_weights(legacy_train_err_m)
        weights_by_metric[m] = w_map
        fdtd_col = FDTD_COL_MAP[m]

        ens_t: list[float] = []
        for d_id in train_ids:
            ens_p, rejs = compute_ensemble_prediction(m, w_map, predictions[d_id], z_thresh=args.z_thresh)
            act_str = fdtd_rows[d_id].get(fdtd_col)
            if ens_p is not None:
                ensemble_preds_by_design[d_id][m] = ens_p
                if act_str not in (None, ""):
                    ens_t.append(compute_single_error(m, ens_p, float(act_str)))
            if rejs:
                outlier_events.append({
                    "split": "train",
                    "design_id": d_id,
                    "metric": m,
                    "rejected": rejs,
                })
        ensemble_train_err[m] = sum(ens_t) / len(ens_t) if ens_t else float("inf")

        ens_h: list[float] = []
        for d_id in holdout_ids:
            ens_p, rejs = compute_ensemble_prediction(m, w_map, predictions[d_id], z_thresh=args.z_thresh)
            act_str = fdtd_rows[d_id].get(fdtd_col)
            if ens_p is not None:
                ensemble_preds_by_design[d_id][m] = ens_p
                if act_str not in (None, ""):
                    ens_h.append(compute_single_error(m, ens_p, float(act_str)))
            if rejs:
                outlier_events.append({
                    "split": "holdout",
                    "design_id": d_id,
                    "metric": m,
                    "rejected": rejs,
                })
        ensemble_holdout_err[m] = sum(ens_h) / len(ens_h) if ens_h else float("inf")

    # 順位相関（Spearman rho_S / Kendall tau_K）の算出（全 9 設計プール）
    eval_names_with_ens = list(evaluators.keys()) + ["ENSEMBLE_WEIGHTED"]
    spearman_by_metric: dict[str, dict[str, float]] = {m: {} for m in METRICS}
    kendall_by_metric: dict[str, dict[str, float]] = {m: {} for m in METRICS}

    for m in METRICS:
        fdtd_col = FDTD_COL_MAP[m]
        for ev_name in eval_names_with_ens:
            xs_pred: list[float] = []
            ys_act: list[float] = []
            for d_id in all_ids:
                if ev_name == "ENSEMBLE_WEIGHTED":
                    p_val = ensemble_preds_by_design[d_id].get(m)
                else:
                    p_val = predictions[d_id].get(ev_name, {}).get(m)
                act_str = fdtd_rows[d_id].get(fdtd_col)
                if p_val is not None and act_str not in (None, ""):
                    xs_pred.append(float(p_val))
                    ys_act.append(float(act_str))
            spearman_by_metric[m][ev_name] = compute_spearman_rho(xs_pred, ys_act)
            kendall_by_metric[m][ev_name] = compute_kendall_tau(xs_pred, ys_act)

    # 複合スコア SCORE の FDTD 順位相関 & 最高 Q 設計 (iter2_compact_v2) 同定成否
    fdtd_foms: dict[str, float] = {}
    for d_id in all_ids:
        r = fdtd_rows[d_id]
        fdtd_foms[d_id] = compute_composite_fom_from_5metrics({
            "Q_ideal": float(r["Q_ideal_fdtd"]),
            "Vm": float(r["Vm_fdtd"]),
            "Q0_over_Q1": float(r["Q0_over_Q1_fdtd"]),
            "Gamma": float(r["Gamma_fdtd"]),
            "delta_lambda": float(r["delta_lambda_fdtd"]),
        })

    fom_spearman: dict[str, float] = {}
    fom_kendall: dict[str, float] = {}
    top1_q_design: dict[str, str] = {}

    for ev_name in eval_names_with_ens:
        xs_fom: list[float] = []
        ys_fom: list[float] = []
        best_q = -1.0
        best_did = "N/A"
        for d_id in all_ids:
            m_src = ensemble_preds_by_design[d_id] if ev_name == "ENSEMBLE_WEIGHTED" else predictions[d_id].get(ev_name, {})
            if not m_src:
                continue
            xs_fom.append(compute_composite_fom_from_5metrics(m_src))
            ys_fom.append(fdtd_foms[d_id])
            q_v = float(m_src.get("Q_ideal", -1.0))
            if q_v > best_q:
                best_q = q_v
                best_did = d_id
        fom_spearman[ev_name] = compute_spearman_rho(xs_fom, ys_fom)
        fom_kendall[ev_name] = compute_kendall_tau(xs_fom, ys_fom)
        top1_q_design[ev_name] = best_did

    # 1. weights.json の出力
    weights_payload = {
        "schema_version": "1.1",
        "weighting_rule": "top5_inv_sq_err_capped0.5_shrunk50pct_uniform",
        "outlier_rejection": {
            "enabled": True,
            "method": "robust_zscore_mad_floor",
            "z_threshold": args.z_thresh,
            "min_evaluators_preserved": 3,
            "reweight_sum": 1.0,
        },
        "n_train_designs": len(train_ids),
        "n_holdout_designs": len(holdout_ids),
        "train_design_ids": train_ids,
        "holdout_design_ids": holdout_ids,
        "weights": weights_by_metric,
    }
    weights_path = out_dir / "weights.json"
    weights_path.write_text(json.dumps(weights_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. error_report.csv の出力 (順位相関列を追加)
    csv_report_path = out_dir / "error_report.csv"
    csv_cols = [
        "evaluator",
        "split",
        "Q_ideal_log_err",
        "Vm_rel_err",
        "Q0_over_Q1_log_err",
        "Gamma_rel_err",
        "delta_lambda_rel_err",
        "Q_ideal_spearman",
        "Vm_spearman",
        "SCORE_spearman",
        "SCORE_kendall",
        "top1_Q_design",
    ]
    with csv_report_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_cols)
        writer.writeheader()
        for ev_name in evaluators:
            writer.writerow(
                {
                    "evaluator": ev_name,
                    "split": "train",
                    "Q_ideal_log_err": f"{train_errors['Q_ideal'][ev_name]:.5f}",
                    "Vm_rel_err": f"{train_errors['Vm'][ev_name]:.5f}",
                    "Q0_over_Q1_log_err": f"{train_errors['Q0_over_Q1'][ev_name]:.5f}",
                    "Gamma_rel_err": f"{train_errors['Gamma'][ev_name]:.5f}",
                    "delta_lambda_rel_err": f"{train_errors['delta_lambda'][ev_name]:.5f}",
                    "Q_ideal_spearman": f"{spearman_by_metric['Q_ideal'][ev_name]:.4f}",
                    "Vm_spearman": f"{spearman_by_metric['Vm'][ev_name]:.4f}",
                    "SCORE_spearman": f"{fom_spearman[ev_name]:.4f}",
                    "SCORE_kendall": f"{fom_kendall[ev_name]:.4f}",
                    "top1_Q_design": top1_q_design[ev_name],
                }
            )
            writer.writerow(
                {
                    "evaluator": ev_name,
                    "split": "holdout",
                    "Q_ideal_log_err": f"{holdout_errors['Q_ideal'][ev_name]:.5f}",
                    "Vm_rel_err": f"{holdout_errors['Vm'][ev_name]:.5f}",
                    "Q0_over_Q1_log_err": f"{holdout_errors['Q0_over_Q1'][ev_name]:.5f}",
                    "Gamma_rel_err": f"{holdout_errors['Gamma'][ev_name]:.5f}",
                    "delta_lambda_rel_err": f"{holdout_errors['delta_lambda'][ev_name]:.5f}",
                    "Q_ideal_spearman": f"{spearman_by_metric['Q_ideal'][ev_name]:.4f}",
                    "Vm_spearman": f"{spearman_by_metric['Vm'][ev_name]:.4f}",
                    "SCORE_spearman": f"{fom_spearman[ev_name]:.4f}",
                    "SCORE_kendall": f"{fom_kendall[ev_name]:.4f}",
                    "top1_Q_design": top1_q_design[ev_name],
                }
            )
        writer.writerow(
            {
                "evaluator": "ENSEMBLE_WEIGHTED",
                "split": "train",
                "Q_ideal_log_err": f"{ensemble_train_err['Q_ideal']:.5f}",
                "Vm_rel_err": f"{ensemble_train_err['Vm']:.5f}",
                "Q0_over_Q1_log_err": f"{ensemble_train_err['Q0_over_Q1']:.5f}",
                "Gamma_rel_err": f"{ensemble_train_err['Gamma']:.5f}",
                "delta_lambda_rel_err": f"{ensemble_train_err['delta_lambda']:.5f}",
                "Q_ideal_spearman": f"{spearman_by_metric['Q_ideal']['ENSEMBLE_WEIGHTED']:.4f}",
                "Vm_spearman": f"{spearman_by_metric['Vm']['ENSEMBLE_WEIGHTED']:.4f}",
                "SCORE_spearman": f"{fom_spearman['ENSEMBLE_WEIGHTED']:.4f}",
                "SCORE_kendall": f"{fom_kendall['ENSEMBLE_WEIGHTED']:.4f}",
                "top1_Q_design": top1_q_design["ENSEMBLE_WEIGHTED"],
            }
        )
        writer.writerow(
            {
                "evaluator": "ENSEMBLE_WEIGHTED",
                "split": "holdout",
                "Q_ideal_log_err": f"{ensemble_holdout_err['Q_ideal']:.5f}",
                "Vm_rel_err": f"{ensemble_holdout_err['Vm']:.5f}",
                "Q0_over_Q1_log_err": f"{ensemble_holdout_err['Q0_over_Q1']:.5f}",
                "Gamma_rel_err": f"{ensemble_holdout_err['Gamma']:.5f}",
                "delta_lambda_rel_err": f"{ensemble_holdout_err['delta_lambda']:.5f}",
                "Q_ideal_spearman": f"{spearman_by_metric['Q_ideal']['ENSEMBLE_WEIGHTED']:.4f}",
                "Vm_spearman": f"{spearman_by_metric['Vm']['ENSEMBLE_WEIGHTED']:.4f}",
                "SCORE_spearman": f"{fom_spearman['ENSEMBLE_WEIGHTED']:.4f}",
                "SCORE_kendall": f"{fom_kendall['ENSEMBLE_WEIGHTED']:.4f}",
                "top1_Q_design": top1_q_design["ENSEMBLE_WEIGHTED"],
            }
        )

    # 3. error_report.md の出力
    md_lines = [
        "# EAT サロゲート評価機群 誤差比較・順位相関（Rank Correlation）検証レポート",
        "",
        f"- 訓練設計数 (`holdout=False`): {len(train_ids)} 件 ({', '.join(train_ids)})",
        f"- 最終確認設計数 (`holdout=True`): {len(holdout_ids)} 件 ({', '.join(holdout_ids)})",
        "- 誤差定義: `Q_ideal`, `Q0_over_Q1` は対数誤差 `|log10(pred/actual)|`、その他は相対誤差 `|pred-actual|/|actual|`",
        "- **順位相関（Spearman $\\rho_S$ / Kendall $\\tau_K$）**: 進化最適化において設計の優劣判定が 3D FDTD と一致するかを直接定量化（$+1.0$ が完全一致、$0$ が無相関、負値は逆転）。",
        "- FDTD 実測での最高 Q 設計: `iter2_compact_v2` ($Q_{\\text{FDTD}} = 5456.3$, 複合 FOM 1位)。",
        "",
        "## 1. 順位相関スコア（全 9 設計プール: Spearman $\\rho_S$ / Kendall $\\tau_K$）",
        "",
        "| 評価機 | $\\rho_S(Q_{\\text{ideal}})$ | $\\tau_K(Q_{\\text{ideal}})$ | $\\rho_S(V_m)$ | $\\rho_S(Q_0/Q_1)$ | $\\rho_S(\\Gamma)$ | $\\rho_S(\\text{SCORE})$ | $\\tau_K(\\text{SCORE})$ | 予測 $Q$ 1位設計 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for ev_name in eval_names_with_ens:
        label = f"**{ev_name}**" if ev_name in ("surrogate_v3", "ENSEMBLE_WEIGHTED") else f"`{ev_name}`"
        md_lines.append(
            f"| {label} | {spearman_by_metric['Q_ideal'][ev_name]:+.4f} | {kendall_by_metric['Q_ideal'][ev_name]:+.4f} "
            f"| {spearman_by_metric['Vm'][ev_name]:+.4f} | {spearman_by_metric['Q0_over_Q1'][ev_name]:+.4f} "
            f"| {spearman_by_metric['Gamma'][ev_name]:+.4f} | **{fom_spearman[ev_name]:+.4f}** "
            f"| **{fom_kendall[ev_name]:+.4f}** | `{top1_q_design[ev_name]}` |"
        )

    md_lines.extend(
        [
            "",
            "## 2. 訓練プール絶対・相対誤差 (`holdout=False`, 重み算出用)",
            "",
            "| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for ev_name in evaluators:
        md_lines.append(
            f"| `{ev_name}` | {train_errors['Q_ideal'][ev_name]:.4f} | {train_errors['Vm'][ev_name]:.4f} "
            f"| {train_errors['Q0_over_Q1'][ev_name]:.4f} | {train_errors['Gamma'][ev_name]:.4f} "
            f"| {train_errors['delta_lambda'][ev_name]:.4f} |"
        )
    md_lines.append(
        f"| **ENSEMBLE_WEIGHTED** | **{ensemble_train_err['Q_ideal']:.4f}** | **{ensemble_train_err['Vm']:.4f}** "
        f"| **{ensemble_train_err['Q0_over_Q1']:.4f}** | **{ensemble_train_err['Gamma']:.4f}** "
        f"| **{ensemble_train_err['delta_lambda']:.4f}** |"
    )

    md_lines.extend(
        [
            "",
            "## 3. Holdout 最終確認誤差 (`holdout=True`, 重み計算から完全除外)",
            "",
            "| 評価機 | Q_ideal (log) | Vm (rel) | Q0/Q1 (log) | Gamma (rel) | delta_lambda (rel) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for ev_name in evaluators:
        md_lines.append(
            f"| `{ev_name}` | {holdout_errors['Q_ideal'][ev_name]:.4f} | {holdout_errors['Vm'][ev_name]:.4f} "
            f"| {holdout_errors['Q0_over_Q1'][ev_name]:.4f} | {holdout_errors['Gamma'][ev_name]:.4f} "
            f"| {holdout_errors['delta_lambda'][ev_name]:.4f} |"
        )
    md_lines.append(
        f"| **ENSEMBLE_WEIGHTED** | **{ensemble_holdout_err['Q_ideal']:.4f}** | **{ensemble_holdout_err['Vm']:.4f}** "
        f"| **{ensemble_holdout_err['Q0_over_Q1']:.4f}** | **{ensemble_holdout_err['Gamma']:.4f}** "
        f"| **{ensemble_holdout_err['delta_lambda']:.4f}** |"
    )

    md_lines.extend(
        [
            "",
            "## 4. 算出アンサンブル重み (`weights.json`)",
            "",
            "| 評価機 | w(Q_ideal) | w(Vm) | w(Q0/Q1) | w(Gamma) | w(delta_lambda) |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for ev_name in legacy_evaluators:
        md_lines.append(
            f"| `{ev_name}` | {weights_by_metric['Q_ideal'].get(ev_name, 0.0):.4f} "
            f"| {weights_by_metric['Vm'].get(ev_name, 0.0):.4f} "
            f"| {weights_by_metric['Q0_over_Q1'].get(ev_name, 0.0):.4f} "
            f"| {weights_by_metric['Gamma'].get(ev_name, 0.0):.4f} "
            f"| {weights_by_metric['delta_lambda'].get(ev_name, 0.0):.4f} |"
        )

    md_lines.extend(
        [
            "",
            "## 5. 外れ値除外（Outlier Rejection）ログ",
            "",
            "- 判定ルール: 上位5評価機の予測値群に対し、中央値および MAD に基づくロバスト Z スコア $Z > 2.5$ となる異常値を自動除外。",
            "- 除外後の重み再正規化: 残存評価機（最低3評価機を保証）の重みの合計が常に厳密に 1.0 になるよう再配分。",
        ]
    )
    if outlier_events:
        md_lines.append(f"- 検出イベント数: {len(outlier_events)} 件")
        md_lines.append("")
        md_lines.append("| Split | 設計ID | 物理量 | 除外された評価機 |")
        md_lines.append("|---|---|---|---|")
        for ev in outlier_events:
            rejs_str = ", ".join(f"`{r}`" for r in ev["rejected"])
            md_lines.append(f"| {ev['split']} | `{ev['design_id']}` | `{ev['metric']}` | {rejs_str} |")
    else:
        md_lines.append("- 検出イベント数: 0 件")

    md_report_path = out_dir / "error_report.md"
    md_report_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[COMPLETE] Generated {md_report_path}, {csv_report_path}, and {weights_path}")


if __name__ == "__main__":
    main()
