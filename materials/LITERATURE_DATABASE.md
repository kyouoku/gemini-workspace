# 文献データベース・技術資料目録 (LITERATURE_DATABASE.md)
**モアレフォトニック結晶・特異点ナノ構造・極限光局在・半導体ナノレーザー総合リファレンス**

本ドキュメントは、本研究室プロジェクト（モアレフォトニック結晶、幾何学的特異点ナノ構造、誘電体ボウタイ極限光局在、トポロジカル光共振器、半導体ナノレーザー、1Dナノビーム、光導波路集積、放熱・電気駆動設計、微小ギャップ数値解法）に関連する学術論文、技術記事、プレプリントを体系的に整理・集約した包括的リファレンスです。

---

## 1. 文献マップ・分類体系

```mermaid
flowchart TD
    subgraph Foundational["【第1部: 基礎理論】"]
        M1["モアレ超格子・フラットバンド<br>REF-02 (Mao 2021) / REF-03 (Ma 2023)"]
        M2["幾何学的特異点・ボウタイ電界増強<br>REF-01 (Ouyang 2024) / REF-06 (Albrechtsen 2022) / Choi 2017"]
        M3["連続体中束縛状態 (Merging-BIC)<br>REF-04 (Jin 2019) / Hsu 2016 / Zhen 2014"]
        M4["トポロジカル共振器 (Dirac渦)<br>REF-05 (Gao 2020) / Yang 2022"]
        M5["ナノビーム決定的アポダイズ<br>REF-07 (Quan & Loncar 2011)"]
        M6["ナノレーザー動特性・レート方程式<br>Suhr & Mørk 2010 / Coldren"]
    end

    subgraph Implementation["【第2部: デバイス応用・先端実装】"]
        D1["電気駆動・埋め込みヘテロ構造 (BH)<br>REF-08A (Matsuo 2010) / Takeda 2013"]
        D2["放熱設計・SiC/ダイヤモンド異種接合<br>REF-08B (Yamaoka 2021)"]
        D3["モアレ・スローライト導波路結合<br>Baba 2008 / Inverse Design 2023"]
        D4["単一光子源・Cavity QED<br>Lodahl 2015 / Tomm 2021"]
    end

    subgraph Numerics["【第3部: 数値解析・設計手法】"]
        N1["異方性サブピクセルスムージング<br>REF-09 (Farjadpour & Johnson 2006)"]
        N2["RCWA Liの因数分解則<br>Li 1996"]
    end

    Foundational --> Integration["新アーキテクチャ統合設計<br>SPEC-01 (Merging-BIC × Dirac渦)<br>SPEC-02 (断熱1Dモアレナノビーム)"]
    Implementation --> Integration
    Numerics --> Simulation["高精度FDTD/MPB検証<br>(HP Z840 / PyMeep)"]
    Simulation --> Integration
```

---

## 2. 収集文献一覧（総合マトリクス）

| 文献ID | 種別 | 第一著者・年 | 掲載誌 / 発表元 | 主要テーマ | 本プロジェクトとの対応 (RQ/フェーズ) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REF-01** | [E1] | Ouyang et al. (2024) | *Nature* 632, 287 | 特異点誘電体ナノレーザー ($V_m \sim 0.0005\lambda^3$) | RQ1, 基幹モデル (§4), P0再現 |
| **REF-02** | [E1] | Mao et al. (2021) | *Nat. Nanotechnol.* 16, 1099 | モアレ超格子マジックアングルレーザー | RQ1, 面内フラットバンド理論 (§3.3) |
| **REF-03** | [E1] | Ma et al. (2023) | *Fundam. Res.* 3, 537 | 波数空間モードロッキング超高Qナノ共振器 ($Q>10^{11}$) | RQ1, 面外放射抑制理論 (§3.3) |
| **REF-04** | [E1] | Jin et al. (2019) | *Nature* 574, 501 | Merging-BICによる放射損失抑制 ($Q \propto k^{-6}$) | RQ2, SPEC-01, P2要素検証 |
| **REF-05** | [E1] | Gao et al. (2020) | *Nat. Nanotechnol.* 15, 1012 | ディラック渦トポロジカル共振器 (Jackiw-Rebbi渦) | RQ2, SPEC-01, P2要素検証 |
| **REF-06** | [E1] | Albrechtsen et al. (2022) | *Nat. Commun.* 13, 6281 | トポロジー最適化純誘電体極限局在 ($V_m \sim 3\times 10^{-4}\lambda^3$) | RQ1/RQ2, 誘電体ボウタイ電界増強 |
| **REF-07** | [E2] | Quan & Lončar (2011) | *Opt. Express* 19, 18529 | 決定的アポダイゼーション超高Q 1Dナノビーム ($Q>10^7$) | RQ2, SPEC-02, P2 1Dナノビーム |
| **REF-08A** | [E1] | Matsuo et al. (2010) | *Nat. Photonics* 4, 648 | 埋め込みヘテロ構造 (BH) 電気駆動PCレーザー (13 fJ/bit) | RQ2, SPEC-02 電気駆動 |
| **REF-08B** | [E1] | Yamaoka et al. (2021) | *Nat. Photonics* 15, 28 | 高熱伝導SiC基板接合メンブレンレーザー (108 GHz) | RQ2, SPEC-02 放熱設計・変調帯域 |
| **REF-09** | [E2] | Farjadpour et al. (2006) | *Opt. Lett.* 31, 2972 | FDTDにおける異方性サブピクセルスムージング (2次収束) | §7.2, 微小ギャップ解像・Meep収束 |
| **REF-10** | [E1] | Yang et al. (2022) | *Nat. Photonics* 16, 279 | トポロジカル共振器表面発光レーザー (TCSEL 10W) | SPEC-01 垂直発光・大面積単一モード |
| **REF-11** | [E2] | Suhr & Mørk (2010) | *Opt. Express* 18, 11230 | Purcell増強ナノレーザー変調応答・K因子ダンピング限界 | P1 レート方程式再計算 (§5.3) |
| **REF-12** | [E4] | Bille-Lauridsen & Mørk (2026) | *arXiv:2607.11613* | 誘電体ボウタイ効果: 4セクター古典エッジ特異点 | §3.2, ギャップ正則化理論 |
| **REF-13** | [E2] | Choi et al. (2017) | *Phys. Rev. Lett.* 118, 223605 | 自己相似フラクタルボウタイによる極小モード体積 | 極限光局在カスケード設計 |
| **REF-14** | [E1] | Baba (2008) | *Nat. Photonics* 2, 465 | フォトニック結晶スローライト総合レビュー | RQ3, §6 光導波路応用 |

---

## 3. 各文献の詳細プロファイル

### 3.1 【基礎理論編】

#### 【REF-01】 特異点誘電体ナノレーザー
- **タイトル**: *Singular dielectric nanolaser with atomic-scale field localization*
- **著者**: Yun-Hao Ouyang, Hong-Yi Luan, Zi-Wei Zhao, Wen-Zhi Mao, Shi-Long Wang, Ren-Min Ma
- **書誌**: *Nature*, Vol. 632, pp. 287–293 (2024). DOI: `10.1038/s41586-024-07674-9`
- **原典保管**: `materials/ボウタイ型モアレフォトニック結晶共振器.pdf`
- **構造化ダイジェスト**: `materials/extracted/REF-01_Ouyang2024_Nature.summary.md`
- **概要と物理機構**:
  - 誘電体ボウタイ先端における運動量発散（動径虚数波数 $i k_\rho$ と方位角実数波数 $k_\phi$ の相殺）により、金属プラズモニクスのオーム損失フリーで光を $1\text{ nm}$ ギャップに濃縮。
  - 放射損失をモアレツイスト格子（整合角 $\theta=3.89^\circ$）による面内閉じ込めと運動量空間ロッキングで遮断。
  - 実験値: $V_m \approx 0.0005\lambda^3$、室温発振閾値 $26\text{ kW/cm}^2$、Purcell因子 $F_p \approx 58$、冷共振器 $Q=5,700$、発振時 $Q=13,200$。

#### 【REF-02】 モアレ超格子マジックアングルレーザー
- **タイトル**: *Magic-angle lasers in nanostructured moiré superlattice*
- **著者**: Xin-Rui Mao, Zeng-Kai Shao, Hao-Yang Luan, Shi-Long Wang, Ren-Min Ma
- **書誌**: *Nature Nanotechnology*, Vol. 16, pp. 1099–1105 (2021). DOI: `10.1038/s41565-021-00956-7`
- **構造化ダイジェスト**: `materials/extracted/REF-02_Mao2021_NatNanotechnol.summary.md`
- **概要と物理機構**:
  - ツイスト2層グラフェンのマジックアングル物理をフォトニック結晶スラブに拡張。
  - 2組の三角格子孔アレイを微小回転角（整合角 $m=8$ で $3.89^\circ$ など）で重畳。
  - 層間（副格子間）結合により、フォトニックディラックコーンが平坦化され、群速度 $v_g \to 0$ のフラットバンドが形成。完全バンドギャップや欠陥なしに AA 積層部に光が極在。

#### 【REF-03】 波数空間モードロッキング超高Qナノ共振器
- **タイトル**: *Twisted lattice nanocavity with theoretical quality factor exceeding 200 billion*
- **著者**: Ren-Min Ma, Hong-Yi Luan, Zi-Wei Zhao, Wen-Zhi Mao, Shi-Long Wang, Yun-Hao Ouyang, Zeng-Kai Shao
- **書誌**: *Fundamental Research*, Vol. 3, Issue 4, pp. 537–543 (2023). DOI: `10.1016/j.fmre.2023.01.006`
- **構造化ダイジェスト**: `materials/extracted/REF-03_Ma2023_FundamRes.summary.md`
- **概要と物理機構**:
  - モアレ超格子の逆格子ベクトル結合により、モードのフーリエ空間分布をライトコーン（光円錐）外部へ集中的にロッキング。
  - 面外放射損失を極限まで遮断し、理論 $Q > 2.9 \times 10^{11}$（光子寿命 $\sim 250\ \mu\text{s}$）、$V_m \approx 0.048\lambda^3$ を達成。Siスラブ試作素子で実験 $Q > 10^6$ を実証。

#### 【REF-04】 連続体中束縛状態の合体（Merging-BIC）
- **タイトル**: *Topologically enabled ultrahigh-Q guided resonances robust to out-of-plane scattering*
- **著者**: Jicheng Jin, Xuefan Yin, Liangfu Ni, Marin Soljačić, Bo Zhen, Chao Peng
- **書誌**: *Nature*, Vol. 574, pp. 501–504 (2019). DOI: `10.1038/s41586-019-1664-7`
- **構造化ダイジェスト**: `materials/extracted/REF-04_Jin2019_Nature_MergingBIC.summary.md`
- **概要と物理機構**:
  - フォトニック結晶スラブ内の導波共鳴モードにおいて、遠視野放射偏光のトポロジカル渦（チャージ $q = \pm 1$）が孤立BICを形成。
  - スラブ厚や格子定数比を調整して複数の偏光渦を中心（$\Gamma$点）で合体（Merging）させることで、波数ずれに対する放射減衰率が従来の $\Gamma \propto k^2$ から $\Gamma \propto k^6$（$Q \propto k^{-6}$）へと急峻化。
  - 有限サイズ共振器や作製粗さによる放射損失が桁違いに抑制され、実験で $Q \approx 4.9 \times 10^5$ を達成。SPEC-01 の面外放射損失遮断の中核理論。

#### 【REF-05】 ディラック渦トポロジカル共振器
- **タイトル**: *Dirac-vortex topological cavities*
- **著者**: Xiaomei Gao, Lechen Yang, Hao Lin, Lang Zhang, Jiafang Li, Fang Bo, Zhong Wang, Ling Lu
- **書誌**: *Nature Nanotechnology*, Vol. 15, pp. 1012–1018 (2020). DOI: `10.1038/s41565-020-0773-7`
- **構造化ダイジェスト**: `materials/extracted/REF-05_Gao2020_NatNanotechnol_DiracVortex.summary.md`
- **概要と物理機構**:
  - ハニカムフォトニック結晶の格子点を中心から周方向に変位（一般化ケクレ変調）させることで、実効質量項に位相渦 $e^{i w \theta}$ を付与（Jackiw-Rebbi渦の光学版）。
  - 渦中心にトポロジカルに保護された単一のゼロモードが mid-gap 状態として孤立出現。共振器面積を拡大しても高次モード競合が起きず、自由スペクトル領域（FSR）が極めて広い安定単一モード動作を実現。SPEC-01 の均一孔径・単一モード核。

#### 【REF-06】 トポロジー最適化純誘電体極限光局在
- **タイトル**: *Nanometer-scale photon confinement in topology-optimized dielectric cavities*
- **著者**: Marcus Albrechtsen, Babak Vosoughi Lahijani, Rasmus Ellebæk Christiansen et al.
- **書誌**: *Nature Communications*, Vol. 13, 6281 (2022). DOI: `10.1038/s41467-022-33874-w`
- **構造化ダイジェスト**: `materials/extracted/REF-06_Albrechtsen2022_NatCommun_DielectricConfinement.summary.md`
- **概要と物理機構**:
  - 製造制約を組み込んだ逆設計（トポロジー最適化）により、8 nmのSiナノブリッジ（ボウタイ状狭窄部）へ通信波長（1550 nm）の光を濃縮。
  - 純誘電体でモード体積 $V_m \sim 3 \times 10^{-4}\lambda^3$、$Q \sim 1,100$、Purcell因子 $F_p \sim 6 \times 10^3$ を実験実証。ボウタイ型電界増強の設計ベンチマーク。

#### 【REF-07】 決定的アポダイゼーション超高Q 1Dナノビーム
- **タイトル**: *Deterministic design of wavelength scale, ultra-high Q photonic crystal nanobeam cavities*
- **著者**: Qimin Quan, Marko Lončar
- **書誌**: *Optics Express*, Vol. 19, Issue 19, pp. 18529–18542 (2011). DOI: `10.1364/OE.19.018529`
- **構造化ダイジェスト**: `materials/extracted/REF-07_Quan2011_OptExpress_DeterministicNanobeam.summary.md`
- **概要と物理機構**:
  - 1次元フォトニック結晶ナノビームにおいて、孔周期や半径を中央から端へ2次関数的に変化させ、電界包絡線をガウス関数型にアポダイズ。
  - 波数空間で光円錐内の漏れ波成分を指数関数的に抑え、試行錯誤なしに $Q > 10^7$、$V_m \sim 0.5(\lambda/n)^3$ を達成。導波路直結型共振器（SPEC-02）の基礎。

---

### 3.2 【応用・デバイス・熱設計編】

#### 【REF-08A】 埋め込みヘテロ構造 (BH) 電気駆動PCナノレーザー
- **タイトル**: *High-speed ultracompact buried heterostructure photonic-crystal laser with 13 fJ of energy consumed per bit transmitted*
- **著者**: Shinji Matsuo, Akihiko Shinya, Toru Kakitsuka, Kengo Nozaki, Toru Segawa, Tomonari Sato, Yoshihiro Kawaguchi, Masaya Notomi
- **書誌**: *Nature Photonics*, Vol. 4, pp. 648–654 (2010). DOI: `10.1038/nphoton.2010.177`
- **構造化ダイジェスト**: `materials/extracted/REF-08_Matsuo2010_Yamaoka2021_ElectricalThermal.summary.md`
- **概要と物理機構**:
  - InPスラブ内に極微小な活性層（InGaAsP MQW, $2.5\ \mu\text{m} \times 300\ \text{nm}$）を選択埋め込みしたBH構造。
  - スラブ面内に横型 p-i-n 接合を形成し、キャリアを光局在部に高密度注入。閾値電流 $1.2\ \mu\text{A}$、直接変調 40 Gbps、ビット当たりエネルギー 13 fJ/bit を実証。SPEC-02 の電気駆動設計指針。

#### 【REF-08B】 高熱伝導SiC基板接合超高速メンブレンレーザー
- **タイトル**: *Directly modulated membrane lasers with 108 GHz bandwidth on a high-thermal-conductivity substrate*
- **著者**: Suguru Yamaoka, Pandelis Diamantopoulos, Hidetaka Nishi, Takuro Fujii, Shinji Matsuo et al.
- **書誌**: *Nature Photonics*, Vol. 15, pp. 28–35 (2021). DOI: `10.1038/s41566-020-0699-z`
- **構造化ダイジェスト**: `materials/extracted/REF-08_Matsuo2010_Yamaoka2021_ElectricalThermal.summary.md`
- **概要と物理機構**:
  - 断熱性の高い $\text{SiO}_2$ の代わりに、高熱伝導率単結晶 SiC 基板（$\kappa = 490\ \text{W/(m}\cdot\text{K)}$）へ InP メンブレンを原子レベル直接接合。
  - 熱暴走（Thermal rollover）を完全に防ぎ、光子-光子共鳴（PPR）と組み合わせて世界最高の直接変調 3dB 帯域幅 108 GHz（256 Gbps PAM-4）を室温CWで達成。SPEC-02 の AlN/SiC 放熱設計と変調帯域設定の根拠。

#### 【REF-10】 トポロジカル共振器表面発光レーザー (TCSEL)
- **タイトル**: *Topological-cavity surface-emitting laser*
- **著者**: Lechen Yang, Guangrui Li, Xiaomei Gao, Ling Lu
- **書誌**: *Nature Photonics*, Vol. 16, pp. 279–283 (2022). DOI: `10.1038/s41566-021-00930-y`
- **概要と物理機構**:
  - ディラック渦共振器を半導体レーザーに実装し、1550 nm帯で 10 W 級ピーク出力、$<1^\circ$ の超狭発散ビーム、SMSR 60 dB を達成。高出力垂直発光レーザーとしてのトポロジカル利点を実証。

#### 【REF-11】 ナノレーザーレート方程式・Purcell効果・変調限界
- **タイトル**: *Modulation response of nanoLEDs and nanolasers exploiting Purcell enhanced spontaneous emission*
- **著者**: T. Suhr, N. Gregersen, K. Yvind, J. Mørk
- **書誌**: *Optics Express*, Vol. 18, Issue 11, pp. 11230–11241 (2010). DOI: `10.1364/OE.18.011230`
- **概要と物理機構**:
  - Purcell効果による自然放出加速を組み込んだ多モードレート方程式の小信号解析。
  - 極小 $V_m$ による変調帯域拡大は、利得圧縮係数 $\epsilon$、キャリア拡散、および共振器線幅が発光線幅より狭くなった際の実効Purcell因子飽和によって制限される。
  - K因子 $K = 4\pi^2(\tau_p + \epsilon/v_g a)$ によるダンピング限界を明示。SPEC-01/02 の仕様書整合性検証（P1）に不可欠。

---

### 3.3 【数値解析・微小ギャップ解法編】

#### 【REF-09】 FDTDにおける異方性サブピクセルスムージング
- **タイトル**: *Improving accuracy by subpixel smoothing in the finite-difference time domain*
- **著者**: Ardavan Farjadpour, David Roundy, Peter Bermel, Geoffrey W. Burr, John D. Joannopoulos, Steven G. Johnson
- **書誌**: *Optics Letters*, Vol. 31, Issue 20, pp. 2972–2974 (2006). DOI: `10.1364/OL.31.002972`
- **構造化ダイジェスト**: `materials/extracted/REF-09_Farjadpour2006_SubpixelSmoothing.summary.md`
- **概要と物理機構**:
  - 界面に垂直な電束密度法線成分の連続性と平行電場の連続性を両立するため、界面法線射影テンソル $P = \mathbf{n}\mathbf{n}^T$ を用いた調和・算術平均のハイブリッド誘電率テンソルを定式化。
  - 階段状格子（staircasing）による1次誤差 $O(\Delta x)$ を2次収束 $O(\Delta x^2)$ へ回復。
  - Meep の `eps_averaging=True` の理論基盤であり、1〜5 nmのボウタイギャップを 12.5〜18 nm 格子で解析する際の誤差挙動評価と収束確認（P0）の規範。

#### 【REF-12】 誘電体ボウタイ効果: 古典エッジ特異点
- **タイトル**: *The Dielectric Bowtie Effect: Classical Electromagnetic Edge Singularities in Subwavelength Cavities*
- **著者**: Valdemar Bille-Lauridsen, Jesper Mørk
- **書誌**: *arXiv:2607.11613* (2026).
- **概要と物理機構**:
  - 対向する4セクターの誘電体ウェッジ境界条件から特異性指数 $s$ を導出。
  - 特異電界は内側ではナノギャップ幅 $g$ で正則化され、外側ではボウタイの幾何学的長さ $L$ で規格化されることを解明。REF-01 の解析解の厳密な補強理論。

---

## 4. プロジェクトロードマップ（P0〜P3）への適用対応表

```
┌────────────────────────────────────────────────────────────────────────┐
│ P0: ベースライン妥当性確保                                              │
│ ├─ ボウタイギャップ未解像問題への対策 ────── REF-09 (Farjadpour 2006)  │
│ ├─ 解像度・Nring 収束確認 ──────────────── REF-01 (Ouyang 2024)       │
│ └─ ALD TiO2 被覆層のモデル化 ─────────── REF-01 Methods               │
├────────────────────────────────────────────────────────────────────────┤
│ P1: 軽量解析と目標値の再計算                                            │
│ ├─ MPB モアレ導波路バンド計算 ─────────── REF-02, REF-14 (Baba 2008)  │
│ ├─ 共振器–導波路結合の初期設計 ────────── REF-07 (Quan & Loncar 2011) │
│ └─ 閾値・β・変調帯域のレート方程式再計算 ─ REF-11 (Suhr & Mørk 2010)  │
├────────────────────────────────────────────────────────────────────────┤
│ P2: 新アーキテクチャの要素検証                                          │
│ ├─ 案1: Merging-BIC × ディラック渦 ────── REF-04 (Jin), REF-05 (Gao)   │
│ └─ 案2: 埋め込みボウタイ・1Dナノビーム ─── REF-07, REF-08A, REF-12     │
├────────────────────────────────────────────────────────────────────────┤
│ P3: 統合設計・逆設計・試作                                              │
│ ├─ トポロジー逆設計 ─────────────────── REF-06 (Albrechtsen 2022)      │
│ └─ 放熱・電気駆動集積 ───────────────── REF-08A (Matsuo), REF-08B     │
└────────────────────────────────────────────────────────────────────────┘
```
