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

- [L3: 対話的情報探索](L3_frameworks/interactive_information_exploration.md) — RQ-000049の8カテゴリ採択済み（INV-000050の探索結果を参照、当該定義での事例比較は未完了）。

## 参照手順

1. 事例収集のRQと対象領域を明確にする。
2. L2を必ず参照し、関連するL3を選択する。適切なL3がなければ新規導出する。参照しない場合もその理由を記録する。
3. L2の基本構造とRQから記述軸を導出し、既存L3からの維持・変更・追加・除外の根拠を説明する。
4. Humanが採択した記述軸・参照ドキュメントのpath/revision・導出根拠を既存のInvestigation Context（assumptions等）に記録し、現行手続きでfreezeする。
5. 事例収集・分析は当該frozen Contextに従う。結果から得た知見は将来のL2/L3の改善候補とする。

これは事例収集における手続き上の参照基準であり、機械的強制を実装したものではない。

## 既存成果物との関係

L3は過去の研究成果や採択済み記述軸を再利用するための参照資料である。元の定義と再整理を区別し、出典revisionを保持する。個々のInvestigationの正本は現行architectureに従う。L2/L3の改訂は既存frozen ContextやAnalysisを遡及変更しない。参照Frameworkの更新を個別調査の採択とみなさない。

## 責務境界と変更管理（2026-12-01採択）

| 管理対象 | 定義・責務の所在 |
| --- | --- |
| ファクタの導出原理 | L2 Methodology |
| 再利用可能なファクタの意味論的参照定義 | L3 Framework |
| 個別Investigationで採用する定義 | Humanが採択したInvestigation Context（freeze後はGit `00_context.json`） |
| 個別事例の属性・評価結果 | `30_analysis.json` |
| 抽出・変換・構造契約・検証 | [tools/case_collection/case_assessments/](../../../tools/case_collection/case_assessments/README.md) |
| 再利用可能な事例評価データ | `investigations/<INV-ID>/derived/case_assessments.json`（派生成果物） |

今後の事例収集ではL3を上流の参照定義とし、RQ固有の調整・Humanによる採択を経て、Contextに参照元のpath/commit/blob SHA、採択定義、差分とその理由を記録する。L3の更新は過去のfrozen Contextに波及させない。L3が未整備の領域ではL2に従って候補を導出する。既存INV-000045〜INV-000048等はL3整備前に成立しており、元のInvestigation artifactが定義の由来である。この歴史的provenanceと既存の参照契約を保持する。

調査中にファクタの不足を発見した場合、次の区別を行う。

| 変更の種類 | 対応 |
| --- | --- |
| 既存定義の適用漏れ・Evidence等の取りこぼし | Contextを変更せず、既存のrepair規則に従う。 |
| 調査固有の定義変更 | L3は変更せず、draft Contextをrefineする。freeze後の意味変更は新しいInvestigationを要する。 |
| 領域共通のFramework改善 | 根拠となる事例・Evidenceと差分を記録し、一般化の妥当性を検討してHumanが改訂を採択する。改訂L3を将来のContextの参照元とする。 |
| 領域横断的な方法論の改善 | 複数領域の知見・反例等を検討し、Humanが採択した改善をL2へ反映する。 |

L3の改訂を先行させることも、調査固有の新Contextで変更案を検討・検証してからL3へ反映することもできる。後者は単純な転記ではなく、一般化の妥当性を別途判断する。参照定義、frozen Context、分析結果間の自動同期は行わない。Context変更・repair・RQ identityの判断は[既存のversioning規則](../../00_management/0002_investigation_versioning.md)に従う。ツールは意味論的定義を独自管理せず、過去の派生成果物をcurrent L3から再解釈しない。

本節は事例収集の参照・変更管理方針であり、Research Atelier本体のWorkflow、Schema、Validatorの新規完了条件を追加するものではない。
