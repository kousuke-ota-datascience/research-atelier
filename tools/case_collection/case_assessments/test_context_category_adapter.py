"""v4の構造契約を合成入力で検証する。過去のInvestigationは再生成しない。"""
import copy
import unittest
from context_category_adapter import definitions, parse_cases
from build import require, lineage


class ContextCategoryTests(unittest.TestCase):
    def setUp(self):
        self.context = {"assumptions": ["採択済みの2メジャーカテゴリを全事例の固定記述軸とする。",
                          "D01 対象：定義一。", "D02 評価：定義二。"],
                        "investigation_boundary": {"include": ["R1：条件一。"]}}
        self.kus = {"K0001": {"evidence_refs": ["E0001"]},
                    "K0002": {"evidence_refs": ["E0002"]}}
        self.evidence = {"E0001": {"provenance": {"source_id": "SRC-000001"}},
                         "E0002": {"provenance": {"source_id": "SRC-000002"}}}
        self.sources = {"SRC-000001": {}, "SRC-000002": {}}
        self.text = """## 回答と採択判定
| Case | Tier | R1 | 採択区分 | Knowledge Units |
|---|---|---|---|---|
| C01 | Tier 2（例） | 確認済 | 主要採択 | K0001 |
### C01 事例
- 採択区分：主要採択・Tier 2（例）（K0001）
- R1 確認済
- 判定理由（分析上の推論）：根拠あり。（K0001）
- D01 対象：対象の記述。（K0001）
- D02 評価：未知。（K0001）
## 横断的な回答
別の本文"""

    def parse(self, text=None):
        framework, criteria = definitions(self.context, require)
        return parse_cases(self.text if text is None else text, framework, criteria,
                           self.kus, self.evidence, self.sources, require=require, lineage=lineage)

    def test_context_driven_count_and_labels(self):
        cases = self.parse()
        self.assertEqual(len(cases), 1)
        self.assertEqual([f["factor_label"] for f in cases[0]["factor_assessments"]], ["対象", "評価"])
        self.assertEqual(cases[0]["canonical_tier"], "Tier 2（例）")
        self.assertIsNone(cases[0]["factor_assessments"][1]["epistemic_status"])
        self.assertEqual(cases[0]["factor_assessments"][1]["assessment_text"], "未知。")

    def test_reject_incomplete_or_inconsistent(self):
        for changed in (
            self.text.replace("- D02 評価：未知。（K0001）", ""),
            self.text.replace("D02 評価", "D01 評価"),
            self.text.replace("D02 評価", "D02 別名"),
            self.text.replace("D02 評価：未知。（K0001）", "D02 評価：未知。（K0002）"),
            self.text.replace("| 確認済 | 主要採択 |", "| 未確認 | 主要採択 |"),
            self.text.replace("R1 確認済", "R1 未確認"),
            self.text.replace("Tier 2（例） |", "Tier 1（例） |"),
        ):
            with self.subTest(changed=changed):
                with self.assertRaises(ValueError):
                    self.parse(changed)

    def test_reject_context_count_drift(self):
        self.context["assumptions"][0] = "採択済みの3メジャーカテゴリを全事例の固定記述軸とする。"
        with self.assertRaises(ValueError):
            self.parse()


if __name__ == "__main__":
    unittest.main()
