#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ald_geometry.py
===============
REF-01 (Ouyang et al., Nature 2024) および research_policy.md §4.1 / §7.2-6 に対応する
ALD TiO2 共形被覆層（Conformal Coating）付きツイスト格子・特異点ボウタイ共振器ジオメトリ生成モジュール。

既存の `simulation/my_geometry.py` を変更せずに独立して import でき、
Meep のオブジェクト上書き優先規則（後に追加したオブジェクトが優先）を利用して以下の積層構造を構築する：
1. ベース InGaAsP スラブ（屈折率 n_slab = 3.43、厚さ slab_t。オプションで上下表面に厚さ t_ald の TiO2 層）
2. ツイスト格子の各円孔：外径 r_0 の TiO2 円柱を置き、内側に半径 max(r_0 - t_ald, 0) の空気円柱を重ねて
   孔側壁に厚さ t_ald の共形 TiO2 リングを形成
3. 中心欠陥領域（半径 core_r）および対向ボウタイくさび：
   - 中心欠陥円柱内壁に厚さ t_ald の共形 TiO2 リング（外径 core_r の TiO2 円柱＋内径 core_r - t_ald の空気円柱）
   - 法線方向に t_ald オフセットし半径 core_r 内に収めた TiO2 外殻プリズムを先に配置し、
     その内側に初期エッチング形状の InGaAsP コアプリズム（初期ギャップ initial_gap_nm）を重ねることで、
     ボウタイ側壁および先端に厚さ t_ald の共形 TiO2 層を形成
"""

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import math
from typing import Dict, List, Tuple, Any
import numpy as np
import meep as mp


def solve_singularity_exponent(
    bowtie_angle_deg: float, n_core: float, n_clad: float
) -> float:
    """
    REF-01 Methods Eq. (5) に基づき、対向誘電体くさび先端の非整数トポロジカルチャージ
    （電界特異性指数） l (0 < l < 1) を二分法で算出する。

    tan[(1 - l) * (pi - theta_bt) / 2] * tan[(1 - l) * theta_bt / 2] = (n_clad / n_core)^2
    """
    if n_core <= n_clad:
        return 0.0
    theta_rad = math.radians(bowtie_angle_deg)
    rhs = (n_clad / n_core) ** 2

    def f_eq(l_val: float) -> float:
        u = 1.0 - l_val
        a1 = u * (math.pi - theta_rad) * 0.5
        a2 = u * theta_rad * 0.5
        if a1 >= math.pi * 0.5 or a2 >= math.pi * 0.5 or a1 <= 0.0 or a2 <= 0.0:
            return 1e9
        return math.tan(a1) * math.tan(a2) - rhs

    # u = 1 - l が 0 付近から pi / (pi - theta_rad) 未満の主枝で単調増加することを利用
    u_max = (math.pi * 0.5) / ((math.pi - theta_rad) * 0.5) - 1e-6
    l_min = max(0.0, 1.0 - u_max)
    l_max = 1.0 - 1e-6

    lo, hi = l_min, l_max
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if f_eq(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _compute_ald_shell_x_outer(
    core_r: float, half_apex_rad: float, x_tip_0: float, t_ald: float
) -> float:
    """
    法線方向に t_ald だけオフセットしたボウタイ外殻斜辺
    y_ald(x) = (x - x_tip_0) * tan(alpha) + t_ald / cos(alpha)
    が半径 core_r の中心欠陥円周 x^2 + y^2 = core_r^2 と交わる正の x 座標を返す。
    これにより TiO2 外殻プリズムが core_r 外側の InGaAsP スラブへはみ出すのを防ぐ。
    """
    cos_a = math.cos(half_apex_rad)
    tan_a = math.tan(half_apex_rad)
    y0 = (t_ald / cos_a) - x_tip_0 * tan_a
    # (1 / cos^2(alpha)) * x^2 + 2 * y0 * tan(alpha) * x + (y0^2 - core_r^2) = 0
    inv_cos2 = 1.0 / (cos_a * cos_a)
    b_half = y0 * tan_a
    c_val = y0 * y0 - core_r * core_r
    disc = b_half * b_half - inv_cos2 * c_val
    if disc <= 0.0:
        return core_r * cos_a
    x_sol = (cos_a * cos_a) * (-b_half + math.sqrt(disc))
    return min(max(x_sol, 0.1 * core_r), core_r * 0.98)


def build_ald_singular_bowtie_phc(
    period: float = 0.465,
    n_slab: float = 3.43,
    n_ald: float = 2.28,
    r_ratio: float = 85.0 / 465.0,
    slab_ratio: float = 200.0 / 465.0,
    N_ring: int = 8,
    twist_deg: float = 3.89,
    core_r_ratio: float = 0.55,
    initial_gap_nm: float = 20.0,
    t_ald_nm: float = 0.0,
    bowtie_angle: float = 60.0,
    include_top_bottom_ald: bool = False,
) -> Tuple[List[mp.GeometricObject], Dict[str, Any]]:
    """
    ALD TiO2 共形層を含む特異点誘電体ボウタイ・ツイスト格子フォトニック結晶共振器を構築する。

    Parameters
    ----------
    period : float
        三角格子定数 a [um] (デフォルト: 0.465 um = 465 nm)
    n_slab : float
        InGaAsP スラブ屈折率 (デフォルト: 3.43)
    n_ald : float
        ALD TiO2 被覆層の屈折率 (デフォルト: 2.28)
    r_ratio : float
        初期エッチング円孔半径 r_0 / period (デフォルト: 85.0 / 465.0)
    slab_ratio : float
        InGaAsP スラブ厚 slab_t / period (デフォルト: 200.0 / 465.0)
    N_ring : int
        中心からの格子リング数 (デフォルト: 8)
    twist_deg : float
        モアレ・ツイスト角 [deg] (デフォルト: 3.89 deg, m=8 整合角)
    core_r_ratio : float
        中心欠陥円柱の初期半径 core_r / period (デフォルト: 0.55)
    initial_gap_nm : float
        ドライエッチング後の初期ボウタイ先端ギャップ g_0 [nm] (デフォルト: 20.0 nm)
    t_ald_nm : float
        ALD TiO2 共形層の膜厚 t_ALD [nm] (デフォルト: 0.0 nm)
    bowtie_angle : float
        ボウタイくさび頂角 theta_bt [deg] (デフォルト: 60.0 deg)
    include_top_bottom_ald : bool
        スラブ上下表面にも厚さ t_ALD の TiO2 層を付与するか (デフォルト: False)

    Returns
    -------
    geometry : list of mp.GeometricObject
        Meep ジオメトリオブジェクトのリスト
    meta_dict : dict
        実効空気ギャップ幅 eff_air_gap_nm 等の構造メタデータ辞書
    """
    # 単位変換 (nm -> um)
    r_0 = r_ratio * period
    slab_t = round(slab_ratio * period, 6)
    core_r = core_r_ratio * period
    g_0 = initial_gap_nm * 1e-3
    t_ald = max(0.0, t_ald_nm) * 1e-3

    half_gap_0 = 0.5 * g_0
    half_theta = math.radians(twist_deg * 0.5)
    half_apex = math.radians(bowtie_angle * 0.5)

    # 実効空気ギャップ幅と縮小後の空気孔半径
    eff_air_gap_um = max(0.0, g_0 - 2.0 * t_ald)
    eff_air_gap_nm = max(0.0, initial_gap_nm - 2.0 * t_ald_nm)
    eff_air_gap_sharp_nm = max(
        0.0, initial_gap_nm - 2.0 * t_ald_nm / math.sin(half_apex)
    )
    r_air = max(0.0, r_0 - t_ald)
    core_r_air = max(0.0, core_r - t_ald)

    total_t = slab_t + (2.0 * t_ald if (include_top_bottom_ald and t_ald > 0.0) else 0.0)

    slab_med = mp.Medium(epsilon=n_slab ** 2)
    ald_med = mp.Medium(epsilon=n_ald ** 2)
    air = mp.Medium(epsilon=1.0)

    geometry: List[mp.GeometricObject] = []

    # -------------------------------------------------------------------------
    # 1. ベース InGaAsP スラブ（オプションで上下表面に厚さ t_ald の TiO2 層）
    # -------------------------------------------------------------------------
    if include_top_bottom_ald and t_ald > 0.0:
        geometry.append(
            mp.Block(
                center=mp.Vector3(0, 0, 0),
                size=mp.Vector3(mp.inf, mp.inf, total_t),
                material=ald_med,
            )
        )
    geometry.append(
        mp.Block(
            center=mp.Vector3(0, 0, 0),
            size=mp.Vector3(mp.inf, mp.inf, slab_t),
            material=slab_med,
        )
    )

    # -------------------------------------------------------------------------
    # 2. 2次元ツイスト格子の各円孔（外径 r_0 の TiO2 円柱 + 内径 r_air の空気円柱）
    # -------------------------------------------------------------------------
    a1 = np.array([period, 0.0])
    a2 = np.array([0.5 * period, (math.sqrt(3.0) * 0.5) * period])
    sub_offset = np.array([0.0, period / math.sqrt(3.0)])

    def _rot_vec(vec: np.ndarray, rad: float) -> np.ndarray:
        c, s = math.cos(rad), math.sin(rad)
        return np.array([vec[0] * c - vec[1] * s, vec[0] * s + vec[1] * c])

    hole_centers: List[Tuple[float, float]] = []
    for i in range(-N_ring, N_ring + 1):
        for j in range(-N_ring, N_ring + 1):
            base_pos = i * a1 + j * a2
            pos_A = _rot_vec(base_pos - 0.5 * sub_offset, -half_theta)
            pos_B = _rot_vec(base_pos + 0.5 * sub_offset, +half_theta)
            for p_xy in (pos_A, pos_B):
                dist = math.hypot(float(p_xy[0]), float(p_xy[1]))
                if core_r + r_0 < dist <= N_ring * period:
                    hole_centers.append((float(p_xy[0]), float(p_xy[1])))

    for hx, hy in hole_centers:
        if t_ald > 0.0:
            geometry.append(
                mp.Cylinder(
                    radius=r_0,
                    height=total_t,
                    center=mp.Vector3(hx, hy, 0.0),
                    material=ald_med,
                )
            )
        if r_air > 0.0:
            geometry.append(
                mp.Cylinder(
                    radius=r_air,
                    height=total_t,
                    center=mp.Vector3(hx, hy, 0.0),
                    material=air,
                )
            )

    # -------------------------------------------------------------------------
    # 3. 中心欠陥領域（core_r）と対向ボウタイプリズム（TiO2 外殻 + InGaAsP コア）
    # -------------------------------------------------------------------------
    # 3a. 中心欠陥円柱の内壁に厚さ t_ald の共形 TiO2 リングを形成
    if t_ald > 0.0:
        geometry.append(
            mp.Cylinder(
                radius=core_r,
                height=total_t,
                center=mp.Vector3(0.0, 0.0, 0.0),
                material=ald_med,
            )
        )
    if core_r_air > 0.0:
        geometry.append(
            mp.Cylinder(
                radius=core_r_air,
                height=total_t,
                center=mp.Vector3(0.0, 0.0, 0.0),
                material=air,
            )
        )

    # 3b. 法線方向に t_ald だけオフセットした TiO2 外殻プリズムを先に配置
    if t_ald > 0.0:
        x_tip_ald = max(0.0, half_gap_0 - t_ald)
        y_tip_ald = max(
            1e-4,
            (x_tip_ald - half_gap_0) * math.tan(half_apex)
            + (t_ald / math.cos(half_apex)),
        )
        x_outer_ald = _compute_ald_shell_x_outer(
            core_r, half_apex, half_gap_0, t_ald
        )
        y_outer_ald = (x_outer_ald - half_gap_0) * math.tan(half_apex) + (
            t_ald / math.cos(half_apex)
        )
        z_bot_ald = -0.5 * total_t

        right_ald_vertices = [
            mp.Vector3(x_tip_ald, -y_tip_ald, z_bot_ald),
            mp.Vector3(x_tip_ald, +y_tip_ald, z_bot_ald),
            mp.Vector3(x_outer_ald, +y_outer_ald, z_bot_ald),
            mp.Vector3(core_r, 0.0, z_bot_ald),
            mp.Vector3(x_outer_ald, -y_outer_ald, z_bot_ald),
        ]
        left_ald_vertices = [
            mp.Vector3(-x_tip_ald, +y_tip_ald, z_bot_ald),
            mp.Vector3(-x_tip_ald, -y_tip_ald, z_bot_ald),
            mp.Vector3(-x_outer_ald, -y_outer_ald, z_bot_ald),
            mp.Vector3(-core_r, 0.0, z_bot_ald),
            mp.Vector3(-x_outer_ald, +y_outer_ald, z_bot_ald),
        ]
        geometry.append(
            mp.Prism(right_ald_vertices, height=total_t, material=ald_med)
        )
        geometry.append(
            mp.Prism(left_ald_vertices, height=total_t, material=ald_med)
        )

    # 3c. 内側に元のエッチング形状の InGaAsP コアプリズムを重ねて共形被覆を完成
    x_outer_core = core_r * 1.1
    y_outer_core = (x_outer_core - half_gap_0) * math.tan(half_apex)
    z_bot_core = -0.5 * slab_t

    right_core_vertices = [
        mp.Vector3(half_gap_0, 0.0, z_bot_core),
        mp.Vector3(x_outer_core, +y_outer_core, z_bot_core),
        mp.Vector3(x_outer_core, -y_outer_core, z_bot_core),
    ]
    left_core_vertices = [
        mp.Vector3(-half_gap_0, 0.0, z_bot_core),
        mp.Vector3(-x_outer_core, -y_outer_core, z_bot_core),
        mp.Vector3(-x_outer_core, +y_outer_core, z_bot_core),
    ]
    geometry.append(
        mp.Prism(right_core_vertices, height=slab_t, material=slab_med)
    )
    geometry.append(
        mp.Prism(left_core_vertices, height=slab_t, material=slab_med)
    )

    # 特異性指数 l の理論参考値（InGaAsP/Air および InGaAsP/TiO2 極限）
    l_air = solve_singularity_exponent(bowtie_angle, n_slab, 1.0)
    l_ald = solve_singularity_exponent(bowtie_angle, n_slab, n_ald)

    prefix = (
        f"ALD_SBPhC(a={period:.3f},n={n_slab:.2f}/{n_ald:.2f},"
        f"g0={initial_gap_nm:.1f}nm,tALD={t_ald_nm:.1f}nm,geff={eff_air_gap_nm:.1f}nm)"
    )

    meta_dict: Dict[str, Any] = {
        "prefix": prefix,
        "period_um": period,
        "period_nm": period * 1000.0,
        "n_slab": n_slab,
        "eps_slab": n_slab ** 2,
        "n_ald": n_ald,
        "eps_ald": n_ald ** 2,
        "slab_t_um": slab_t,
        "slab_t_nm": slab_t * 1000.0,
        "total_t_um": total_t,
        "r_0_um": r_0,
        "r_0_nm": r_0 * 1000.0,
        "hole_air_radius_um": r_air,
        "hole_air_radius_nm": r_air * 1000.0,
        "core_r_um": core_r,
        "core_r_nm": core_r * 1000.0,
        "core_air_radius_nm": core_r_air * 1000.0,
        "initial_gap_nm": initial_gap_nm,
        "t_ald_nm": t_ald_nm,
        "eff_air_gap_um": eff_air_gap_um,
        "eff_air_gap_nm": eff_air_gap_nm,
        "eff_air_gap_sharp_nm": eff_air_gap_sharp_nm,
        "bowtie_angle_deg": bowtie_angle,
        "twist_deg": twist_deg,
        "N_ring": N_ring,
        "include_top_bottom_ald": include_top_bottom_ald,
        "num_holes": len(hole_centers),
        "l_exponent_air_clad": l_air,
        "l_exponent_ald_clad": l_ald,
    }

    return geometry, meta_dict


if __name__ == "__main__":
    # 単体テスト：T_ALD_NM_LIST に対するメタデータ確認
    for _t in [0.0, 3.0, 6.0, 8.0, 9.0]:
        _geom, _meta = build_ald_singular_bowtie_phc(t_ald_nm=_t)
        if mp.am_master():
            print(
                f"t_ald={_meta['t_ald_nm']:4.1f} nm -> "
                f"eff_air_gap={_meta['eff_air_gap_nm']:5.1f} nm, "
                f"hole_air_r={_meta['hole_air_radius_nm']:5.1f} nm, "
                f"objects={len(_geom)}"
            )

