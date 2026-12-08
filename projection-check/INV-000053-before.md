# Working Answer

## Answer

今回の調査では19 Source・118 Evidenceから18事例・参照規格を比較した。直接事例11件は図書館・書籍探索分野の部分技術、運用、モデル又は調査であり、すべてが自動文脈推論と振り分けの両方を実装しているわけではない。隣接事例7件は対話検索、学習評価・推薦、意図分類、社会支援紹介及び参照規格である。Inform USAは実装評価ではなく規格として比較する。探索的選定であり網羅性・飽和は主張しない。

## 横断分析

D01・D03・D06：初期入力から推定する対象を区別する必要がある。検索の主題・ファセット（K0003、K0004）、校正回答に基づく能力と測定SE（K0005、K0006）、技能別評価と教材需要（K0007、K0008、K0009）、選好（K0010、K0011）、意図クラス候補（K0013、K0014）、実質的レファレンスか否か（K0018、K0019）、難易度（K0025、K0026）、本人報告の社会的ニーズ（K0030、K0031）は別の目的変数である。質問の複雑性を語数・所要時間で事後分類する研究（K0015、K0016）もあるが、それを初期発話で識別できるとはいえない。司書の業務知識では質問者文脈・期待成果物・主題・専門性が参照される（K0012、K0017）。危機と自己同一性、自己決定・孤立・トラウマへの配慮（K0020、K0028）は人手サービスの観点であり、心理・健康状態の自動推定の根拠ではない。

D02・D04・D05：背景知識は単一の知識グラフに限定されない。書誌・分類・レビュー・タグを別フィールドに保持するファセット型（K0001）、検索トピック・QA収集型（K0003）、心理測定の校正項目バンク（K0005）、技能・教材・前提関係を明示するKG（K0007、K0008）、利用者・知識点・コースと選好ログ（K0010）、専門家による分類軸・サービスプロフィール候補（K0012、K0015、K0017）、図書館の事例・コレクション・館プロフィール（K0021、K0027）、組織・所在地・サービス・資格・受付手続・更新履歴を持つ社会資源DB（K0023）がある。特に地域依存情報と支援機関情報は、主題知識だけでは受付可否や到達性を判断できない。Pomerantzらの地理位置の除外と横浜の居住・在勤・在学条件は対象と目的が異なり、単一の普遍的文脈重要度を導けない（K0017、K0027）。災害の旧地名・発生年・地域資料は検索文脈であり、現在の居住地や相談先資格とは区別する（K0021、K0027）。

D07：情報取得には利用者自身のファセット操作（K0001）、検索性能を用いる質問順位付け（K0003）、情報量又は期待事後分散とSE停止（K0005）、報酬による質問／推薦選択（K0010）、校正された候補集合による確認又は曖昧性通知（K0013）、専門職の傾聴・ニーズ探索（K0022）、構造化スクリーニングと希望者の追跡（K0030）がある。ただしQulacの実会話停止は未検証、CAFTの実平均21.3項目は少数自由質問の精度を示さず、CICCの周辺被覆率は個別保証ではない（K0004、K0006、K0014）。追加質問の必要性は分類確度だけでなく、回答が支援選択を変えるか、質問負担やセンシティブ情報の取得に見合うかを判断する設計仮説とする。

D08・D09：選択の階層を分離する。検索内のファセット・再検索（K0001、K0003）、教材又は次テストの選択（K0005、K0008、K0010）、分類結果に応じた応答・確認（K0013）、司書・専門分野・対応者への振り分け候補（K0017、K0019、K0025）、地理・受付・回答可能範囲による運用判断（K0027）、社会福祉職との連携、情報提供・紹介・フォローアップ（K0022、K0024、K0028、K0029、K0030）が見られた。使用モデルはファセット・語彙検索、BERT、IRT/DBN、グラフ・LLM、DQN、conformal prediction、RF等と、人手判断・運用規則・規格である。サービス選択は、推定文脈だけでなく支援先の能力・資格・所在地・対応可能性を参照して決める必要があるという設計上の推論である。

D10：検索MRR、能力SE・誤差、推薦NDCG、分類precision/recall、難易度AUC、利用者・職員意見、サービス受領・ニーズ充足は互換でない。Qulacの19%ファセット悪化、ACDGのHR@15劣化、CICCの通常・範囲外トレードオフ、Walker・Colemanのテスト最大AUC .7174と質問種別差、AHRQで紹介到達が少数という反証的知見を保持する（K0004、K0011、K0014、K0026、K0031）。INEXで目的指向課題に有意差がなく、Wangの二値分類が高recallでも多カテゴリ紹介は未実装である（K0002、K0019）。これらは各部品の実現可能性・限界を示すが、統合的支援システムの最適性は示さない。

## 4重点ユースケースへの対応

UC1：曖昧語の探索にはINEXとQulac、確認判断にはCICCを参照できる。初期目的の多義性を明示して候補・ファセットを提示し、利用者操作又は確認回答で更新する。検索改善しない場合もあるため、無条件な質問追加は正当化されない（K0001、K0002、K0003、K0004、K0013、K0014）。

UC2：能力と教材要件の推論にはCAFT、Wang・Hanを参照し、選好に基づく質問政策にはACDGを参照できる。自己申告レベルと技能別能力、選好と必要教材を分け、領域別校正・少量自由対話での評価が必要。既存調査で実装されたものは統合図書探索ではない（K0005、K0006、K0007、K0008、K0009、K0010、K0011）。

UC3：自治会防災などでは地域・年代・資料所蔵に関する不足情報を確認し、レファレンス事例・調べ方・地域資料・参加館情報を使う。回答者・サービスの専門性による割当候補と地域の受付規則を参照し、質問の難易度は補助指標に留める。電子検索の不足から司書相談への自動切替を実証した事例は未確認（K0012、K0017、K0021、K0025、K0026、K0027）。

UC4：家族の介護等では、本人・関係者・求める支援の区別、本人の希望・同意、資源の資格・受付を確認する。危機・健康状態を無断で診断せず、図書館の情報支援、社会福祉職・行政への案内を必要に応じ選択する設計候補。人的連携は実在するが、初期クエリからの自動ニーズ推定と適切な連携の実証ではない。紹介後の実受領と未充足理由も評価する（K0020、K0022、K0023、K0024、K0027、K0028、K0029、K0030、K0031）。

## 設計への含意（仮説）

観測情報、文脈仮説、支援選択を別のデータ構造とする。観測には根拠・取得時点・本人申告か推定かを保持し、文脈は主題・目的・成果物・技能・制約・地域・本人と関係者・明示ニーズ等を必要な場合だけ表現し、未確定・複数併存を許す。背景知識は主題・教材・資料・サービスの別体系を明示し、対応能力、地域、資格、受付、出典、更新時点を管理する。追加質問は支援選択を変える未確定情報の解消価値と負担を比較し、候補提示・検索・教材評価・司書相談・専門職案内・保留を行動集合とする。高リスクな支援では人手確認と本人の選択・同意を優先する。これは事例から導出した候補であり、固定的な実装仕様や実証済みの最適方式ではない（K0001、K0003、K0005、K0007、K0010、K0013、K0017、K0021、K0022、K0023、K0024、K0027、K0028、K0030、K0031）。

評価では文脈候補の妥当性、校正・範囲外、質問負担、検索・教材適合、支援選択正確性と誤紹介・見逃しコスト、実際の受領・未充足・利用者の自己決定を分離する。専門職判断の一致を独立真値と同一視せず、複数の適切な支援経路も許す。4UCのシナリオと未知・複合UC、地域・年齢等の分布差を用いて段階別及びEnd-to-End評価する必要がある。統合システムでの検証は次の課題である（K0004、K0006、K0009、K0011、K0014、K0016、K0019、K0024、K0026、K0031）。

## 事例別記述

採択済みD01–D10を全18件に固定適用した。未確認は不存在を意味しない。部分技術・人手運用・規格を直接の実装証拠と混同しない。

### C01 INEX Interactive Social Book Search 2014

- 事例区分：直接事例（K0001、K0002）
- D01 Problem Formulation：探索目的が明確又は不明確な書籍選択課題で、多段階UIと基準UIを比較。（K0001）
- D02 Information Sources：書誌属性・DDC・件名、タグ・レビュー・評価、クエリと操作ログ。（K0001、K0002）
- D03 User Context Modeling：利用者が選択する探索段階、ファセット、選択済み書籍が状態の手掛かり。目的の自動推定は未確認。（K0001、K0002）
- D04 Knowledge Representation：ISBN単位XMLに書誌・分類・利用者生成情報を分離保持。（K0001）
- D05 Knowledge Acquisition & Construction：Amazon書籍記述にLibraryThing情報を付加。DDC付与率61%、件名ノイズあり。（K0001、K0002）
- D06 Context Inference：自動的な目的・文脈分類ではなく利用者が探索段階を選ぶ。（K0001）
- D07 Interactive Elicitation：並列ファセット、絞り込み、選択済み書籍の見直しで探索範囲を具体化。質問選択・停止は未確認。（K0001）
- D08 Support Selection & Routing：Explore、Focus、Refineと類似書籍探索。利用者主導で切り替え。（K0001）
- D09 Computational Methods & Models：PyIRE、Elasticsearch、ファセット検索、選択済み書籍への類似性。（K0001）
- D10 Evaluation & Limitations：41名。非目的指向課題の収集数中央値2対1で有意差、目的指向・検索回数等では有意差なし。小規模短期で、潜在目的推定や支援選択精度は未評価。（K0002）

### C02 Qulac（Aliannejadiら）

- 事例区分：隣接事例（K0003、K0004）
- D01 Problem Formulation：曖昧なWeb検索クエリを質問で明確化し文書検索を改善する。（K0003）
- D02 Information Sources：TREC 198トピック・762ファセット、クラウド作成QA1万超、過去QA、検索結果と関連性。（K0003）
- D03 User Context Modeling：原クエリと質問回答履歴を用いる情報要求表現。生活状況の真値は対象外。（K0003）
- D04 Knowledge Representation：トピック・ファセット・質問回答ペアと文書の関連性判定。（K0003）
- D05 Knowledge Acquisition & Construction：検索結果等を参照したクラウド質問生成・評価・不足候補追加、BERT微調整。（K0003）
- D06 Context Inference：原クエリと履歴・候補・検索性能の特徴に基づく質問順位付け。（K0003）
- D07 Interactive Elicitation：質問候補検索・NeuQSによる選択・回答取得を反復するが停止判断は未検証。（K0003、K0004）
- D08 Support Selection & Routing：回答後の文書再検索。司書・専門職への振り分けは対象外。（K0003）
- D09 Computational Methods & Models：BERT-LeaQuR、NeuQS、言語モデル補間とKL順位付け。（K0003）
- D10 Evaluation & Limitations：MRR .3625対.2715、45%改善・19%悪化。oracle本文P@1相対158%と抄録170%超に不一致。人工履歴・固定ターンのため実利用への外挿は不可。（K0004）

### C03 CAFT（Choi・McClenen）

- 事例区分：隣接事例（K0005、K0006）
- D01 Problem Formulation：統計学の二標本t検定に関する適応形成評価・次テスト選択。（K0005）
- D02 Information Sources：40校正項目、観測回答、410人校正・1000人模擬・120人実評価。（K0005、K0006）
- D03 User Context Modeling：IRT潜在能力と測定SE、DBNの時系列学習段階。（K0005）
- D04 Knowledge Representation：項目難易度・識別力、能力分布、状態遷移・観測条件付き分布。（K0005）
- D05 Knowledge Acquisition & Construction：回答によるGRM校正、EFA/CFA・Q3・S-X²評価。項目開発機能は未実装。（K0005、K0006）
- D06 Context Inference：ML/EAPによる能力更新、DBN平滑化・フィルタ・予測。（K0005）
- D07 Interactive Elicitation：情報量・期待事後分散等で次項目を選びSE又は出題上限で停止。（K0005）
- D08 Support Selection & Routing：学習段階に応じ次テストを選ぶ。必要教材や書籍への接続は未確認。（K0005、K0006）
- D09 Computational Methods & Models：IRT-GRM、CAT、DBN。（K0005）
- D10 Evaluation & Limitations：SE .3未満で模擬平均15.8項目、実平均21.3項目。負担と精度のトレードオフ。自由対話5問や教材適合は未評価。（K0006）

### C04 Wang・HanのLLM-KG英語学習推薦

- 事例区分：隣接事例（K0007、K0008、K0009）
- D01 Problem Formulation：英語能力と教材要求を対応させて教材及び学習経路を推薦する。（K0007、K0008）
- D02 Information Sources：構造化カリキュラム、教材記述、学習者産出・誤り数・応答時間・完了率、engagement。（K0007、K0008、K0009）
- D03 User Context Modeling：CEFR技能別rubric評価と行動特徴を融合して時間更新する能力状態。（K0007）
- D04 Knowledge Representation：知識点・教材・技能・評価項目・学習者のKG、12関係、難易度等、技能別需要・供給ベクトル。（K0007、K0008）
- D05 Knowledge Acquisition & Construction：規則とTransformer NER、TransR、LLM提案関係のconfidence・循環検査・暫定登録及び訂正。（K0007）
- D06 Context Inference：産出をルーブリックで評価し行動特徴と融合、平滑化。技能別需要へ写像するが写像詳細は未確認。（K0007、K0008）
- D07 Interactive Elicitation：不正形式の再問い合わせ、学習履歴の更新。情報価値による初期確認質問は未確認。（K0007、K0009）
- D08 Support Selection & Routing：技能別需給適合度とoverlap・separation、LLM再評価、前提検査付き経路選択・再計画。（K0008）
- D09 Computational Methods & Models：LoRA調整LLaMA-2-13B、TransR、Gaussian proximity、ビーム探索。（K0007、K0008）
- D10 Evaluation & Limitations：3214人・12486教材のログNDCG@10 .724。rubric一致は独立能力真値でなく、cold-startも模擬。属性誤り伝播・履歴条件・版一致未確認。（K0009）

### C05 ACDG（Zhangら）

- 事例区分：隣接事例（K0010、K0011）
- D01 Problem Formulation：学習者選好に合うコースを対話推薦する。（K0010）
- D02 Information Sources：MOOCCubeコース・概念・動画視聴ログ、対話受容拒否。（K0010）
- D03 User Context Modeling：視聴比率による選好代理、受容済み知識点数・候補数・報酬履歴。習熟度とは異なる。（K0010、K0011）
- D04 Knowledge Representation：学習者・知識点・コース関係、埋込み類似性、選好状態。（K0010）
- D05 Knowledge Acquisition & Construction：視聴比率を離散化し、既存関係と埋込みを候補剪定に利用。（K0010）
- D06 Context Inference：選好が共有される学習者・知識点の類似性による候補絞り込み。（K0010）
- D07 Interactive Elicitation：質問又は推薦を行動として報酬で学習、最大15ターン。（K0010）
- D08 Support Selection & Routing：DQNによって知識点質問かコース推薦を選択。（K0010）
- D09 Computational Methods & Models：グラフ候補剪定・埋込み・DQN・経験再生。（K0010）
- D10 Evaluation & Limitations：HR@5 .5091対.4980だがHR@15は基準未満。ロングテール除外可能性。選好順位は能力診断でなくリスト長は質問数でない。（K0011）

### C06 韓国国立中央図書館の協同デジタルレファレンス分析

- 事例区分：直接事例（K0012）
- D01 Problem Formulation：デジタルレファレンスの質問・対応実態を分析。（K0012）
- D02 Information Sources：2014年前半661質問登録、質問者文脈、期待成果物、司書活動、情報資源。（K0012）
- D03 User Context Modeling：質問者文脈及び期待する成果物を分析軸に含める。（K0012）
- D04 Knowledge Representation：質問分析の分類軸。機械可読状態やオントロジーの詳細は未確認。（K0012）
- D05 Knowledge Acquisition & Construction：登録質問を分析。分類軸の開発・更新手続の詳細は未確認。（K0012）
- D06 Context Inference：人手による事後分析であり自動初期文脈推定は未確認。（K0012）
- D07 Interactive Elicitation：追加質問選択・停止規則は未確認。（K0012）
- D08 Support Selection & Routing：司書活動・利用資源を分析するが振り分け規則の実装は未確認。（K0012）
- D09 Computational Methods & Models：記述的質問分析。予測モデルは未確認。（K0012）
- D10 Evaluation & Limitations：平均1.17質問／登録、77.82%実質的レファレンス。文脈推定精度や支援の因果効果は示さない。（K0012）

### C07 CICC

- 事例区分：隣接事例（K0013、K0014）
- D01 Problem Formulation：意図分類器の不確実性に応じ応答・確認・曖昧性通知を選択。（K0013）
- D02 Information Sources：既存分類器のスコア・校正用ラベル、英語公開6種と蘭語銀行業務データ。（K0013、K0014）
- D03 User Context Modeling：有限意図集合に対する予測集合。個人固有の生活文脈とは区別。（K0013）
- D04 Knowledge Representation：意図クラス・非適合度・経験分位点・候補集合。（K0013）
- D05 Knowledge Acquisition & Construction：分類器の学習と校正集合、範囲外サンプル利用時のパラメータ最適化。（K0013、K0014）
- D06 Context Inference：split conformal predictionで交換可能性の下の周辺被覆を制御。個別条件付き保証ではない。（K0013）
- D07 Interactive Elicitation：複数候補から確認質問、候補上限超で曖昧性通知。（K0013）
- D08 Support Selection & Routing：単一候補なら応答、複数なら質問、過大なら通知。専門職紹介の妥当性は未評価。（K0013、K0014）
- D09 Computational Methods & Models：BERT等の意図分類器、conformal calibration、範囲外検出。（K0013、K0014）
- D10 Evaluation & Limitations：B77被覆.98・単一率.73、IND .91・.25。C150-OOS専用F1 .91対通常.07。範囲外対策と通常質問負担にトレードオフ。（K0014）

### C08 Brown-Sicaらの大学図書館チャット分析

- 事例区分：直接事例（K0015、K0016）
- D01 Problem Formulation：複数大学図書館のチャット内容と応答複雑性を調べる。（K0015）
- D02 Information Sources：5大学34977チャットから層化抽出1746件。終了後の語数と時間。（K0015）
- D03 User Context Modeling：質問・取引タイプを最大3コードで記述し、複雑性は事後的代理指標。（K0015）
- D04 Knowledge Representation：42コードと簡単・中程度・複雑の区分。（K0015）
- D05 Knowledge Acquisition & Construction：演繹・帰納コード開発、4コーダー、2回の信頼性検証。（K0015）
- D06 Context Inference：対話終了後の内容コードと時間・語数を利用。初期発話からの推定は未検証。（K0015）
- D07 Interactive Elicitation：質問追加の政策や停止規則は未確認。（K0015）
- D08 Support Selection & Routing：質問タイプと複雑性の対応を報告するが支援先自動選択は未確認。（K0016）
- D09 Computational Methods & Models：質的コーディング、三分位区分・欠測時の代替規則。（K0015）
- D10 Evaluation & Limitations：複雑38%、大学別18～74%。論文・関連資料・相互貸借が複雑傾向。所要時間・語数は支援必要性の真値ではない。（K0015、K0016）

### C09 Pomerantzらのレファレンス・トリアージ要因

- 事例区分：直接事例（K0017）
- D01 Problem Formulation：質問を回答者又は他サービスに割り振る要因を特定。（K0017）
- D02 Information Sources：文献及び専門家パネルの反復評価。（K0017）
- D03 User Context Modeling：質問主題・支援要求と対応者能力の対応を検討。利用者の地理位置・個人プロフィールは当該調査では除外。（K0017）
- D04 Knowledge Representation：質問要因、回答者・サービスの専門性、技能、支援水準・対応可能性を記述するプロフィール案。（K0017）
- D05 Knowledge Acquisition & Construction：文献から要因候補を抽出しDelphiで精査、QuIP等標準への反映を提案。（K0017）
- D06 Context Inference：専門家判断による要因選定。個別文脈を自動推定するモデルは未確認。（K0017）
- D07 Interactive Elicitation：質問による不足情報の解消や停止手続は未確認。（K0017）
- D08 Support Selection & Routing：質問主題・回答者専門性・サービス専門性等による振り分けの設計候補。（K0017）
- D09 Computational Methods & Models：Delphi調査。自動化は提案であって実装評価ではない。（K0017）
- D10 Evaluation & Limitations：第3ラウンド15要因。地理位置除外は当該対象での専門家判断で、地域情報支援一般に外挿できない。（K0017）

### C10 Wangのチャット質問二値分類

- 事例区分：直接事例（K0018、K0019）
- D01 Problem Formulation：冒頭質問から実質的レファレンスか否かを予測する。（K0018）
- D02 Information Sources：2014～2021年の8000チャット取引、冒頭質問の手動ラベル。（K0018）
- D03 User Context Modeling：実質的レファレンス／それ以外の二値。潜在生活状況の表現ではない。（K0018）
- D04 Knowledge Representation：TF-IDF特徴量と二値ラベル。（K0018）
- D05 Knowledge Acquisition & Construction：質問抽出・人手ラベル付与・テキスト数値化。（K0018）
- D06 Context Inference：教師あり分類による実質的レファレンス判定。（K0018）
- D07 Interactive Elicitation：追加質問・停止は対象外。（K0018、K0019）
- D08 Support Selection & Routing：分類を振り分けに利用する構想。部署・担当者への多カテゴリ振り分けは今後の課題。（K0019）
- D09 Computational Methods & Models：ランダムフォレスト、勾配ブースティング。（K0018）
- D10 Evaluation & Limitations：RF precision .914、recall .964、accuracy .912。偽陰性を重視した二値精度で、実際の紹介成功や多カテゴリ精度ではない。（K0019）

### C11 Westbrookの危機状況レファレンスモデル

- 事例区分：直接事例（K0020）
- D01 Problem Formulation：危機状況下の利用者へのレファレンスサービスモデル提案。（K0020）
- D02 Information Sources：危機と自己同一性との関係が着眼点。具体的観測情報源は未確認。（K0020）
- D03 User Context Modeling：危機と利用者の自己同一性の関係を重視。（K0020）
- D04 Knowledge Representation：4部分のモデル。状態表現の詳細・機械可読形式は未確認。（K0020）
- D05 Knowledge Acquisition & Construction：構築手続の詳細は未確認。（K0020）
- D06 Context Inference：個別危機の自動判定・推定アルゴリズムは未確認。（K0020）
- D07 Interactive Elicitation：質問選択・停止条件の詳細は未確認。（K0020）
- D08 Support Selection & Routing：危機対応を考慮したレファレンスサービス提案。個別紹介規則は未確認。（K0020）
- D09 Computational Methods & Models：概念モデル。計算モデルは未確認。（K0020）
- D10 Evaluation & Limitations：取得資料の範囲でモデル詳細・定量評価を確認できず、危機判定精度の証拠にできない。（K0020）

### C12 国立国会図書館レファレンス協同DB・災害情報

- 事例区分：直接事例（K0021）
- D01 Problem Formulation：全国のレファレンス事例等を共有し地域依存情報の調査に活用する。（K0021）
- D02 Information Sources：事例、調べ方マニュアル、特別コレクション、参加館プロフィール、防災計画DB、震災文庫。（K0021）
- D03 User Context Modeling：旧町域・時期・災害種別等を伴う質問例。利用者状態モデルは未確認。（K0021）
- D04 Knowledge Representation：事例・調べ方・コレクション・館プロフィールという資料・機関知識。（K0021）
- D05 Knowledge Acquisition & Construction：国立国会図書館と参加館の協同蓄積・公開。災害情報の関連資源を案内。（K0021）
- D06 Context Inference：事例記録は人手レファレンスの知識源。自動的な状況推定は未確認。（K0021）
- D07 Interactive Elicitation：司書の追加質問選択・停止規則は取得範囲では未確認。（K0021）
- D08 Support Selection & Routing：地域資料・外部情報資源を探す手掛かりを提供。自動振り分けは未確認。（K0021）
- D09 Computational Methods & Models：協同データベース・検索。文脈推論モデルは未確認。（K0021）
- D10 Evaluation & Limitations：地域依存質問例と資源の存在は確認。個別回答全文の確認範囲に制約、回答正確性・紹介精度の比較評価なし。（K0021）

### C13 Inform USA Standards for Professional Information and Referral

- 事例区分：隣接事例（K0022、K0023、K0024）
- D01 Problem Formulation：情報・紹介・支援事業の業務と成果測定に関する規格。実装事例ではなく参照規格。（K0022、K0024）
- D02 Information Sources：本人との対話・傾聴、接触記録、資源DB、同意下の受領確認。（K0022、K0023、K0024）
- D03 User Context Modeling：ニーズ探索と接触段階の記録。固定的な潜在状態分類は規格抜粋から未確認。（K0022）
- D04 Knowledge Representation：組織・所在地・サービス階層、利用資格・受付、分類コード・定義・変更履歴、HSDS整合推奨。（K0023）
- D05 Knowledge Acquisition & Construction：機械可読分類・更新管理、211HSIS推奨。（K0023）
- D06 Context Inference：専門職による対話・ニーズ探索。自動分類器の規定は取得範囲で未確認。（K0022）
- D07 Interactive Elicitation：対話・傾聴と複数チャネル、同意を伴うフォローアップ。質問最適化の規定は未確認。（K0022、K0024）
- D08 Support Selection & Routing：情報・紹介・支援、自己サービスから専門職への接続、必要に応じ追加紹介。（K0022、K0024）
- D09 Computational Methods & Models：資源DB・分類体系・記録・外部連携の規格。特定アルゴリズムを示すものではない。（K0023、K0024）
- D10 Evaluation & Limitations：ニーズ充足・状況改善割合を成果指標とする規範であり、実測の有効性を示す比較試験ではない。（K0024）

### C14 Walker・Colemanの冒頭質問からの難易度予測

- 事例区分：直接事例（K0025、K0026）
- D01 Problem Formulation：大学図書館チャットの初期発話から容易・困難を識別する。（K0025）
- D02 Information Sources：2013～2018年15690チャット、初期発話、終了時READ Scale・質問型・時間。（K0025）
- D03 User Context Modeling：推定対象はREAD由来の相対難易度。利用者の習熟度・生活状況とは異なる。（K0025）
- D04 Knowledge Representation：TF-IDF・Doc2Vec・専門タグ等と難易度ラベル。（K0025）
- D05 Knowledge Acquisition & Construction：既存業務ログと担当者ラベル、640モデル構成の比較。（K0025、K0026）
- D06 Context Inference：初期発話特徴から教師あり難易度二値分類。（K0025）
- D07 Interactive Elicitation：追加質問選択や停止機構は未確認。（K0025）
- D08 Support Selection & Routing：難易度予測は対応者割当の参照になり得るが、実際の最適割当評価は未確認。（K0025、K0026）
- D09 Computational Methods & Models：TF-IDF、Doc2Vec、専門タグを使う機械学習構成。（K0025）
- D10 Evaluation & Limitations：学習10162・テスト1753件、平均テストAUC .6631、最大 .7174。質問種別差・少数種別評価不安定。実配属の成功ではない。（K0026）

### C15 横浜市立図書館レファレンス運用

- 事例区分：直接事例（K0027）
- D01 Problem Formulation：資料探索相談と地域・所蔵・質問種別に応じた受付範囲を定める。（K0027）
- D02 Information Sources：本人の申込み、在住・在勤・在学条件、横浜関連性、固有所蔵資料、事例・目録。（K0027）
- D03 User Context Modeling：地域条件・質問対象・相談種別を運用判断に使用。推定プロフィールは未確認。（K0027）
- D04 Knowledge Representation：受付資格、例外、質問別対応制約、テーマ別リスト・調べ方案内。（K0027）
- D05 Knowledge Acquisition & Construction：プライバシーに配慮して編集した事例と検索困難資料の目録等を公開。（K0027）
- D06 Context Inference：明示条件に基づく受付判断。自動意図推定は未確認。（K0027）
- D07 Interactive Elicitation：来館・電話・手紙・電子申請。質問自動生成・停止規則は未確認。（K0027）
- D08 Support Selection & Routing：市外は原則居住地図書館へ、横浜関連・固有所蔵は例外。医療健康法律等の直接回答ができない場合も資料探索支援。（K0027）
- D09 Computational Methods & Models：人手のレファレンス運用規則。自動推定器は未確認。（K0027）
- D10 Evaluation & Limitations：公式受付条件と電子回答目安1週。実際の紹介成功率・文脈推定精度は未確認。（K0027）

### C16 Finch・Realの公共図書館ソーシャルワーカー研究

- 事例区分：直接事例（K0028）
- D01 Problem Formulation：公共図書館業務と社会福祉の連携を検討。（K0028）
- D02 Information Sources：複数公共図書館システムに勤務するソーシャルワーカーへの面接。（K0028）
- D03 User Context Modeling：関与・自己決定・孤立・トラウマ配慮・安全と包摂をテーマとして抽出。（K0028）
- D04 Knowledge Representation：5質的テーマ。機械可読な個別利用者状態や資源グラフは未確認。（K0028）
- D05 Knowledge Acquisition & Construction：質的面接からテーマを得る。資源知識の更新手順は未確認。（K0028）
- D06 Context Inference：専門職の観点を分析。個別ニーズの自動推定は未確認。（K0028）
- D07 Interactive Elicitation：具体的面接項目・質問停止手順は取得範囲で未確認。（K0028）
- D08 Support Selection & Routing：利用者・連携機関・職員との関与を扱う。個別紹介先決定規則は未確認。（K0028）
- D09 Computational Methods & Models：質的面接研究。計算的推定モデルは未確認。（K0028）
- D10 Evaluation & Limitations：5テーマの質的知見。紹介の因果効果・分類精度・標本詳細は取得範囲で未確認。（K0028）

### C17 Social Workers in the Library（SWITL）

- 事例区分：直接事例（K0029）
- D01 Problem Formulation：公共図書館で司書とソーシャルワーカーが地域社会福祉情報相談を提供。（K0029）
- D02 Information Sources：利用者・図書館職員の意見、地域社会福祉サービス。個別観測項目は未確認。（K0029）
- D03 User Context Modeling：社会福祉情報相談のニーズを対象とする。状態表現の詳細は未確認。（K0029）
- D04 Knowledge Representation：地域福祉サービス情報。DB構造は未確認。（K0029）
- D05 Knowledge Acquisition & Construction：図書館と福祉職の連携。資源データの構築・更新方法は未確認。（K0029）
- D06 Context Inference：人手相談支援。ニーズの推定手続詳細は未確認。（K0029）
- D07 Interactive Elicitation：質問内容・選択・停止規則は未確認。（K0029）
- D08 Support Selection & Routing：司書と福祉職が連携した相談窓口。振り分け個別規則や受領追跡は未確認。（K0029）
- D09 Computational Methods & Models：人的協働。計算モデルは未確認。（K0029）
- D10 Evaluation & Limitations：利用者・職員双方の意見から有用性を示唆する一方改善余地。比較試験・定量効果は取得範囲で未確認。（K0029）

### C18 AHRQ救急部門から211への社会的ニーズ紹介

- 事例区分：隣接事例（K0030、K0031）
- D01 Problem Formulation：救急部門で社会的ニーズを把握し地域支援につなげる。（K0030）
- D02 Information Sources：10項目電子スクリーニング、職員支援、211紹介記録、EHR、面接、フォーカスグループ。（K0030、K0031）
- D03 User Context Modeling：食料・住居・交通等の自己報告ニーズ、スクリーニング陽性、連絡希望。医療診断とは異なる。（K0030）
- D04 Knowledge Representation：構造化項目回答・紹介結果・受領状況。資源DBの詳細は未確認。（K0030、K0031）
- D05 Knowledge Acquisition & Construction：電子スクリーニングを業務導入。項目選定・更新の詳細は未確認。（K0030）
- D06 Context Inference：回答に基づく陽性判定と担当者確認。自動潜在状態推定は未確認。（K0030）
- D07 Interactive Elicitation：職員による回答補助、希望者に48時間以内連絡、7日以内の受領確認。（K0030）
- D08 Support Selection & Routing：陽性者を211へ紹介し、希望者を地域資源につなぎ受領を確認。（K0030）
- D09 Computational Methods & Models：電子スクリーニング、業務・専門職間連携。予測アルゴリズムは未確認。（K0030）
- D10 Evaluation & Limitations：導入の大きな技術・時間・費用障壁なし、理解向上を示唆。ただしニーズ報告者のうち地域サービス紹介到達は少数。図書館への外挿不可。（K0031）

## Key Judgments

- 利用者文脈は検索意図、能力、選好、業務上の難易度、生活上のニーズ等の異なる変数から構成され、単一の分類器や指標で代替できない。
- 領域知識と支援先知識を区別する。支援先の専門性・所在地・資格・受付条件・対応可能性は文脈とは別に保持し、必要な関係を選択時に参照する設計が候補になる。
- 質問は不確実性低減・行動価値・負担の観点から選択し、候補が過大又は範囲外なら確認・保留を許す設計が候補となる。既存事例の校正・報酬・情報量は転用候補であり自由対話の保証ではない。
- 初期入力から難易度や実質的レファレンスを分類する事例はあるが、適切な専門職・窓口への紹介及び実受領を直接実証したものではない。
- 地域固有の情報源と受付条件は地域依存UCの重要な設計候補であり、特定Delphi調査での地理位置除外を一般化できない。
- 人的連携・本人の選択・同意・フォローアップを支援選択とは別の運用要件として扱い、実際のニーズ充足を評価する必要がある。
- 統合方式の有効性は未確立。各構成要素の評価対象の差と反例を維持し、実環境の複合UCで検証する必要がある。

## Limitations

- 探索的に選定した19 Source・118 Evidence・18事例であり系統的レビュー、検索網羅性、事例の飽和は証明されていない。
- Westbrook、Finch・Real、SWITLは取得範囲が限られ、手続詳細、知識表現、定量評価は未確認。国立国会図書館の個別災害事例の回答全文にも未確認箇所がある。
- Wang・Hanは先行調査で取得した同一DOI出版社組版コピーに基づくEvidenceを再利用し、出版社配信版との完全一致は未確認。
- Qulacは人工履歴、CICCは周辺被覆率、CAFTは校正済み診断項目、ACDGは選好ログの評価であり、自由対話での少数質問による真の文脈推定の直接証拠ではない。
- 地理・質問型・制度・支援提供能力・対象集団の違いにより各事例の効果量を直接比較又は一般化できない。
- 直接事例には事後分析・概念提案・部分技術・人手運用も含む。規格は有効性の実測ではなく、18件を自動化済み実装と数えない。

## Unresolved Questions

- 4重点UCおよび未知・複合UCで文脈推論と支援選択の基準をどのように定義し、専門職判断との一致・複数正解・実受領を評価するか。
- 少数の追加質問で文脈を十分に識別できない場合の保留・人手接続条件をどう校正するか。
- 地域資料・制度・支援機関の知識をどの情報源と更新・検証方式によって維持するか。
- 利用者本人・関係者に関するセンシティブ情報の必要最小限取得と本人同意をどう設計するか。

## Alternative Interpretations

- 自動的な文脈推論が必須とは限らず、利用者主導のファセット・人手相談・明示的受付規則によって十分に支援できる場合がある。
- 検索・ランキング性能の改善が文脈理解を反映するとは限らず、既存候補分布や代理ラベルへの適合で説明される可能性がある。
- 地理条件の効用は振り分け目的に依存する。一般主題の回答者選択には不要でも、地域固有資料や利用資格では重要になり得る。
