# 情報探索における利用者文脈の推論と支援方法の選択 — 事例構成ファクタ

状態: RQ-000051 に対する10カテゴリをHumanが採択済み（2026-12-08）。網羅性・最適性は未検証。

## 目的
初期入力や対話等の限定的観測情報から情報要求の背景にある利用者文脈を推論し、適切な情報探索・支援方法を選択する実装・研究事例を比較する。図書館・書籍探索への応用を念頭に、隣接領域の構成技術を含む。

## 導出根拠
[L2方法論](../L2_methodology/case_factor_derivation.md)（blob 0435c61f085651cad0f6d3ed2fd9a01667dc6e59）、[対話的情報探索L3](interactive_information_exploration.md)（blob cd09a5530ecb553eab174b7653f030c3ddce0e57）、[学習者状態・教材要件推論L3](knowledge_mediated_learning_resource_inference.md)（blob 786628a3a8b224778373e37bf3b31a942099632d）を参照。現象・問題設定はD01、情報はD02–D05、問題設定・意思決定はD03・D06–D08、計算機構はD09、評価はD10。学習者状態に限定したLearner ModelingをUser Context Modelingへ一般化し、Learning Gap & Material MatchingをContext Inference、Query Formulation & RetrievalをSupport Selection & Routingへ再構成した。推論対象と選択される支援が教材に限定されないためである。

## 採択済み10カテゴリ

| ID | カテゴリ | 定義・記述対象 |
| --- | --- | --- |
| D01 | Problem Formulation | 問題設定・入出力 |
| D02 | Information Sources | 観測情報・外部情報源 |
| D03 | User Context Modeling | 利用者文脈の構成要素・状態表現 |
| D04 | Knowledge Representation | 推論に用いる背景知識の表現 |
| D05 | Knowledge Acquisition & Construction | 背景知識の獲得・構築・更新 |
| D06 | Context Inference | 利用者文脈の推論機構 |
| D07 | Interactive Elicitation | 追加質問・情報取得・状態更新・停止条件 |
| D08 | Support Selection & Routing | 支援方法の選択・振り分け |
| D09 | Computational Methods & Models | 計算手法・アルゴリズム・モデル |
| D10 | Evaluation & Limitations | 評価方法・評価結果・適用限界 |

## 分類境界
- D02は情報源、D03は利用者状態の表現、D04は背景知識の表現、D05は背景知識の構築・更新。
- D06は利用者文脈に関する推論、D07は追加情報の取得・対話政策、D08は必要な支援の選択。D09は各機能を実現する計算機構。
- 重点UCは概念探索、習熟度に応じた教材探索、地域情報・司書相談、福祉・行政等との連携。4つは排他的・網羅的な分類ではない。
- 初期入力だけで文脈を一意に識別できるとは仮定しない。状況の推論と支援の適切性の判断を区別する。
- 図書館・書籍探索の直接事例と技術的参照事例を区別する。全機能の実装を事例採択の必須条件とはしない。
- 原典報告、分析上の推論、未確認・未報告、非該当を区別する。マイナーファクタは固定しない。

## Provenance
2026-12-08にHumanがResearch Topic、RQ、Investigation Contextおよび10カテゴリを採択。仮想ユースケースによる論理的検討に基づく候補の採択であり、経験的妥当性の検証ではない。
