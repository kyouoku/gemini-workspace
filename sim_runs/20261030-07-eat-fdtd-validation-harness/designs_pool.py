#!/usr/bin/env python3
"""EAT サロゲート接地用 FDTD 検証設計プール定義 (`designs_pool.py`).

5 族 15 件の候補（うち holdout 7 件）を生成する:
1.  cand_v2_best         : 現行最良設計 (super_gaussian_chirp) [holdout=False]
2.  iter1_gaussian_v1    : 過去イテレーション1 復元設計 (eat/log/iter_1) [holdout=False]
3.  iter2_compact_v2     : 過去イテレーション2 前段設計 (eat/log/iter_2) [holdout=True]
4.  iter2_wide_barrier   : 過去イテレーション2 広帯域バリア設計 (eat/log/iter_2) [holdout=False]
5.  unperturbed_a172     : 無摂動三角格子 (a=172 nm, r0=36 nm) [holdout=False]
6.  unperturbed_a197     : 無摂動三角格子 (a=197 nm, r0=38.7 nm) [holdout=False]
7.  env_var_steep_p260   : 最良設計の包絡線変種1 (p=2.60, sigma_d=680 nm) [holdout=False]
8.  env_var_soft_p195    : 最良設計の包絡線変種2 (p=1.95, sigma_d=620 nm) [holdout=True]
9.  cand_v2_perturbed_3nm: 最良設計への sigma=3.0 nm 外乱代表1件 [holdout=True]
10. eat2_champion_iter13 : Epoch 2 champion (Iteration 13) 固定チェックポイント [holdout=False]
11. eat2_compact_vm_taper: compact cubic taper (Vm 局在候補) チェックポイント [holdout=True]
12. eat3_iter15_halo     : Epoch 3 iter15 champion (halo 族) チェックポイント [holdout=True]
13. unperturbed_a172_r48 : 第1フォトニックバンドギャップ参照用 無摂動格子 (a=172 nm, r0=48 nm) [holdout=False]
14. h1_defect_a172_r48   : 第1フォトニックバンドギャップ H1 点欠陥共振器 (a=172 nm, r0=48 nm) [holdout=True]
15. l3_defect_a172_r48   : 第1フォトニックバンドギャップ L3 線欠陥共振器 (a=172 nm, r0=48 nm) [holdout=True]
"""
from __future__ import annotations

import importlib.util
import math
import random
from pathlib import Path
from typing import Any

SQRT3_2 = math.sqrt(3.0) / 2.0
REPO_ROOT = Path(__file__).resolve().parents[2]


def _iter_triangular_lattice(
    a_nm: float,
    max_radius_nm: float = 2000.0,
    n_rings: int = 12,
):
    """半径制限内の三角格子点 (m, n, x0, y0, r_center) を順次生成する."""
    for m in range(-n_rings, n_rings + 1):
        for n in range(-n_rings, n_rings + 1):
            x0 = a_nm * (m + 0.5 * n)
            y0 = a_nm * (SQRT3_2 * n)
            r_center = math.hypot(x0, y0)
            if r_center <= max_radius_nm:
                yield m, n, x0, y0, r_center


def build_super_gaussian_cavity(
    name: str,
    a_nm: float,
    r0_nm: float,
    t_nm: float,
    A_nm: float,
    sigma_d_nm: float,
    p_power: float,
    max_radius_nm: float = 2000.0,
    n_rings: int = 12,
) -> dict[str, Any]:
    """Super-Gaussian 包絡線変位を持つ均一孔径フォトニック結晶共振器を生成する."""
    holes: list[tuple[float, float]] = []
    for _m, _n, x0, y0, r_center in _iter_triangular_lattice(a_nm, max_radius_nm, n_rings):
        if r_center > 1e-4 and A_nm != 0.0:
            ur = (
                A_nm
                * (r_center / sigma_d_nm)
                * math.exp(-((r_center / sigma_d_nm) ** p_power))
            )
            x = x0 + ur * (x0 / r_center)
            y = y0 + ur * (y0 / r_center)
        else:
            x, y = x0, y0
        holes.append((round(x, 4), round(y, 4)))

    return {
        "name": name,
        "slab_thickness_nm": float(t_nm),
        "hole_radius_nm": float(r0_nm),
        "holes_nm": holes,
        "lattice_constant_nm": float(a_nm),
        "envelope_params": {
            "A_nm": float(A_nm),
            "sigma_d_nm": float(sigma_d_nm),
            "p_power": float(p_power),
        },
    }


def build_point_defect_cavity(
    name: str,
    a_nm: float,
    r0_nm: float,
    t_nm: float,
    defect_type: str = "H1",
    max_radius_nm: float = 2000.0,
    n_rings: int = 13,
) -> dict[str, Any]:
    """三角格子から中心孔群を除去した点/線欠陥共振器 (unperturbed / H1 / L3) を生成する."""
    kind = defect_type.strip().upper()
    if kind in ("NONE", "UNPERTURBED"):
        omit: set[tuple[int, int]] = set()
    elif kind == "H1":
        omit = {(0, 0)}
    elif kind == "L3":
        omit = {(-1, 0), (0, 0), (1, 0)}
    else:
        raise ValueError(f"Unsupported defect_type: {defect_type!r} (expected NONE, H1, or L3)")

    holes = [
        (round(x0, 4), round(y0, 4))
        for m, n, x0, y0, _r in _iter_triangular_lattice(a_nm, max_radius_nm, n_rings)
        if (m, n) not in omit
    ]
    return {
        "name": name,
        "slab_thickness_nm": float(t_nm),
        "hole_radius_nm": float(r0_nm),
        "holes_nm": holes,
        "lattice_constant_nm": float(a_nm),
        "defect_type": kind,
    }


def apply_position_perturbation(
    base_cavity: dict[str, Any],
    sigma_nm: float = 3.0,
    seed: int = 301,
    min_wall_nm: float = 40.0,
    max_outer_radius_nm: float = 2500.0,
) -> dict[str, Any]:
    """孔位置にガウス外乱 N(0, sigma_nm) を印加し、加工制約を満たす設計辞書を返す."""
    rng = random.Random(seed)
    r0_nm = float(base_cavity["hole_radius_nm"])
    base_holes = list(base_cavity["holes_nm"])
    perturbed_holes: list[tuple[float, float]] = []

    for x0, y0 in base_holes:
        dx = rng.gauss(0.0, sigma_nm)
        dy = rng.gauss(0.0, sigma_nm)
        nx, ny = x0 + dx, y0 + dy
        if math.hypot(nx, ny) + r0_nm > max_outer_radius_nm - 1.0:
            nx, ny = x0, y0
        perturbed_holes.append((round(nx, 4), round(ny, 4)))

    # 最小壁厚 40 nm 制約の確認（万一近接しすぎた孔ペアがあれば元の位置へ戻す）
    min_dist = 2.0 * r0_nm + min_wall_nm
    for i in range(len(perturbed_holes)):
        xi, yi = perturbed_holes[i]
        for j in range(i + 1, len(perturbed_holes)):
            xj, yj = perturbed_holes[j]
            if math.hypot(xi - xj, yi - yj) < min_dist:
                perturbed_holes[i] = base_holes[i]
                xi, yi = base_holes[i]

    out = dict(base_cavity)
    out["name"] = f"{base_cavity.get('name', 'cavity')}_sigma{sigma_nm:.0f}nm_s{seed}"
    out["holes_nm"] = perturbed_holes
    return out


def _try_load_external_cavity(rel_path: str) -> dict[str, Any] | None:
    """リポジトリ内の .py ファイルから build_cavity() の呼び出しを試みる."""
    target = REPO_ROOT / rel_path
    if not target.is_file():
        return None
    try:
        spec = importlib.util.spec_from_file_location("ext_cavity_mod", str(target))
        if spec is None or spec.loader is None:
            return None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, "build_cavity"):
            return mod.build_cavity()
    except Exception:
        return None
    return None


def get_validation_designs() -> list[dict[str, Any]]:
    """5 族 15 件（うち holdout 7 件）の検証設計プールリストを返す."""
    # 1. 現行最良設計 (eat/candidate/cavity_design.py)
    cand_best = None  # Pinned to exact FDTD-measured v2 anchor (A=200, sd=655, p=2.30)
    if cand_best is None:
        cand_best = build_super_gaussian_cavity(
            name="super_gaussian_chirp_ansatz_v2_tuned",
            a_nm=197.0,
            r0_nm=38.70,
            t_nm=150.0,
            A_nm=200.0,
            sigma_d_nm=655.0,
            p_power=2.30,
        )

    # 2. 過去イテレーション1 設計 (eat/log/iter_1 復元)
    cand_iter1 = _try_load_external_cavity("eat/log/iter_1/cavity_design.py")
    if cand_iter1 is None:
        cand_iter1 = build_super_gaussian_cavity(
            name="iter1_gaussian_chirp_v1",
            a_nm=192.0,
            r0_nm=38.00,
            t_nm=150.0,
            A_nm=145.0,
            sigma_d_nm=520.0,
            p_power=2.00,
        )

    # 3. 過去イテレーション2 前段設計 (eat/log/iter_2 復元: Vm ~ 1.665 相当) [holdout]
    cand_iter2_compact = _try_load_external_cavity("eat/log/iter_2/cavity_design.py")
    if cand_iter2_compact is None:
        cand_iter2_compact = build_super_gaussian_cavity(
            name="iter2_super_gaussian_compact",
            a_nm=197.0,
            r0_nm=38.50,
            t_nm=150.0,
            A_nm=165.0,
            sigma_d_nm=560.0,
            p_power=2.20,
        )

    # 4. 過去イテレーション2 広帯域バリア探索設計
    cand_iter2_barrier = build_super_gaussian_cavity(
        name="iter2_wide_barrier_ansatz",
        a_nm=195.0,
        r0_nm=39.00,
        t_nm=150.0,
        A_nm=185.0,
        sigma_d_nm=640.0,
        p_power=2.25,
    )

    # 5. 無摂動三角格子 (a = 172 nm)
    cand_unpert_172 = build_super_gaussian_cavity(
        name="unperturbed_lattice_a172",
        a_nm=172.0,
        r0_nm=36.00,
        t_nm=150.0,
        A_nm=0.0,
        sigma_d_nm=600.0,
        p_power=2.00,
        n_rings=13,
    )

    # 6. 無摂動三角格子 (a = 197 nm)
    cand_unpert_197 = build_super_gaussian_cavity(
        name="unperturbed_lattice_a197",
        a_nm=197.0,
        r0_nm=38.70,
        t_nm=150.0,
        A_nm=0.0,
        sigma_d_nm=655.0,
        p_power=2.30,
        n_rings=12,
    )

    # 7. 最良設計の包絡線パラメータ変種1 (急峻バリア: p=2.60, sigma_d=680.0 nm)
    cand_env_steep = build_super_gaussian_cavity(
        name="env_variant_steep_p260_sd680",
        a_nm=197.0,
        r0_nm=38.70,
        t_nm=150.0,
        A_nm=200.0,
        sigma_d_nm=680.0,
        p_power=2.60,
    )

    # 8. 最良設計の包絡線パラメータ変種2 (緩勾配バリア: p=1.95, sigma_d=620.0 nm) [holdout]
    cand_env_soft = build_super_gaussian_cavity(
        name="env_variant_soft_p195_sd620",
        a_nm=197.0,
        r0_nm=38.70,
        t_nm=150.0,
        A_nm=190.0,
        sigma_d_nm=620.0,
        p_power=1.95,
    )

    # 9. 最良設計への sigma=3 nm 外乱代表1件 (seed=301) [holdout]
    cand_perturbed = apply_position_perturbation(cand_best, sigma_nm=3.0, seed=301)

    # 10. Epoch 2 現行 champion (Iteration 13) [FDTD checkpoint 2026-11-03]
    #     eat/candidate/cavity_design.py は Epoch 進行で上書きされるため、
    #     git commit 78b0e61 から固定保存した不変チェックポイントを正とする。
    cand_eat2_champion = _try_load_external_cavity(
        "eat/candidates/epoch2_iter13_champion/cavity_design_iter13.py"
    )
    if cand_eat2_champion is None:
        raise RuntimeError(
            "eat2_champion_iter13: failed to load "
            "eat/candidates/epoch2_iter13_champion/cavity_design_iter13.py; "
            "refusing to substitute an approximation for the FDTD checkpoint."
        )

    # 11. compact cubic taper (Vm 局在候補) [holdout] [FDTD checkpoint 2026-11-03]
    cand_eat2_compact = _try_load_external_cavity(
        "eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py"
    )
    if cand_eat2_compact is None:
        raise RuntimeError(
            "eat2_compact_vm_taper: failed to load "
            "eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py; "
            "refusing to substitute an approximation for the FDTD checkpoint."
        )

    # 12. Epoch 3 iter15 champion (halo 族) [holdout] [FDTD checkpoint 2026-11-03]
    #     eat/candidate/cavity_design.py は iteration ごとに上書きされるため、
    #     検証済み iter15 ファイルを安定パスへ固定したコピーを正とする。
    cand_eat3_iter15 = _try_load_external_cavity(
        "eat/candidates/epoch3_iter15_halo/cavity_design_iter15.py"
    )
    if cand_eat3_iter15 is None:
        raise RuntimeError(
            "eat3_iter15_halo: failed to load "
            "eat/candidates/epoch3_iter15_halo/cavity_design_iter15.py; "
            "refusing to substitute an approximation for the FDTD checkpoint."
        )

    # 13-15. 第1フォトニックバンドギャップ参照・点/線欠陥族 (a=172 nm, r0=48 nm, t=150 nm)
    cand_unpert_172_r48 = build_point_defect_cavity(
        name="unperturbed_lattice_a172_r48",
        a_nm=172.0,
        r0_nm=48.0,
        t_nm=150.0,
        defect_type="UNPERTURBED",
        n_rings=13,
    )
    cand_h1_defect_172_r48 = build_point_defect_cavity(
        name="h1_defect_a172_r48",
        a_nm=172.0,
        r0_nm=48.0,
        t_nm=150.0,
        defect_type="H1",
        n_rings=13,
    )
    cand_l3_defect_172_r48 = build_point_defect_cavity(
        name="l3_defect_a172_r48",
        a_nm=172.0,
        r0_nm=48.0,
        t_nm=150.0,
        defect_type="L3",
        n_rings=13,
    )

    raw_entries = [
        (
            "cand_v2_best",
            "super_gaussian_chirp",
            "eat/candidate/cavity_design.py",
            197.0,
            False,
            "Current best super-Gaussian chirp v2 (A=200, sd=655, p=2.30)",
            cand_best,
        ),
        (
            "iter1_gaussian_v1",
            "super_gaussian_chirp",
            "eat/log/iter_1",
            192.0,
            False,
            "Iteration 1 Gaussian chirp baseline (A=145, sd=520, p=2.00)",
            cand_iter1,
        ),
        (
            "iter2_compact_v2",
            "super_gaussian_chirp",
            "eat/log/iter_2",
            197.0,
            True,
            "Iteration 2 pre-tuned compact envelope (A=165, sd=560, p=2.20)",
            cand_iter2_compact,
        ),
        (
            "iter2_wide_barrier",
            "super_gaussian_chirp",
            "eat/log/iter_2",
            195.0,
            False,
            "Iteration 2 wide-barrier exploration (A=185, sd=640, p=2.25)",
            cand_iter2_barrier,
        ),
        (
            "unperturbed_a172",
            "unperturbed_lattice",
            "baseline_unperturbed_a172",
            172.0,
            False,
            "Unperturbed triangular lattice at lower band-edge a=172nm",
            cand_unpert_172,
        ),
        (
            "unperturbed_a197",
            "unperturbed_lattice",
            "baseline_unperturbed_a197",
            197.0,
            False,
            "Unperturbed triangular lattice at best pitch a=197nm",
            cand_unpert_197,
        ),
        (
            "env_var_steep_p260",
            "super_gaussian_chirp",
            "envelope_variant_p260_sd680",
            197.0,
            False,
            "Envelope variant with steeper super-Gaussian wall (p=2.60, sd=680nm)",
            cand_env_steep,
        ),
        (
            "env_var_soft_p195",
            "super_gaussian_chirp",
            "envelope_variant_p195_sd620",
            197.0,
            True,
            "Envelope variant with softer restoring profile (p=1.95, sd=620nm)",
            cand_env_soft,
        ),
        (
            "cand_v2_perturbed_3nm",
            "disordered_chirp",
            "cand_v2_perturbed_sigma3nm_s301",
            197.0,
            True,
            "Representative sigma=3.0nm disorder realization (seed=301) on cand_v2_best",
            cand_perturbed,
        ),
        (
            "eat2_champion_iter13",
            "super_gaussian_chirp",
            "eat/candidates/epoch2_iter13_champion/cavity_design_iter13.py",
            197.0,
            False,
            "Epoch2 champion iter13 pinned from 78b0e61 (confinement_optimized_super_gaussian_v1, A=182, sd=502, p=1.521, N=241, r0=39.2)",
            cand_eat2_champion,
        ),
        (
            "eat2_compact_vm_taper",
            "cubic_halo_taper",
            "eat/candidates/FDTD_Grounded_Ansatz_Architect/best_ansatz.py",
            193.8,
            True,
            "Compact cubic taper (gentle_adiabatic_cubic_taper_v1, A_cubic=220, R_c=1100, ellipticity=1.12, N=559, r0=39.28, t=150.5) [holdout]",
            cand_eat2_compact,
        ),
        (
            "eat3_iter15_halo",
            "cubic_halo_taper",
            "eat/candidates/epoch3_iter15_halo/cavity_design_iter15.py",
            193.65,
            True,
            "Epoch3 iter15 champion (multiscale_transition_apodized_halo_v1, A_core=254, R1=1050, A_halo=15, R2=1350, ellipticity=1.12, N=559, r0=39.28, t=150.5) [holdout]",
            cand_eat3_iter15,
        ),
        (
            "unperturbed_a172_r48",
            "unperturbed_lattice",
            "baseline_unperturbed_a172_r48",
            172.0,
            False,
            "Unperturbed high-fill triangular lattice reference for 1st-bandgap defect cavities (a=172nm, r0=48nm)",
            cand_unpert_172_r48,
        ),
        (
            "h1_defect_a172_r48",
            "point_defect",
            "point_defect_h1_a172_r48",
            172.0,
            True,
            "1st-bandgap H1 single-missing-hole point defect cavity (a=172nm, r0=48nm) [holdout]",
            cand_h1_defect_172_r48,
        ),
        (
            "l3_defect_a172_r48",
            "point_defect",
            "point_defect_l3_a172_r48",
            172.0,
            True,
            "1st-bandgap L3 three-missing-hole linear defect cavity (a=172nm, r0=48nm) [holdout]",
            cand_l3_defect_172_r48,
        ),
    ]

    pool: list[dict[str, Any]] = []
    for design_id, family, source, a_nm, holdout, notes, cav in raw_entries:
        pool.append(
            {
                "design_id": design_id,
                "family": family,
                "source": source,
                "a_nm": float(a_nm),
                "r0_nm": float(cav["hole_radius_nm"]),
                "t_nm": float(cav["slab_thickness_nm"]),
                "n_holes": len(cav["holes_nm"]),
                "holdout": bool(holdout),
                "notes": notes,
                "cavity": cav,
            }
        )
    return pool


if __name__ == "__main__":
    designs = get_validation_designs()
    families = sorted({d["family"] for d in designs})
    print(f"Loaded {len(designs)} validation designs across {len(families)} families:")
    for d in designs:
        print(
            f"  - {d['design_id']:22s} | fam={d['family']:20s} | a={d['a_nm']:6.2f}nm | r0={d['r0_nm']:5.2f}nm "
            f"| n_holes={d['n_holes']:3d} | holdout={str(d['holdout']):5s} | {d['source']}"
        )
