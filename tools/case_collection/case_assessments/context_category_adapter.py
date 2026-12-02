"""Context定義型カテゴリ記述契約 v4 の決定論的原文抽出。

意味論的定義はfrozen Context、採択・評価はaccepted Analysisをauthorityとする。
このadapterは明示された書式のみを受理し、件数・カテゴリ名・対象領域を固定しない。
"""
from __future__ import annotations

from collections import Counter
import re

from category_adapter import parse_refs

DECLARATION = re.compile(r"^採択済みの([1-9][0-9]*)メジャーカテゴリを全事例の固定記述軸とする。.*$")
DEFINITION = re.compile(r"^(D[0-9]{2,}) ([^：]+)：(.+)$")
CRITERION = re.compile(r"^(R[1-9][0-9]*)：(.+)$")
HEADER = re.compile(r"^### (C[0-9]{2,}) (.+)$")
SCOPE = re.compile(r"^- 採択区分：(主要採択|近接・確認保留)・(.+)（(K[0-9]{4}[^（）]*)）$")
REASON = re.compile(r"^- 判定理由（分析上の推論）：(.+)（(K[0-9]{4}[^（）]*)）$")
AXIS = re.compile(r"^- (D[0-9]{2,}) ([^：]+)：(.+)（(K[0-9]{4}[^（）]*)）$")
STATUS = {"確認済": "confirmed", "未確認": "unconfirmed", "不適合": "not_met"}
ELIGIBILITY = {"主要採択": "full_match", "近接・確認保留": "near_match"}


def definitions(context, require):
    declarations = [line for line in context["assumptions"] if DECLARATION.fullmatch(line)]
    require(len(declarations) == 1, "expected exactly one context category declaration")
    raw = declarations[0]
    count = int(DECLARATION.fullmatch(raw).group(1))
    factors = []
    for line in context["assumptions"]:
        match = DEFINITION.fullmatch(line)
        if match:
            ident, label, description = match.groups()
            factors.append({"factor_id": ident, "factor_label": label,
                            "definition_text": description, "canonical_definition": line})
    expected = [f"D{i:02d}" for i in range(1, count + 1)]
    require([f["factor_id"] for f in factors] == expected, "category definition order/count mismatch")
    require(len({f["factor_label"] for f in factors}) == count, "duplicate category label")
    criteria = []
    for index, line in enumerate(context["investigation_boundary"]["include"], 1):
        match = CRITERION.fullmatch(line)
        require(match is not None, f"invalid explicit criterion at Include {index}")
        ident, description = match.groups()
        criteria.append({"criterion_id": ident, "definition_text": description,
                         "canonical_definition": line, "include_index": index})
    require(bool(criteria) and [c["criterion_id"] for c in criteria] ==
            [f"R{i}" for i in range(1, len(criteria) + 1)], "criterion order/count mismatch")
    return {"origin": "frozen_context_assumption", "canonical_assumption": raw,
            "factor_count": count, "factor_definitions": factors}, criteria


def parse_cases(text, framework, criteria_defs, kus, evidence, sources, *, require, lineage):
    lines = text.splitlines()
    marker = "## 回答と採択判定"
    require(lines.count(marker) == 1, "missing or duplicate case chapter")
    start = lines.index(marker)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")), len(lines))
    starts = [i for i in range(start + 1, end) if lines[i].startswith("### ")]
    require(bool(starts), "no case sections")
    require(not any(line.startswith("### C") for line in lines[:start] + lines[end:]), "case outside case chapter")
    expected = [(f["factor_id"], f["factor_label"]) for f in framework["factor_definitions"]]
    criterion_ids = [c["criterion_id"] for c in criteria_defs]
    cases = []
    for n, pos in enumerate(starts):
        stop = starts[n+1] if n+1 < len(starts) else end
        header = HEADER.fullmatch(lines[pos])
        require(header is not None, f"malformed case header at {pos+1}")
        cid, name = header.groups()
        body = [(i+1, lines[i]) for i in range(pos+1, stop) if lines[i].strip()]
        require(len(body) == 3 + len(expected), f"{cid}: invalid case row count")
        scope = SCOPE.fullmatch(body[0][1])
        require(scope is not None, f"{cid}: invalid scope row")
        label, tier, raw_refs = scope.groups()
        scope_refs = parse_refs(raw_refs, require)
        links = lineage(scope_refs, kus, evidence, sources)
        criteria = []
        require(body[1][1].startswith("- "), f"{cid}: invalid criteria line")
        for segment in body[1][1].removeprefix("- ").split(" / "):
            match = re.fullmatch(r"(R[1-9][0-9]*) (確認済|未確認|不適合)", segment)
            require(match is not None, f"{cid}: malformed criterion")
            ident, status = match.groups()
            criteria.append({"criterion_id": ident, "status": STATUS[status],
                             "canonical_status": status, "assessment_text": None,
                             "reference_role": "case_scope", "canonical_line": body[1][1],
                             "analysis_line": body[1][0], **links})
        require([r["criterion_id"] for r in criteria] == criterion_ids,
                f"{cid}: criterion order/count mismatch")
        require((label == "主要採択") == all(r["status"] == "confirmed" for r in criteria),
                f"{cid}: eligibility contradicts criteria")
        reason = REASON.fullmatch(body[2][1])
        require(reason is not None, f"{cid}: malformed assessment reason")
        reason_text, reason_refs = reason.groups()
        reason_links = lineage(parse_refs(reason_refs, require), kus, evidence, sources)
        require(set(reason_links["knowledge_unit_refs"]) <= set(scope_refs), f"{cid}: reason outside case scope")
        factors = []
        for line_no, raw in body[3:]:
            match = AXIS.fullmatch(raw)
            require(match is not None, f"{cid}: malformed category line {line_no}")
            ident, flabel, assessment, refs = match.groups()
            row_links = lineage(parse_refs(refs, require), kus, evidence, sources)
            require(set(row_links["knowledge_unit_refs"]) <= set(scope_refs), f"{cid}/{ident}: outside case scope")
            factors.append({"factor_id": ident, "factor_label": flabel, "canonical_status": None,
                            "applicability": None, "epistemic_status": None, "value": None,
                            "assessment_text": assessment, "limitations": None,
                            "reference_role": "category_scope", "canonical_line": raw,
                            "analysis_line": line_no, **row_links})
        require([(r["factor_id"], r["factor_label"]) for r in factors] == expected,
                f"{cid}: missing, duplicate, renamed or reordered category")
        cases.append({"case_id": cid, "name": name, "eligibility": ELIGIBILITY[label],
                      "canonical_eligibility": label, "canonical_tier": tier,
                      "assessment_reason": reason_text, "reason_knowledge_unit_refs": reason_links["knowledge_unit_refs"],
                      "reason_evidence_refs": reason_links["evidence_refs"], "reason_source_refs": reason_links["source_refs"],
                      "canonical_reason_line": body[2][1], "reason_analysis_line": body[2][0],
                      "canonical_header": lines[pos], "canonical_scope_line": body[0][1],
                      "scope_analysis_line": body[0][0], "analysis_line": pos+1,
                      "knowledge_unit_scope": scope_refs, "evidence_refs": links["evidence_refs"],
                      "source_refs": links["source_refs"], "criteria_assessments": criteria,
                      "factor_assessments": factors})
    require(len({c["case_id"] for c in cases}) == len(cases), "duplicate case ID")
    # 表の全データ行を照合する。Tierは原文、R条件と採択区分は明示ラベル。
    def cells(raw):
        require(raw.startswith("|") and raw.endswith("|"), "malformed summary row")
        return [s.strip() for s in raw.split("|")[1:-1]]
    headers = [(i, line) for i, line in enumerate(lines[start+1:starts[0]], start+1)
               if line.startswith("|")]
    require(len(headers) == 2 + len(cases), "summary row count mismatch")
    require(cells(headers[0][1]) == ["Case", "Tier", *criterion_ids, "採択区分", "Knowledge Units"],
            "summary header mismatch")
    require(all(re.fullmatch(r"---+", c) for c in cells(headers[1][1])) and
            len(cells(headers[1][1])) == 4 + len(criterion_ids), "summary delimiter mismatch")
    for case, (i, raw) in zip(cases, headers[2:]):
        row = cells(raw)
        wanted = [case["case_id"], case["canonical_tier"],
                  *[r["canonical_status"] for r in case["criteria_assessments"]],
                  case["canonical_eligibility"]]
        require(len(row) == len(wanted)+1 and row[:-1] == wanted and
                parse_refs(row[-1], require) == case["knowledge_unit_scope"], "summary contradicts case details")
        case["canonical_summary_line"] = raw
        case["summary_analysis_line"] = i+1
    return cases


def build_context_category_contract(context, analysis, provenance, kus, evidence, sources, *, require, lineage):
    framework, criteria = definitions(context, require)
    cases = parse_cases(analysis["working_answer"]["text"], framework, criteria, kus, evidence, sources,
                        require=require, lineage=lineage)
    factors = [r for c in cases for r in c["factor_assessments"]]
    statuses = [r["status"] for c in cases for r in c["criteria_assessments"]]
    return {"schema_version": "4.0.0", "artifact_type": "case_assessments", "authority": "derived",
            "contract": "context_categories_v4", "investigation_id": context["investigation_id"],
            "rq_id": context["rq_id"], "derived_from": provenance, "factor_framework": framework,
            "criteria_definitions": criteria,
            "summary": {"case_count": len(cases), "factor_assessment_count": len(factors),
                        "criterion_assessment_count": len(statuses),
                        "eligibility_counts": dict(sorted(Counter(c["eligibility"] for c in cases).items())),
                        "factor_rows_without_explicit_status": len(factors),
                        "criterion_status_counts": dict(sorted(Counter(statuses).items()))},
            "cases": cases}
