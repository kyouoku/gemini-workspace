# シミュレーションコード群インターフェース抜粋 (`run_sim_interface.summary.md`)

> **対象原典**: `simulation/run_sim.py` (32 KB), `simulation/my_geometry.py` (23 KB), `simulation/my_mp_setup.py` (18 KB), `simulation/my_calculation_setup.py` (14 KB), `simulation/my_analysis.py` (10 KB)
> **作成主体**: Antigravity (分類 A-1: 25 KB 超の `run_sim.py` 等の関数シグネチャ・単位系・パイプライン仕様の抜粋)

---

## 1. 単位系・座標系・MPI並列の共通規約

- **長さ単位**: Meep の基本長さ単位は **$1\ \mu\text{m}$**。
  - 例: 格子周期 $a = 0.45\ (\mu\text{m}) = 450\ \text{nm}$、波長 $\lambda = 1.55\ (\mu\text{m}) \iff f = 1/\lambda \approx 0.64516\ (\mu\text{m}^{-1})$。
  - 解像度 `resolution` は $1\ \mu\text{m}$ あたりのグリッド分割数（$\Delta x = 1000 / \text{resolution}\ [\text{nm}]$）。
- **スレッド競合防止**: MPI 実行スクリプトの先頭では、`import numpy, meep` の前に必ず以下を設定する：
  ```python
  import os
  for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
      os.environ[var] = "1"
  ```
- **MPI マスターガード**: ファイル書き出し・ディレクトリ作成・`plt.savefig()`・標準出力は必ず `if mp.am_master():` 内で実行する。

---

## 2. 各モジュールのクラス・メソッドシグネチャ

### 2.1 `simulation/my_geometry.py` (`class my_geometry`)
```python
geom_ builder = mg.my_geometry(period=0.45, n=3.4)
geometry, prefix = geom_builder.set_structure(geometry_index, *args)
```
- `geometry_index = 6` (`'singular_bowtie_phc'`) の引数仕様:
  ```python
  geom_builder.set_structure(
      6,
      r_ratio,       # 空気孔半径 r / period (現行: 0.26)
      slab_ratio,    # スラブ厚 slab_t / period (現行: 0.50 -> slab_t = round(slab_ratio * period, 3))
      N_ring,        # 中心からの格子リング数 (現行: 8 -> 配置範囲 core_r + r < dist <= N_ring * period)
      twist_deg,     # ツイスト角 [deg] (現行: 3.5, デフォルト: 3.0, REF-01: 3.89)
      core_r_ratio,  # 中心欠陥空気円柱の半径 core_r / period (現行: 0.55)
      gap_ratio,     # ボウタイ中心ギャップ g / period (現行: 0.02 -> 9 nm, デフォルト: 0.01 -> 4.5 nm)
      bowtie_angle   # ボウタイ頂角 [deg] (現行: 60.0)
  )
  ```
- **内部構造（`simulation/my_geometry.py` L411–L509 `singular_bowtie_phc` 抜粋全文）**:
  ```python
    def singular_bowtie_phc(self, *args):
        if len(args) == 0:
            # デフォルト値: r_ratio, slab_ratio, N_ring, twist_deg, core_r_ratio, gap_ratio, bowtie_angle
            self.singular_bowtie_phc(0.26, 0.5, 8, 3.0, 0.55, 0.01, 60.0)
            return
        elif len(args) == 7:
            r_ratio, slab_ratio, N_ring, twist_deg, core_r_ratio, gap_ratio, bowtie_angle = args
            period, n = self.period, self.n
        else:
            return []

        r = r_ratio * period
        slab_t = round(slab_ratio * period, 3)
        core_r = core_r_ratio * period
        gap = gap_ratio * period
        half_gap = gap / 2.0
        half_theta = math.radians(twist_deg / 2.0)
        half_apex = math.radians(bowtie_angle / 2.0)

        medium = mp.Medium(epsilon=n**2)
        air = mp.Medium(epsilon=1)

        # 1. ベースとなる誘電体スラブ
        geometry = [
            mp.Block(center=mp.Vector3(0, 0, 0), size=mp.Vector3(mp.inf, mp.inf, slab_t), material=medium)
        ]

        # 2. 2次元ツイスト格子（相対的に ±twist_deg/2 回転した2組の副格子）の生成
        a1 = np.array([period, 0.0])
        a2 = np.array([0.5 * period, (math.sqrt(3.0) / 2.0) * period])
        sub_offset = np.array([0.0, period / math.sqrt(3.0)])

        def rot_vec(vec, rad):
            c, s = math.cos(rad), math.sin(rad)
            return np.array([vec[0] * c - vec[1] * s, vec[0] * s + vec[1] * c])

        for i in range(-N_ring, N_ring + 1):
            for j in range(-N_ring, N_ring + 1):
                base_pos = i * a1 + j * a2
                pos_A = rot_vec(base_pos - 0.5 * sub_offset, -half_theta)
                pos_B = rot_vec(base_pos + 0.5 * sub_offset, +half_theta)

                for p_xy in (pos_A, pos_B):
                    dist = math.hypot(p_xy[0], p_xy[1])
                    if core_r + r < dist <= N_ring * period:
                        geometry.append(
                            mp.Cylinder(r, height=slab_t, center=mp.Vector3(float(p_xy[0]), float(p_xy[1]), 0), material=air)
                        )

        # 3. 中心欠陥部に円形の空気領域を配置
        geometry.append(
            mp.Cylinder(core_r, height=slab_t, center=mp.Vector3(0, 0, 0), material=air)
        )

        # 4. 誘電体ボウタイ・ナノアンテナ（x軸方向に対向する2つの三角形Prism）を配置
        x_outer = core_r * 1.1
        y_outer = (x_outer - half_gap) * math.tan(half_apex)

        right_bowtie_vertices = [
            mp.Vector3(half_gap, 0.0, -slab_t / 2.0),
            mp.Vector3(x_outer, y_outer, -slab_t / 2.0),
            mp.Vector3(x_outer, -y_outer, -slab_t / 2.0)
        ]
        left_bowtie_vertices = [
            mp.Vector3(-half_gap, 0.0, -slab_t / 2.0),
            mp.Vector3(-x_outer, -y_outer, -slab_t / 2.0),
            mp.Vector3(-x_outer, y_outer, -slab_t / 2.0)
        ]
        geometry.append(mp.Prism(right_bowtie_vertices, height=slab_t, material=medium))
        geometry.append(mp.Prism(left_bowtie_vertices, height=slab_t, material=medium))

        self.geometry = geometry
        self.prefix = (
            f"SBPhC({period:.3f} {n}, {r_ratio:.3f} {slab_ratio:.2f} "
            f"{N_ring} {twist_deg:.2f} {core_r_ratio:.2f} {gap_ratio:.4f} {bowtie_angle:.1f})"
        )
  ```

### 2.2 `simulation/my_mp_setup.py` (`class my_mp_setup`)
```python
mpset = mmp.my_mp_setup(p_name, prefix, resolution, xm, ym, zm, pml_w, px, py, pz, period, n)
```
- **主要属性**:
  - `mpset.eps_averaging`: `bool`（デフォルト `False`。微細ギャップ評価や STEP 2.5/3 では `True` に設定、`subpixel_tol=1e-2, subpixel_maxeval=1000`）
  - `mpset.save_h5`: `bool`（デフォルト `False`）
  - `mpset.sym`: `px, py, pz` $\in \{1, -1, 0\}$ に応じて `mp.Mirror(mp.X/Y/Z, phase=...)` を設定（TE様偶対称モードは `pz = +1`）。
- **主要メソッド**:
  - `mpset.set_structure(geometry_index, *args)`
  - `mpset.check_epsilon()`: `yz`, `xz`, `xy` 断面の誘電率分布 PNG を保存（同一条件キャッシュ付き）。
  - `mpset.harminv_calc(src_pos, m_pos, fcen, df, tmax, mfield_list=['ex'], sfield='hz')`:
    - `src_pos`, `m_pos` は **`period` で規格化された無次元座標比**（実座標は `period * pos`）。
  - `mpset.mode_calc(src_pos, sfield, fcen, df, tmax, pos_xyz, out_field_list=['ex'])`:
    - `mp.D_EnergyDensity` および `mp.H_EnergyDensity` の断面（`z=0 xy`, `z=-0.06 xy`, `xz`, `yz`）を PNG 出力。

### 2.3 `simulation/run_sim.py` における現行ベースライン設定 (`structure_type = 6`)
- **構造パラメータ**: `n_phc = 3.4`, `a_period = 0.45`, `r_ratio = 0.26`, `slab_ratio = 0.50`, `N_ring = 8`, `twist_deg = 3.5`, `core_r_ratio = 0.55`, `gap_ratio = 0.02`, `bowtie_angle = 60.0`
- **セル・PML**: `dist_to_pml = [0.35, 0.35, 0.55]`, `pml_w = [0.35, 0.35, 0.35]`, `xy_span = 2 * N_ring * period + 2 * dist_to_pml[0]`, `zm = slab_t + 2 * dist_to_pml[2]`
- **2段階解像度パイプライン**:
  - STEP 1 (粗探索): `res_harminv = 55`, `fcen = 0.65`, `df = 0.20`, `tmax = 300`, `pz_fixed = 1`, `px = py = 0`, 励起点 `[[0,0,0], [0.05,0.05,0]]`, 励起成分 `['ex','ey','hz']`。
  - STEP 2.5 (高解像度補正): `res_mode = 80`, `eps_averaging = True`, `df_refine = 0.06`, `tmax_refine = 180`。
  - STEP 3 (モード分布): `res_mode = 80`, `eps_averaging = True`, `df_mode = 0.025`, `tmax = 200`。

---

## 3. スタンドアロン / 連携 `run.py` 作成時のインターフェース指針

ミューが `outputs/<タスク名>/run.py` を作成する際は、以下のいずれかの構成をとる：
1. **リポジトリ内 `simulation/` モジュールを import する場合**:
   ```python
   import sys
   from pathlib import Path
   REPO_ROOT = Path(__file__).resolve().parents[2]
   sys.path.insert(0, str(REPO_ROOT / "simulation"))
   import my_geometry as mg
   ```
2. **単一ファイル完結（`standalone`）で `mp.Simulation` を直接組む場合**:
   - `outputs/<タスク名>/results/`（`RESULTS_DIR = Path(__file__).resolve().parent / "results"`）に `summary.csv` と `.png` を直接出力する。`simulation/` カレントディレクトリ汚染を起こさないため、新規検証タスクでは `RESULTS_DIR` に直接制御出力する構成を推奨する。

---

## 4. PyMeep / MPB 頻出 API トラップ（ハルシネーション厳禁リスト）と標準イディオム

LLM がコード生成時に誤記しやすい PyMeep (v1.24.0) の API 仕様を以下に明記する。これらに違反すると実行時 `AttributeError` / `ValueError` で計算が停止するため厳守すること。

1. **`mp.Harminv` の `Mode` オブジェクト属性名（`.error` は存在しない）**:
   - `harminv_instance.modes` の各要素 `m` は `namedtuple('Mode', ['freq', 'decay', 'Q', 'amp', 'err'])` である。
   - **誤**: `m.error` ➔ `AttributeError: 'Mode' object has no attribute 'error'`
   - **正**: `m.err` （安全のため `float(abs(getattr(m, "err", getattr(m, "error", 0.0))))` と書くこと）。
2. **総シミュレーション時間の算出（`sim.last_source_time()` は存在しない）**:
   - Python の `mp.Simulation` インスタンスには `last_source_time()` メソッドは存在しない。
   - **誤**: `sim.last_source_time() + tmax` ➔ `AttributeError: 'Simulation' object has no attribute 'last_source_time'`
   - **正**: `simulation/my_mp_setup.py` L272 と同じく、ガウシアン波源の `cutoff`（デフォルト `5.0`）と周波数幅 `df` から理論パルス持続時間を計算する：
     ```python
     src_cutoff = 5.0
     total_meep_t = (2.0 * src_cutoff / df) + tmax
     ```
3. **`mp.Harminv` の `sim.run()` への渡し方**:
   - 波源が鳴っている最中の強制振動波形を除外するため、必ず `mp.after_sources(...)` でラップして渡すこと：
     ```python
     sim.run(mp.after_sources(*harminv_monitors), until_after_sources=tmax)
     ```
4. **`sim.get_array()` で複数成分（`Dielectric`, `Ex`, `Ey`, `Ez`）を演算する際の shape 整合**:
   - Yee 格子のスタガード配置や対称境界により、成分間で配列サイズが 1 ピクセル異なる場合がある。要素積 `eps * (ex**2 + ...)` を計算する前に必ず最小 shape でスライスして揃えること：
     ```python
     nx = min(eps_arr.shape[0], ex_arr.shape[0], ey_arr.shape[0])
     ny = min(eps_arr.shape[1], ex_arr.shape[1], ey_arr.shape[1])
     eps_arr, ex_arr, ey_arr = eps_arr[:nx, :ny], ex_arr[:nx, :ny], ey_arr[:nx, :ny]
     ```

