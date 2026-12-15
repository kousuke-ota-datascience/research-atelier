# 事例評価の派生成果物生成ツール（契約 v1 / v2 / v3 / v4 / v5）

本ツールは、明示的に選択された調査固有の事例記述契約に従い、Review済みの調査結果を再利用可能なJSONへ変換するための任意の補助ツールである。

**新たなcanonical artifactやWorkflow 00 / 10 / 20の完了条件を定義するものではない。** 異なる調査形式には、それぞれの契約またはadapterが必要となる。

## 格納先と責務

- `tools/case_collection/case_assessments/`：生成スクリプト、局所的なJSON Schema、テンプレート、意味論的正規化用プロンプト、単体テストを一体として管理する。Research workflowの正本実装や正本schemaとは分離する。
- `investigations/<INV-ID>/derived/case_assessments.json`：各Investigationから生成した派生成果物を格納する。ツール自体はInvestigation固有のディレクトリに複製しない。

現行architectureの `docs/00_management/0001_research_architecture.md` および `0003_canonical_artifact_chain.md` のsingle-authority ruleに従う。なお、`docs/98_reusable_artifact/` は旧workflow由来の参照資料であり、本ツールの格納先ではない。本ディレクトリの配置はこの補助ツールについての判断であり、リポジトリ全体の新しい正本仕様を追加するものではない。

## 研究方法論・参照Frameworkとの責務境界

[事例収集の参照基準](../../../docs/30_research_methods/case_collection/README.md) に従う。L2は導出方法論、L3は再利用可能な意味論的参照定義、frozen Contextは当該Investigationで採用した定義のauthorityである。本ツールは採択済み定義とAnalysisを読み取って派生成果物に変換する。L3のcurrent revisionを読み込んで過去のInvestigationの定義を置換したり、意味論的定義をツール内で独立管理したりしない。

既存v1はContextがpinした先行Analysisから、v2/v3はContextから定義を取得する。既存の契約別ID・件数制約は抽出・検証の構造契約であり、意味論的な定義元ではない。新規Frameworkへの対応は互換性を保って別途設計する。ディレクトリ移動後も出力先は `investigations/<INV-ID>/derived/case_assessments.json` のままとする。

## ファイル構成

| ファイル | 役割 |
| --- | --- |
| `build.py` | 決定論的な抽出、Review・Finalizationの確認、K → E → Sourceのlineage展開、完全性・schema検証、再生成一致検証 |
| `case_assessments.schema.json` | 派生成果物固有のJSON Schema。正本の `schemas/v2/` とは独立 |
| `case_assessments.template.json` | 出力構造を示すテンプレート。placeholderを含むため、そのままではschemaに適合しない |
| `semantic_normalization.prompt.md` | 任意の意味論的正規化を行うための再利用可能なLLMプロンプト |
| `semantic_overlay.template.json` | 意味論的正規化結果の出力テンプレート |
| `semantic_overlay.schema.json` | 正規化結果（semantic overlay）固有のJSON Schema |
| `test_build.py` | 抽出処理および異常入力拒否の単体テスト |

## 実行方法

Git checkout上でPython 3.10以上と `jsonschema` を使用する。リポジトリのルートから以下を実行する。

```sh
python tools/case_collection/case_assessments/build.py INV-000046
python tools/case_collection/case_assessments/build.py INV-000046 --check
# 生成
python tools/case_collection/case_assessments/build.py INV-000047

# 再生成一致検証
python tools/case_collection/case_assessments/build.py INV-000047 --check
```

第1コマンドは生成、第2コマンドは保存済みJSONと再生成結果の完全一致を検証する。

前提条件は、現行のcommit済みcanonical chainに対する最新のReviewがPASSであること、および同じAnalysis blobについて正本のprojection logがSUCCESSであること。既存のthrough-30 validatorとReview history helperを利用し、正本の判定規則は再実装しない。

v1はfrozen Contextから参照frameworkのRQ / INV / commit / blobを取得し、固定ファクター定義と各事例の採択条件・判定を抽出する。v2はfrozen Context内のカテゴリ定義を使用する。入力形式の変化、ファクターの欠損・重複・順序不整合、参照不整合、Review対象の不一致、Finalizationの未完了を検出した場合は処理を停止する。生成器で入力を暗黙に修正して成功させてはならない。

出力先は `investigations/<INV-ID>/derived/case_assessments.json` である。生成時刻に依存する値は追加せず、同じcommit済み入力から同一バイト列を生成する。事例数は入力から取得し、固定値としない。R1～R4の4条件は本事例比較固有の契約であり、異なる採択条件を用いる場合はadapterまたは契約versionを明示して対応する。

`factor_framework` には定義の原文を保持する。v1の定義文に含まれるK参照はframework側のInvestigationに属し、事例側のK参照とは別の名前空間である。v2は当該Contextの定義に従う。

## フィールドの意味と保持規則（v1。v2の差異は末尾を参照）

- `canonical_line` と `analysis_line` は、Review済み `working_answer.text` の原文行と1始まりの行番号を表す。JSONファイル自体の行番号ではない。
- `assessment_text` は部分的に確認できた事実、未知の情報、限定条件、留保を含む判定文全体を保持する。`value` は該当する行でのみこの文を格納し、それ以外は `null` とする。原文は削除しない。`limitations: null` は限定条件を別フィールドへ抽出していないことを意味し、限定条件が存在しないことを意味しない。
- `canonical_status` はAnalysisに記録された原文の判定ラベルである。「未知」を `undetermined` に対応付けても、適用可否自体が未知なのか属性値のみが未知なのかは推測しない。混合判定ではサブタスクごとの原文を保持する。`reported` は行全体の原文ラベルに由来する区分であり、各節がすべて確立済みの事実であることを保証しない。
- `reference_role: confirmation_scope` は未知・未確認の判定に用いた確認範囲を示す。K / E / Sourceへの参照は推移的なlineageであり、未知の属性に対する肯定的証拠を意味しない。`basis` も原文の根拠範囲を保持する。事例見出しの `source_refs` と各判定行の参照は区別する。
- 生成時に数値推定、再分類、新規Evidenceの取得、意味論的な再判断は行わない。

## 任意の意味論的正規化

後続分析で属性値の分解が必要な場合のみ、プロンプトとoverlayテンプレートを使用する。入力としてbaseline JSON、正確なファイルバイト列のSHA-256（例えば `sha256sum` で取得）、対象のcase ID・factor IDを渡す。結果はbaselineとは別の非正本artifactとして保持する。

```sh
python tools/case_collection/case_assessments/build.py INV-000046 --overlay path/to/semantic_overlay.json
```

この検証ではbaselineの再生成一致、schema、参照先、原文抜粋との一致を確認する。フィールド名や属性への帰属の意味論的妥当性は機械検証だけでは保証できないため、利用前に別途人間またはsemantic reviewによる確認が必要である。overlayをbaselineへ自動統合・承認してはならない。今回の原文保持型baselineの生成にはoverlayを必要としない。

将来Working Answerの形式が本契約から外れた場合は、処理を停止し、テスト済みの決定論的adapterを追加するか、承認済みAnalysisから原文参照を保持した意味論的抽出を別途レビューする。LLMプロンプトでparserの失敗を暗黙に回避したり、正本を変更したりしてはならない。

CSVはJSONからの派生projection（1事例×1ファクターを1行とする形式）であり、独立した正本ではない。


## 製造品質分析のカテゴリ記述契約 v2

INV-000047のようにfrozen Contextで「事例記述軸は本調査固有の次の9カテゴリとする。」を明示し、R1〜R4の定義とD01〜D09を持つ調査を対象とする。外部framework pinとの併存は拒否する。v1は従来どおり外部framework pinに従う。適合しない入力に対して自動推測によるfallbackを行わない。

- `category_adapter.py`：Contextの採択条件とカテゴリ定義、Working Answerの事例節を厳密に抽出し、採択表と照合する。K参照の範囲表記を展開し、共通lineage関数でE・Sourceへ解決する。
- `case_assessments.categories.schema.json`：v2の局所schema。契約名は `manufacturing_quality_categories_v2`。v1出力は変更しない。
- `case_assessments.categories.template.json`：v2構造の例示（placeholderを含みそのままではschemaに適合しない）。
- `test_category_adapter.py`：厳密抽出、参照・表・採択条件の矛盾拒否の単体テスト。

v2では採択区分に `factor_analysis`（要因分析）を追加する。各採択条件の原文ラベルと正規化ラベルを記録するが、個別R条件ごとの根拠行は正本に存在しないため、共有するcase scopeを `reference_role: case_scope` として明示する。個別条件の `assessment_text` はnullとし、事例全体の判定理由は `assessment_reason` に原文のまま保存する。

D01〜D09はカテゴリ内に複数の既知・未知・留保・推論を含む。v1の行単位判定を流用せず、`canonical_status`、`applicability`、`epistemic_status`、`value`、`limitations` はnullとする。これは未抽出・原文に明示されない構造化フィールドを意味し、個別属性の未知・非該当を意味しない。カテゴリ記述全体と原文行、行番号、K/E/Source参照を保存する。 `reference_role: category_scope` はカテゴリの原文参照範囲であり、個別属性すべての肯定的証拠ではない。

後続の属性分離が必要なら共通のsemantic overlayを使う。D01〜D09を対象キーとして指定できるが、属性の意味論的判断は別途レビューを要する。v2の9カテゴリは検証済みの汎用taxonomyではない。


## 研削品質保証・状態基準保全のカテゴリ記述契約 v3

INV-000048のfrozen Contextにある「固定記述軸は合意済みの10カテゴリとする。」を契約選択の起点とする。D01〜D10とR1〜R3、R4-A/R5-A、R4-B/R5-Bの7条件を原文のまま抽出し、個別事例と表の判定を照合する。外部framework pinやv2契約との併存を拒否する。事例数は入力由来。

```sh
# 生成
python tools/case_collection/case_assessments/build.py INV-000048

# 再生成一致検証
python tools/case_collection/case_assessments/build.py INV-000048 --check
```

- `grinding_adapter.py`：共通review_gate・lineageを使用する厳密抽出adapter。2経路と共通条件の整合を確認する。近接/除外の意味論的区分は正本に従い、生成器で再判定しない。
- `case_assessments.grinding.schema.json`：局所schema（3.0.0、`grinding_quality_cbm_categories_v3`）。
- `case_assessments.grinding.template.json`：出力形の例示。placeholderを含むためそのままではschemaに適合しない。

v2と同じくRの根拠はcase scope、Dの根拠はcategory scopeを示す。カテゴリ全体に単一の認識状態・適用可否を割り当てずnullを保持する。採択区分の原文補足はeligibility_detailに保存する。条件定義の順はContext、判定の順はAnalysisに従う（条件IDで結合）。個別属性の意味論的抽出は別工程であり、baselineの自動補完をしない。v1/v2の既存成果物は固定された研究成果として保持する。過去のInvestigationの一律再生成を新規研究資産の改善条件としない。


## Context定義型カテゴリ記述契約 v4

`INV-000049` の6カテゴリを含む、frozen Contextで「採択済みのNメジャーカテゴリを全事例の固定記述軸とする。」と宣言し、個別の `Dxx 名称：定義` と `R番号：条件` を持つ調査向けの書式契約。N・事例数・カテゴリ名・採択条件数は入力から抽出する。6カテゴリ固有の意味論的定義はツールやSchemaに埋め込まない。既存v1〜v3のdispatchと併存する曖昧な契約は拒否する。

- `context_category_adapter.py`：Context定義、Analysisの「回答と採択判定」内の事例見出し、採択区分・Tier・R判定・理由・D記述と表を照合。全R確認済みと主要採択の整合、カテゴリ数・ID・名称・順序、K/E/Source lineageを検証する。
- `case_assessments.context_categories.schema.json`：件数可変の構造契約（4.0.0、`context_categories_v4`）。Context依存の件数・順序・整合はadapterで検証する。
- `case_assessments.context_categories.template.json`：構造の例示。定義はplaceholderのみ。
- `test_context_category_adapter.py`：2カテゴリ・1条件の合成入力による可変件数と欠損・重複・表矛盾・参照逸脱等の拒否を検証。

`canonical_tier` はTier表記の原文であり序列・数値化は行わない。採択区分の「近接・確認保留」は既存の `near_match` に対応させ、保留と不適合の違いは各R判定と原文理由を保持する。R判定はcase scope、D記述はcategory scope、理由は明示されたK参照範囲を保持する。単一カテゴリ全体に原典報告・未知・非該当等を機械的に付与しないため、v2/v3と同様に構造化されていない状態・値はnullとし、原文を完全に保存する。表行・見出し・理由・各判定行の1始まりの行番号も保持する。

これは共通の**書式**への対応であり、異なる事例収集方法や任意の自由記述への普遍的なparserではない。未対応書式を推測で処理しない。L3は上流の参照資料で、実行時の定義元は当該frozen Contextである。

```sh
python tools/case_collection/case_assessments/build.py INV-000049
python tools/case_collection/case_assessments/build.py INV-000049 --check
```

既存の調査結果は変更しない。新規契約の構造テストと対象Investigationの生成・Schema・lineage検証を行う。意味論的な再分析は行わない。


## 探索的事例比較のContext定義型カテゴリ契約 v5

INV-000051（RQ-000049）の8カテゴリおよびINV-000052（RQ-000050）の10カテゴリを含む、固定記述軸を採択し部分技術を含める探索的事例比較向けの書式契約。Contextの「採択済みのNカテゴリを全事例の固定記述軸とする。採択条件と記述軸は別に扱い、部分技術も含める。」または「採択済みのNカテゴリを全事例の固定記述軸とし、事例採択条件とは区別する。」という明示的宣言とDxx定義を用いる。v4の全R条件充足型の採択判定とは異なり、既存のInclude/Excludeを原文保持し、事例の直接／隣接区分から完全適合や除外を推測しない。カテゴリ数・名称・事例数は固定しない。

- exploratory_category_adapter.py: 明示された「## 事例別記述」節の事例見出し、区分、全カテゴリ記述を抽出し、順序・件数・参照を厳密に検証する。区分は原文を保持し、K/E/Source lineageを共通関数で解決する。
- case_assessments.exploratory_categories.schema.json / .template.json: 局所構造契約（5.0.0、exploratory_context_categories_v5）とplaceholderを含む例示。
- test_exploratory_category_adapter.py: 合成入力で書式、件数、参照範囲、schemaおよび決定論的抽出を検証する。

v4同様、カテゴリ全体の認識状態・適用可否・値は機械的に分類せずnullとし、原文記述・行番号とcategory_scopeを保持する。未知・未確認の原文を肯定的証拠に変換しない。Review・Finalization gateは既存共通関数を変更せず適用する。v1〜v4の成果物は変更しない。

```sh
python tools/case_collection/case_assessments/build.py INV-000051
python tools/case_collection/case_assessments/build.py INV-000051 --check
```

INV-000052の修正追記のように、1カテゴリ行に複数の明示的なK参照群がある場合は、各群を検証し出現順で重複を除いた和集合をlineageとする。行内の原文、既存のcase scope、K/E/Source整合性を保持し、未知値を推定しない。単一参照群の従来出力は変更しない。

```sh
python tools/case_collection/case_assessments/build.py INV-000052
python tools/case_collection/case_assessments/build.py INV-000052 --check
```

事例区分行では、直接／隣接ラベルとK参照の間の句点で終わる補足説明も許容する。補足を含む `canonical_scope_line` を原文のまま保持し、区分や根拠を補足から推測しない。


INV-000056型の事例概要KU＋事例固有詳細KUの構成では、区分行のKUが詳細KUの全Evidenceを包含する場合に限り、カテゴリ行に明示された詳細KUを `knowledge_unit_scope` に加える。詳細KUのstatementは当該case IDと空白で始まり、Working Answerから参照され、全Evidenceが区分行のlineage内であることを必須とする。`canonical_scope_line` は区分行原文のまま保存し、範囲外Evidence・別事例ラベル・未参照KUは拒否する。既存の区分行内参照のみの出力は変更しない。意味論的な再分類やEvidence追加は行わない。
