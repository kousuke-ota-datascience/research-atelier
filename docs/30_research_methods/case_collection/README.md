# 事例収集に関する研究方法論と参照基準

## 目的・位置付け

事例収集型の研究で、対象領域と Research Question (RQ) に適した事例構成ファクタを導出し、比較可能な記述枠組みを設計するための要参照資料を管理する。

本ディレクトリは研究基盤の仕様ではない。Research Atelierのmanagement document、Workflow、Schema、Validatorのauthorityを変更しない。分類体系の普遍性や網羅性を保証するものでもない。

| 階層 | 責務 |
| --- | --- |
| Layer 1 | 既存の研究基盤仕様（[management](../../00_management/0001_research_architecture.md)、Workflow等）。本ディレクトリの外部。 |
| Layer 2 | 領域横断的な方法論。 |
| Layer 3 | 領域固有の参照Framework。 |

## 要参照資料

- [L2: 事例構成ファクタ導出方法論](L2_methodology/case_factor_derivation.md) — 新規事例収集の記述軸を策定するとき必ず参照する。
- [L3: 異常検知・故障予測](L3_frameworks/anomaly_detection_failure_prediction.md) — INV-000045の探索結果、INV-000046での適用。
- [L3: 製造不良の要因分析](L3_frameworks/manufacturing_quality_analysis.md) — INV-000047の固定9カテゴリ。
- [L3: 研削品質保証・状態基準保全](L3_frameworks/grinding_quality_cbm.md) — INV-000048の固定10カテゴリ。
- [L3: 調達リードタイム予測](L3_frameworks/procurement_lead_time_prediction.md) — 6カテゴリ採択済み（Context未freeze・実事例による検証は未実施）。

## 参照手順

1. 事例収集のRQと対象領域を明確にする。
2. L2を必ず参照し、関連するL3を選択する。適切なL3がなければ新規導出する。参照しない場合もその理由を記録する。
3. L2の基本構造とRQから記述軸を導出し、既存L3からの維持・変更・追加・除外の根拠を説明する。
4. Humanが採択した記述軸・参照ドキュメントのpath/revision・導出根拠を既存のInvestigation Context（assumptions等）に記録し、現行手続きでfreezeする。
5. 事例収集・分析は当該frozen Contextに従う。結果から得た知見は将来のL2/L3の改善候補とする。

これは事例収集における手続き上の参照基準であり、機械的強制を実装したものではない。

## 既存成果物との関係

L3は過去の研究成果や採択済み記述軸を再利用するための参照資料である。元の定義と再整理を区別し、出典revisionを保持する。個々のInvestigationの正本は現行architectureに従う。L2/L3の改訂は既存frozen ContextやAnalysisを遡及変更しない。参照Frameworkの更新を個別調査の採択とみなさない。
