"""探索的事例比較のContext定義型カテゴリ書式（v5）。

事例区分は原文の直接／隣接を保持する。R条件の全充足や不適合を推測しない。
意味論的定義はfrozen Context、属性記述はaccepted Analysisをauthorityとする。
"""
from __future__ import annotations

from collections import Counter
import re

from category_adapter import parse_refs
from context_category_adapter import DEFINITION, HEADER, AXIS

DECLARATION = re.compile(r"^採択済みの([1-9][0-9]*)カテゴリを全事例の固定記述軸(?:とする。採択条件と記述軸は別に扱い、部分技術も含める。|とし、事例採択条件とは区別する。)$")
REFERENCE_GROUP = re.compile(r"（(K[0-9]{4}[^（）]*)）")
CHAPTER = "## 事例別記述"
SCOPE = re.compile(r"^- 事例区分：(直接事例|隣接事例)（(?:([^（）K]*。))?(K[0-9]{4}[^（）]*)）$")
ROLE = {"直接事例": "direct", "隣接事例": "adjacent"}


def definitions(context, require):
    declarations = [line for line in context["assumptions"] if DECLARATION.fullmatch(line)]
    require(len(declarations) == 1, "expected exactly one exploratory category declaration")
    raw = declarations[0]
    count = int(DECLARATION.fullmatch(raw).group(1))
    factors = []
    for line in context["assumptions"]:
        match = DEFINITION.fullmatch(line)
        if match:
            ident, label, description = match.groups()
            factors.append({"factor_id": ident, "factor_label": label,
                            "definition_text": description, "canonical_definition": line})
    require([f["factor_id"] for f in factors] ==
            [f"D{i:02d}" for i in range(1, count + 1)], "category definition order/count mismatch")
    require(len({f["factor_label"] for f in factors}) == count, "duplicate category label")
    return {"origin": "frozen_context_assumption", "canonical_assumption": raw,
            "factor_count": count, "factor_definitions": factors}


def parse_cases(text, framework, answer_refs, kus, evidence, sources, *, require, lineage):
    lines = text.splitlines()
    require(lines.count(CHAPTER) == 1, "missing or duplicate case chapter")
    start = lines.index(CHAPTER)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    starts = [i for i in range(start + 1, end) if lines[i].startswith("### ")]
    require(bool(starts), "no case sections")
    require(not any(line.startswith("### C") for line in lines[:start] + lines[end:]), "case outside case chapter")
    expected = [(f["factor_id"], f["factor_label"]) for f in framework["factor_definitions"]]
    cases = []
    for n, pos in enumerate(starts):
        stop = starts[n+1] if n+1 < len(starts) else end
        header = HEADER.fullmatch(lines[pos])
        require(header is not None, f"malformed case header at {pos+1}")
        cid, name = header.groups()
        body = [(i+1, lines[i]) for i in range(pos+1, stop) if lines[i].strip()]
        require(len(body) == 1 + len(expected), f"{cid}: invalid case row count")
        scope = SCOPE.fullmatch(body[0][1])
        require(scope is not None, f"{cid}: invalid case role row")
        label, _scope_detail, raw_refs = scope.groups()
        refs = parse_refs(raw_refs, require)
        links = lineage(refs, kus, evidence, sources)
        require(set(refs) <= set(answer_refs), f"{cid}: case outside Working Answer references")
        # Keep the declared role scope verbatim. A detailed unit may be
        # explicitly cited by a category if it is case-labelled and its entire
        # evidence lineage is already inside that declared case scope.
        expanded_refs = list(refs)
        factors = []
        for line_no, raw in body[1:]:
            match = AXIS.fullmatch(raw)
            require(match is not None, f"{cid}: malformed category line {line_no}")
            ident, flabel, assessment, raw_refs = match.groups()
            # A reviewed repair can append independently cited clauses to a
            # category line. Keep the complete original text and expand all
            # explicit reference groups in source order; deduplicate only
            # across groups, not malformed/duplicate refs within a group.
            groups = [m.group(1) for m in REFERENCE_GROUP.finditer(assessment)] + [raw_refs]
            row_refs = list(dict.fromkeys(k for group in groups for k in parse_refs(group, require)))
            row_links = lineage(row_refs, kus, evidence, sources)
            for ref in row_refs:
                if ref in refs:
                    continue
                detail = kus[ref]
                require(ref in answer_refs and detail.get("statement", "").startswith(cid + " ")
                        and set(detail["evidence_refs"]) <= set(links["evidence_refs"]),
                        f"{cid}/{ident}: outside case scope")
                if ref not in expanded_refs:
                    expanded_refs.append(ref)
            factors.append({"factor_id": ident, "factor_label": flabel, "canonical_status": None,
                            "applicability": None, "epistemic_status": None, "value": None,
                            "assessment_text": assessment, "limitations": None,
                            "reference_role": "category_scope", "canonical_line": raw,
                            "analysis_line": line_no, **row_links})
        require([(r["factor_id"], r["factor_label"]) for r in factors] == expected,
                f"{cid}: missing, duplicate, renamed or reordered category")
        links = lineage(expanded_refs, kus, evidence, sources)
        cases.append({"case_id": cid, "name": name, "case_role": ROLE[label],
                      "canonical_case_role": label, "canonical_header": lines[pos],
                      "canonical_scope_line": body[0][1], "scope_analysis_line": body[0][0],
                      "analysis_line": pos+1, "knowledge_unit_scope": expanded_refs,
                      "evidence_refs": links["evidence_refs"], "source_refs": links["source_refs"],
                      "factor_assessments": factors})
    require(len({c["case_id"] for c in cases}) == len(cases), "duplicate case ID")
    return cases


def build_exploratory_category_contract(context, analysis, provenance, kus, evidence, sources, *, require, lineage):
    framework = definitions(context, require)
    answer = analysis["working_answer"]
    cases = parse_cases(answer["text"], framework, answer["knowledge_unit_refs"], kus, evidence, sources,
                        require=require, lineage=lineage)
    factors = [r for c in cases for r in c["factor_assessments"]]
    boundary = context["investigation_boundary"]
    return {"schema_version": "5.0.0", "artifact_type": "case_assessments", "authority": "derived",
            "contract": "exploratory_context_categories_v5", "investigation_id": context["investigation_id"],
            "rq_id": context["rq_id"], "derived_from": provenance, "factor_framework": framework,
            "selection_boundary": {"include": boundary["include"], "exclude": boundary["exclude"]},
            "summary": {"case_count": len(cases), "factor_assessment_count": len(factors),
                        "case_role_counts": dict(sorted(Counter(c["case_role"] for c in cases).items())),
                        "factor_rows_without_explicit_status": len(factors)}, "cases": cases}
