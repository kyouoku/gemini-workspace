#!/usr/bin/env python3
"""外れ値除外（Outlier Rejection）と重み再正規化（合計1.0）のユニットテスト."""
from __future__ import annotations

import math
import sys
from pathlib import Path

# compare_evaluators をロード
sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare_evaluators


def test_no_outlier() -> None:
    """全員が正常値の場合は誰も弾かれず、重み合計が 1.0 であること."""
    active_pairs = [
        ("ev1", 0.35, 1000.0),
        ("ev2", 0.25, 1050.0),
        ("ev3", 0.15, 980.0),
        ("ev4", 0.15, 1020.0),
        ("ev5", 0.10, 950.0),
    ]
    filtered, rejected = compare_evaluators.filter_outliers_and_reweight("Q_ideal", active_pairs)
    assert len(rejected) == 0, f"Expected 0 rejections, got {rejected}"
    assert len(filtered) == 5, f"Expected 5 kept, got {len(filtered)}"
    w_sum = sum(w for _, w, _ in filtered)
    assert abs(w_sum - 1.0) < 1e-12, f"Weight sum must be 1.0, got {w_sum}"
    print("[PASS] test_no_outlier")


def test_huge_outlier_q() -> None:
    """1つの評価機が極大外れ値（1e8）を出した場合に弾かれ、重み合計が 1.0 であること."""
    active_pairs = [
        ("ev1", 0.35, 1000.0),
        ("ev2", 0.25, 1050.0),
        ("ev3", 0.15, 980.0),
        ("ev4", 0.15, 1020.0),
        ("ev_bad", 0.10, 1e8),  # 極大外れ値
    ]
    filtered, rejected = compare_evaluators.filter_outliers_and_reweight("Q_ideal", active_pairs)
    assert "ev_bad" in rejected, f"Expected ev_bad in {rejected}"
    assert len(filtered) == 4, f"Expected 4 kept, got {len(filtered)}"
    w_sum = sum(w for _, w, _ in filtered)
    assert abs(w_sum - 1.0) < 1e-12, f"Weight sum must be 1.0, got {w_sum}"
    print("[PASS] test_huge_outlier_q")


def test_tiny_outlier_q() -> None:
    """1つの評価機が極小外れ値（0.001）を出した場合に弾かれ、重み合計が 1.0 であること."""
    active_pairs = [
        ("ev1", 0.35, 1000.0),
        ("ev2", 0.25, 1050.0),
        ("ev3", 0.15, 980.0),
        ("ev4", 0.15, 1020.0),
        ("ev_tiny", 0.10, 0.001),  # 極小外れ値
    ]
    filtered, rejected = compare_evaluators.filter_outliers_and_reweight("Q_ideal", active_pairs)
    assert "ev_tiny" in rejected, f"Expected ev_tiny in {rejected}"
    assert len(filtered) == 4, f"Expected 4 kept, got {len(filtered)}"
    w_sum = sum(w for _, w, _ in filtered)
    assert abs(w_sum - 1.0) < 1e-12, f"Weight sum must be 1.0, got {w_sum}"
    print("[PASS] test_tiny_outlier_q")


def test_vm_outlier() -> None:
    """Vm で極端な値（500.0）が出た場合に弾かれ、重み合計が 1.0 であること."""
    active_pairs = [
        ("ev1", 0.30, 18.2),
        ("ev2", 0.25, 19.5),
        ("ev3", 0.20, 17.8),
        ("ev4", 0.15, 20.1),
        ("ev_crazy", 0.10, 500.0),  # Vm 異常値
    ]
    filtered, rejected = compare_evaluators.filter_outliers_and_reweight("Vm", active_pairs)
    assert "ev_crazy" in rejected, f"Expected ev_crazy in {rejected}"
    assert len(filtered) == 4, f"Expected 4 kept, got {len(filtered)}"
    w_sum = sum(w for _, w, _ in filtered)
    assert abs(w_sum - 1.0) < 1e-12, f"Weight sum must be 1.0, got {w_sum}"
    print("[PASS] test_vm_outlier")


def test_compute_ensemble_prediction_integration() -> None:
    """アンサンブル予測関数を通して外れ値除外と重み合計1.0の予測が行われること."""
    weights = {
        "ev1": 0.35,
        "ev2": 0.25,
        "ev3": 0.15,
        "ev4": 0.15,
        "ev_bad": 0.10,
    }
    preds_normal = {
        "ev1": {"Q_ideal": 1000.0},
        "ev2": {"Q_ideal": 1000.0},
        "ev3": {"Q_ideal": 1000.0},
        "ev4": {"Q_ideal": 1000.0},
        "ev_bad": {"Q_ideal": 1000.0},
    }
    pred_val_norm, rejs_norm = compare_evaluators.compute_ensemble_prediction("Q_ideal", weights, preds_normal)
    assert len(rejs_norm) == 0
    assert abs(pred_val_norm - 1000.0) < 1e-4

    preds_with_bad = {
        "ev1": {"Q_ideal": 1000.0},
        "ev2": {"Q_ideal": 1000.0},
        "ev3": {"Q_ideal": 1000.0},
        "ev4": {"Q_ideal": 1000.0},
        "ev_bad": {"Q_ideal": 1e9},  # 異常値混入
    }
    pred_val_bad, rejs_bad = compare_evaluators.compute_ensemble_prediction("Q_ideal", weights, preds_with_bad)
    assert "ev_bad" in rejs_bad
    # 外れ値が弾かれているため、アンサンブル予測は 1000.0 のまま！
    assert abs(pred_val_bad - 1000.0) < 1e-4, f"Expected 1000.0, got {pred_val_bad}"
    print("[PASS] test_compute_ensemble_prediction_integration")


if __name__ == "__main__":
    test_no_outlier()
    test_huge_outlier_q()
    test_tiny_outlier_q()
    test_vm_outlier()
    test_compute_ensemble_prediction_integration()
    print("\nALL 5 TESTS PASSED SUCCESSFULLY!")
