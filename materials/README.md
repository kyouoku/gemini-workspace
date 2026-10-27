# materials ディレクトリ概要

本ディレクトリは、本研究室プロジェクト（モアレフォトニック結晶、幾何学的特異点ナノ構造、誘電体ボウタイ極限光局在、トポロジカル共振器、半導体ナノレーザー）の理論基盤・設計・シミュレーションに必要な文献・論文・技術資料を保管・管理するインプット資料格納先です。

---

## ディレクトリ構成

- **`LITERATURE_DATABASE.md`** … 【総合文献データベース】収集した全論文・記事の書誌情報、DOI、物理機構、パラメータ、ロードマップ対応表
- **`ボウタイ型モアレフォトニック結晶共振器.pdf`** … 【REF-01 原典】Ouyang et al., *Nature* 632, 287–293 (2024)
- **`extracted/`** … 【構造化ダイジェスト群 (`*.summary.md`)】
  - Antigravity が大型文献・論文PDFから主要数式・パラメータ・境界条件・ベンチマーク数値を凝縮したミュー（Muse）参照用の軽量サマリー（3,000〜5,000字）。
  - ミューは論文原本を直接読まず、本フォルダ配下の `*.summary.md` を `input.files` として参照します。

---

## 格納されている構造化ダイジェスト一覧

| ファイル名 | 対象文献 / 資料 | 主な内容 |
| :--- | :--- | :--- |
| **`REF-01_Ouyang2024_Nature.summary.md`** | Ouyang et al., *Nature* 2024 | 特異点誘電体ナノレーザー（$V_m \sim 0.0005\lambda^3$, 1 nmギャップ, ALD $\text{TiO}_2$） |
| **`REF-02_Mao2021_NatNanotechnol.summary.md`** | Mao et al., *Nat. Nanotechnol.* 2021 | モアレ超格子マジックアングルレーザー（フラットバンド面内閉じ込め） |
| **`REF-03_Ma2023_FundamRes.summary.md`** | Ma et al., *Fundam. Res.* 2023 | ツイスト格子超高Q値ナノ共振器（$Q > 2.9 \times 10^{11}$, 波数空間モードロッキング） |
| **`REF-04_Jin2019_Nature_MergingBIC.summary.md`** | Jin et al., *Nature* 2019 | 連続体中束縛状態の合体（Merging-BIC, 放射損失抑制 $Q \propto k^{-6}$） |
| **`REF-05_Gao2020_NatNanotechnol_DiracVortex.summary.md`** | Gao et al., *Nat. Nanotechnol.* 2020 | ディラック渦トポロジカル共振器（一般化ケクレ変調・大面積単一モード） |
| **`REF-06_Albrechtsen2022_NatCommun_DielectricConfinement.summary.md`** | Albrechtsen et al., *Nat. Commun.* 2022 | トポロジー最適化純誘電体極限光局在（8 nm Siナノブリッジ, $V_m \sim 3\times 10^{-4}\lambda^3$） |
| **`REF-07_Quan2011_OptExpress_DeterministicNanobeam.summary.md`** | Quan & Lončar, *Opt. Express* 2011 | 1Dフォトニック結晶ナノビームの決定的アポダイゼーション設計（$Q > 10^7$） |
| **`REF-08_Matsuo2010_Yamaoka2021_ElectricalThermal.summary.md`** | Matsuo 2010 / Yamaoka 2021 | 埋め込みヘテロ構造 (BH) 電気駆動PCレーザー ＆ 高熱伝導SiC基板接合放熱設計（108 GHz） |
| **`REF-09_Farjadpour2006_SubpixelSmoothing.summary.md`** | Farjadpour et al., *Opt. Lett.* 2006 | FDTDにおける異方性サブピクセルスムージング（微小ギャップ解像・2次収束） |
| **`research_policy.summary.md`** | `research_policy.md` | 本研究室研究方針書の要約（ミュー参照用） |
| **`run_sim_interface.summary.md`** | `simulation/` コード群 | FDTD・HarminvシミュレーションのAPI仕様・入出力仕様 |
| **`SPEC-01_MPHC-DV-MBIC.summary.md`** | 新アーキテクチャ案1 | 均一孔径「Merging-BIC × ディラック渦」モアレ超格子レーザー仕様サマリー |
| **`SPEC-02_AML-EB-MPhC.summary.md`** | 新アーキテクチャ案2 | 断熱アポダイズ・エピタキシャル埋め込みボウタイ1Dモアレナノビーム共振器仕様サマリー |

---

## 運用ルール
- 新規の論文PDFや大容量測定データを投入した際は、Antigravity（A-1タスク）が直ちに `extracted/` 配下に `*.summary.md` を作成し、`LITERATURE_DATABASE.md` および `research_policy.md` §10 に登録します。
