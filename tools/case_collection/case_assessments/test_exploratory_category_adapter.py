"""探索的カテゴリ書式の構造・lineage・schema検証。"""
import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator
from build import require, lineage
from exploratory_category_adapter import definitions, parse_cases, build_exploratory_category_contract
from context_category_adapter import DECLARATION as V4_DECLARATION


class ExploratoryCategoryTests(unittest.TestCase):
    def setUp(self):
        self.context = {"investigation_id": "INV-000001", "rq_id": "RQ-000001",
                        "assumptions": ["採択済みの2カテゴリを全事例の固定記述軸とする。採択条件と記述軸は別に扱い、部分技術も含める。",
                                        "D01 対象：定義一。", "D02 評価：定義二。"],
                        "investigation_boundary": {"include": ["部分技術を含む。"], "exclude": ["根拠なし。"]}}
        self.kus = {"K0001": {"evidence_refs": ["E0001"]}, "K0002": {"evidence_refs": ["E0002"]}}
        self.evidence = {"E0001": {"provenance": {"source_id": "SRC-000001"}},
                         "E0002": {"provenance": {"source_id": "SRC-000002"}}}
        self.sources = {"SRC-000001": {}, "SRC-000002": {}}
        self.text = """## 事例別記述
既存の区分を保持する。
### C01 事例
- 事例区分：直接事例（K0001）
- D01 対象：対象の記述。（K0001）
- D02 評価：未確認。（K0001）
### C02 部分技術
- 事例区分：隣接事例（K0002）
- D01 対象：対象の記述。（K0002）
- D02 評価：未確認。（K0002）"""
        self.refs = ["K0001", "K0002"]

    def parse(self, text=None):
        return parse_cases(self.text if text is None else text, definitions(self.context, require),
                           self.refs, self.kus, self.evidence, self.sources, require=require, lineage=lineage)

    def test_roles_and_unknown_are_preserved(self):
        cases = self.parse()
        self.assertEqual([c["case_role"] for c in cases], ["direct", "adjacent"])
        self.assertEqual([r["factor_id"] for r in cases[0]["factor_assessments"]], ["D01", "D02"])
        self.assertEqual(cases[0]["factor_assessments"][1]["assessment_text"], "未確認。")
        self.assertIsNone(cases[0]["factor_assessments"][1]["epistemic_status"])
        self.assertNotIn("criteria_assessments", cases[0])
        self.assertIsNone(V4_DECLARATION.fullmatch(self.context["assumptions"][0]))

    def test_alternate_declaration_preserves_original(self):
        declaration = "採択済みの2カテゴリを全事例の固定記述軸とし、事例採択条件とは区別する。"
        self.context["assumptions"][0] = declaration
        self.assertEqual(definitions(self.context, require)["canonical_assumption"], declaration)
        self.assertEqual(len(self.parse()), 2)
        self.assertIsNone(V4_DECLARATION.fullmatch(declaration))

    def test_ambiguous_declarations_rejected(self):
        self.context["assumptions"].append("採択済みの2カテゴリを全事例の固定記述軸とし、事例採択条件とは区別する。")
        with self.assertRaises(ValueError):
            self.parse()

    def test_appended_reference_groups_union_preserves_all_lineage(self):
        text = self.text.replace("直接事例（K0001）", "直接事例（K0001、K0002）").replace(
            "- D01 対象：対象の記述。（K0001）", "- D01 対象：対象の記述。（K0001） 追加。（K0002） 再補足。（K0001）")
        row = self.parse(text)[0]["factor_assessments"][0]
        self.assertEqual(row["knowledge_unit_refs"], ["K0001", "K0002"])
        self.assertEqual(row["evidence_refs"], ["E0001", "E0002"])
        self.assertEqual(row["source_refs"], ["SRC-000001", "SRC-000002"])
        self.assertEqual(row["assessment_text"], "対象の記述。（K0001） 追加。（K0002） 再補足。")
        self.assertEqual(row["canonical_line"], "- D01 対象：対象の記述。（K0001） 追加。（K0002） 再補足。（K0001）")

    def test_appended_reference_groups_cannot_escape_scope(self):
        for group in ("K0002", "K0001、K0001", "K0001、bad"):
            with self.subTest(group=group):
                text = self.text.replace("- D01 対象：対象の記述。（K0001）",
                    f"- D01 対象：対象の記述。（{group}） 追加。（K0001）")
                with self.assertRaises(ValueError):
                    self.parse(text)

    def test_explicit_case_labelled_detail_unit_within_declared_evidence_scope(self):
        self.kus["K0003"] = {"statement": "C01 対象詳細", "evidence_refs": ["E0001"]}
        self.refs.append("K0003")
        changed = self.text.replace("対象の記述。（K0001）", "対象の記述。（K0001、K0003）")
        case = self.parse(changed)[0]
        self.assertEqual(case["canonical_scope_line"], "- 事例区分：直接事例（K0001）")
        self.assertEqual(case["knowledge_unit_scope"], ["K0001", "K0003"])
        self.assertEqual(case["evidence_refs"], ["E0001"])
        self.assertEqual(case["factor_assessments"][0]["knowledge_unit_refs"], ["K0001", "K0003"])
        for invalid in ({"statement": "C02 対象詳細", "evidence_refs": ["E0001"]},
                        {"statement": "C01 対象詳細", "evidence_refs": ["E0002"]}):
            self.kus["K0003"] = invalid
            with self.assertRaises(ValueError):
                self.parse(changed)
        self.kus["K0003"] = {"statement": "C01 対象詳細", "evidence_refs": ["E0001"]}
        self.refs.remove("K0003")
        with self.assertRaises(ValueError):
            self.parse(changed)

    def test_case_role_qualifier_preserves_original_and_scope(self):
        text = self.text.replace("隣接事例（K0002）", "隣接事例（難易度適合の比較方式。K0002）")
        case = self.parse(text)[1]
        self.assertEqual(case["case_role"], "adjacent")
        self.assertEqual(case["canonical_case_role"], "隣接事例")
        self.assertEqual(case["canonical_scope_line"], "- 事例区分：隣接事例（難易度適合の比較方式。K0002）")
        self.assertEqual(case["knowledge_unit_scope"], ["K0002"])
        for malformed in ("説明のみ。", "補足K0001。K0002", "K0002、bad"):
            with self.subTest(malformed=malformed):
                with self.assertRaises(ValueError):
                    self.parse(text.replace("難易度適合の比較方式。K0002", malformed))

    def test_reject_inconsistent_structure(self):
        for changed in (
            self.text.replace("- D02 評価：未確認。（K0001）", ""),
            self.text.replace("D02 評価", "D01 評価"),
            self.text.replace("D02 評価", "D02 別名"),
            self.text.replace("D02 評価：未確認。（K0001）", "D02 評価：未確認。（K0002）"),
            self.text.replace("直接事例", "主要採択"),
            self.text.replace("### C02", "### C01"),
            self.text.replace("## 事例別記述", "## 別章"),
        ):
            with self.subTest(changed=changed):
                with self.assertRaises(ValueError):
                    self.parse(changed)

    def test_reject_scope_outside_answer(self):
        self.refs = ["K0001"]
        with self.assertRaises(ValueError):
            self.parse()

    def test_reject_count_drift(self):
        self.context["assumptions"][0] = self.context["assumptions"][0].replace("2カテゴリ", "3カテゴリ")
        with self.assertRaises(ValueError):
            self.parse()

    def test_schema_and_deterministic_output(self):
        sha = "a" * 40  # synthetic test provenance only
        provenance = {"analysis_commit_sha": sha, "analysis_blob_sha": sha,
                      "artifact_blob_shas": {layer: sha for layer in ("00_context", "10_evidence", "20_synthesis", "30_analysis")},
                      "review_seq": 1, "review_target_commit_sha": sha,
                      "review_manifest_path": "synthetic", "review_manifest_blob_sha": sha,
                      "projection_log_blob_sha": sha}
        analysis = {"working_answer": {"text": self.text, "knowledge_unit_refs": self.refs}}
        def build():
            return build_exploratory_category_contract(self.context, analysis, provenance,
                self.kus, self.evidence, self.sources, require=require, lineage=lineage)
        data = build()
        schema = json.loads((Path(__file__).parent / "case_assessments.exploratory_categories.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(data)
        self.assertEqual(data, build())
        self.assertEqual(data["summary"]["factor_assessment_count"], 4)
        self.assertEqual(data["selection_boundary"]["include"], ["部分技術を含む。"])
        bad = copy.deepcopy(data)
        bad["cases"][0]["eligibility"] = "full_match"
        self.assertFalse(Draft202012Validator(schema).is_valid(bad))


if __name__ == "__main__":
    unittest.main()
