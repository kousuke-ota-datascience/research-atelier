"""Deterministic rendering and section-level patching for RQ Working Answer bodies.

The canonical analysis remains the accepted Git ``30_analysis`` artifact. This
module only renders and patches the derived Notion current view.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Mapping, Sequence

WORKING_ANSWER_HEADING = "# Working Answer"
_EMPTY_NOTION_BODY = "<empty-block/>"
_H1_RE = re.compile(r"^#\s+.+")
_TARGET_H1_RE = re.compile(r"^#\s+Working Answer(?:\s+\{[^}]*\})?\s*$")


class DuplicateWorkingAnswerSectionError(ValueError):
    """Raised when more than one top-level Working Answer section exists."""


@dataclass(frozen=True)
class PatchResult:
    """Result of applying the deterministic Working Answer section patch."""

    markdown: str
    action: str  # CREATE | REPLACE | NOOP


def _nonempty_text(value: Any, *, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")
    return value.strip()


def _render_bullets(items: Sequence[str]) -> list[str]:
    return [f"- {_nonempty_text(item, field='list item')}" for item in items]


def _object_texts(items: Any, *, text_key: str, field: str) -> list[str]:
    if items is None:
        return []
    if not isinstance(items, list):
        raise ValueError(f"{field} must be an array")
    rendered: list[str] = []
    for index, item in enumerate(items):
        if not isinstance(item, Mapping):
            raise ValueError(f"{field}[{index}] must be an object")
        rendered.append(_nonempty_text(item.get(text_key), field=f"{field}[{index}].{text_key}"))
    return rendered


def _string_items(items: Any, *, field: str) -> list[str]:
    if items is None:
        return []
    if not isinstance(items, list):
        raise ValueError(f"{field} must be an array")
    return [_nonempty_text(item, field=f"{field}[{index}]") for index, item in enumerate(items)]


def _render_plain_table_delimiters(text: str) -> str:
    """Normalize plain GFM delimiter spacing and a surplus cell for presentation only.

    Require a plain header, a correctly sized delimiter (including alignment)
    or one-surplus unaligned delimiter, and data rows matching the header width.
    Notion plain tables do not preserve alignment. Separate following prose
    from the table to prevent GFM lazy continuation. Leave ambiguous tables,
    escaped pipes and code fences alone.
    The accepted analysis itself is never mutated.
    """
    lines = text.split("\n")
    in_fence = False
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.strip().startswith("```") or line.strip().startswith("~~~"):
            in_fence = not in_fence
            index += 1
            continue
        if in_fence or not line.startswith("|") or (index and lines[index - 1].startswith("|")):
            index += 1
            continue
        end = index + 1
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        table = lines[index:end]
        if len(table) >= 3 and all(row.endswith("|") and "\\" not in row and "`" not in row for row in table):
            cells = [row.split("|")[1:-1] for row in table]
            width = len(cells[0])
            if (
                width >= 2 and all(c.strip() for c in cells[0])
                and (
                    (len(cells[1]) in {width, width + 1} and all(c.strip() == "---" for c in cells[1]))
                    or (len(cells[1]) == width and all(re.fullmatch(r":?-{3,}:?", c.strip()) for c in cells[1]))
                )
                and all(len(row) == width for row in cells[2:])
            ):
                lines[index + 1] = "| " + " | ".join(["---"] * width) + " |"
                # A blank separator before headerless, equally wide continuation
                # rows is a presentation break, not a new table. Keep every cell
                # and row verbatim and join only a provably well-shaped run.
                if end + 1 < len(lines) and not lines[end].strip() and lines[end + 1].startswith("|"):
                    tail = end + 1
                    while tail < len(lines) and lines[tail].startswith("|"):
                        tail += 1
                    continuation = lines[end + 1:tail]
                    if all(row.endswith("|") and "\\" not in row and "`" not in row
                           and len(row.split("|")[1:-1]) == width
                           and not any(re.fullmatch(r":?-{3,}:?", c.strip()) for c in row.split("|")[1:-1])
                           for row in continuation):
                        del lines[end]
                        end = tail - 1
                if end < len(lines) and lines[end].strip() and not lines[end].startswith("#"):
                    lines.insert(end, "")
                    end += 1
        index = end
    return "\n".join(lines)


def render_working_answer_section(analysis: Mapping[str, Any]) -> str:
    """Render accepted ``30_analysis`` into the canonical Notion body section.

    ``Answer`` is always emitted. Optional list sections are omitted when the
    corresponding accepted analysis field is absent or empty. Internal
    lineage identifiers (J#### / K####) are intentionally not rendered.
    """

    if not isinstance(analysis, Mapping):
        raise ValueError("analysis must be an object")

    working_answer = analysis.get("working_answer")
    if not isinstance(working_answer, Mapping):
        raise ValueError("working_answer must be an object")
    answer_text = _nonempty_text(working_answer.get("text"), field="working_answer.text")

    judgments = _object_texts(analysis.get("judgments", []), text_key="statement", field="judgments")
    limitations = _object_texts(analysis.get("limitations", []), text_key="text", field="limitations")
    unresolved = _string_items(analysis.get("unresolved_questions", []), field="unresolved_questions")
    alternatives = _object_texts(
        analysis.get("alternative_interpretations", []),
        text_key="text",
        field="alternative_interpretations",
    )

    # Notion strips ordinary blank lines on write/read round trips. Keep the
    # canonical serialization as a block sequence without blank-line separators
    # so exact CURRENT/STALE comparison is stable after refetch.
    blocks: list[str] = [WORKING_ANSWER_HEADING, "## Answer", _render_plain_table_delimiters(answer_text)]

    for title, items in (
        ("Key Judgments", judgments),
        ("Limitations", limitations),
        ("Unresolved Questions", unresolved),
        ("Alternative Interpretations", alternatives),
    ):
        if items:
            blocks.extend([f"## {title}", *_render_bullets(items)])

    return "\n".join(blocks).rstrip()


def _notion_block_sequence(markdown: str, *, notion_readback: bool = False) -> str:
    """Normalize layout-only blank separators inserted by Notion NFM readback.

    The canonical renderer emits no empty spacer blocks. Notion may emit
    blank Markdown lines between headings and paragraphs when fetching the
    corresponding block sequence. Never discard nonblank text or reorder
    blocks; preserve blank lines inside code fences. In Notion readback only,
    unescape standard Markdown punctuation in prose (never table rows), so
    formula punctuation is not misclassified as a semantic change.
    """
    lines: list[str] = []
    in_fence = False
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            lines.append(line)
        elif in_fence:
            lines.append(line)
        elif line.strip():
            # Notion Flavored Markdown serializes inline bold as <b>...</b>
            # even when the accepted Git analysis used **...**. Treat only
            # this representation difference as equivalent for CURRENT checks.
            normalized = re.sub(r"<b>(.*?)</b>", r"**\1**", line)
            if notion_readback and not normalized.lstrip().startswith("|"):
                normalized = re.sub(r"\\([\[\]_|])", r"\1", normalized)
            lines.append(normalized)
    return "\n".join(lines).rstrip()


def _plain_table_row_indices(lines: Sequence[str]) -> set[int]:
    """Locate rows in well-formed plain tables, not isolated pipes or fenced code."""
    result: set[int] = set()
    index = 0
    in_fence = False
    while index < len(lines):
        line = lines[index]
        if line.strip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if in_fence or not line.startswith("|"):
            index += 1
            continue
        end = index + 1
        while end < len(lines) and lines[end].startswith("|"):
            end += 1
        rows = lines[index:end]
        if len(rows) >= 3 and all(row.endswith("|") and "\\" not in row and "`" not in row for row in rows):
            cells = [row.split("|")[1:-1] for row in rows]
            width = len(cells[0])
            if width >= 2 and all(len(row) == width for row in cells) and all(c.strip() == "---" for c in cells[1]):
                result.update(range(index + 2, end))
        index = end
    return result


def _notion_sections_equal(readback: str, rendered: str) -> bool:
    """Compare block text, allowing narrow Notion-only prose serialization.

    Notion escapes literal dollar signs and automatically links bare domains.
    Accept these representations only when the normalized line is exactly the
    expected canonical line. Never normalize inside fenced code or table rows.
    Explicit links with a different destination remain semantic differences.
    """
    actual = _notion_block_sequence(readback, notion_readback=True).splitlines()
    expected = _notion_block_sequence(rendered).splitlines()
    if len(actual) != len(expected):
        return False
    in_fence = False
    table_rows = _plain_table_row_indices(expected)
    for index, (observed, wanted) in enumerate(zip(actual, expected)):
        fence = wanted.strip().startswith("```")
        if observed != wanted:
            if in_fence or fence or "`" in wanted:
                return False
            if wanted.lstrip().startswith("|"):
                # Accept only the observed numeric-comparison escape in a
                # well-formed table data row; all cell text must still match.
                # Literal suffix footnote markers at the end of a table cell
                # can be escaped by Notion. Do not normalize emphasis or cell content.
                table_observed = re.sub(r"\\<(?=\d|\.\d)", "<", observed)
                table_observed = re.sub(r"(?<=[\w])\\\*(?=\s*\|)", "*", table_observed)
                if index not in table_rows or table_observed != wanted:
                    return False
                continue
            # Only a literal label linked to itself is an auto-link candidate.
            # Keep explicit canonical Markdown links unchanged where possible.
            def plain_autolink(match: re.Match[str]) -> str:
                label, url = match.groups()
                return label if url == "http://" + label and match.group(0) not in wanted else match.group(0)

            observed = re.sub(r"\[([A-Za-z0-9.-]+\.[A-Za-z]{2,}(?:/[A-Za-z0-9._~/%+-]+)?)\]\((http://[^()\s]+)\)", plain_autolink, observed)
            if observed != wanted:
                observed = observed.replace(r"\$", "$")
            if observed != wanted:
                # Notion escapes literal numeric comparisons in prose.
                # Require exact equality of the full line after unescaping.
                observed = re.sub(r"\\<(?=\d|\.\d)", "<", observed)
            if observed != wanted:
                # A literal numeric exponent can also be escaped by Notion.
                observed = re.sub(r"\\\^(?=[+-]?\d)", "^", observed)
            if observed != wanted:
                # NFM also escapes an exponent consisting of a single Latin
                # variable after a numeric base, e.g. 2^H. Keep the same exact
                # full-line equality requirement and do not normalize code
                # or table cells.
                observed = re.sub(r"(?<=\d)\\\^(?=[A-Za-z](?![A-Za-z0-9_]))", "^", observed)
            if observed != wanted:
                # Notion escapes literal asterisks in prose formulas such
                # as r*=... or [r*, ...]. Do not unescape emphasis markers.
                observed = re.sub(r"(?<=[\w])\\\*(?=[=,\]）)])", "*", observed)
            if observed != wanted:
                # NFM escapes literal suffix markers in CJK prose. Only accept
                # exact equality after removing that one representation escape.
                observed = re.sub(r"(?<=[\u3040-\u30ff\u3400-\u9fff])\\\*(?=[\u3000-\u30ff\u3400-\u9fff]|\s|$)", "*", observed)
            if observed != wanted:
                return False
        if fence:
            in_fence = not in_fence
    return True


def _top_level_heading_positions(markdown: str) -> tuple[list[int], list[int]]:
    """Return (all H1 line indices, target H1 line indices), ignoring code fences."""

    h1_positions: list[int] = []
    target_positions: list[int] = []
    in_fence = False

    for index, line in enumerate(markdown.splitlines()):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if _H1_RE.match(line) and not line.startswith("##"):
            h1_positions.append(index)
            if _TARGET_H1_RE.match(line):
                target_positions.append(index)

    return h1_positions, target_positions


def _section_bounds(markdown: str) -> tuple[int, int] | None:
    lines = markdown.splitlines()
    h1_positions, targets = _top_level_heading_positions(markdown)
    if len(targets) > 1:
        raise DuplicateWorkingAnswerSectionError(
            "multiple top-level '# Working Answer' headings found; projection is BLOCKED"
        )
    if not targets:
        return None

    start = targets[0]
    next_h1 = next((position for position in h1_positions if position > start), len(lines))
    return start, next_h1


def patch_working_answer_section(page_markdown: str, analysis: Mapping[str, Any]) -> PatchResult:
    """Create/replace only the top-level ``# Working Answer`` section.

    The rest of the RQ page body is preserved byte-for-byte at line granularity.
    A duplicate target heading is treated as an unsafe ambiguity and raises
    ``DuplicateWorkingAnswerSectionError``.
    """

    if not isinstance(page_markdown, str):
        raise ValueError("page_markdown must be a string")

    rendered = render_working_answer_section(analysis)
    body = page_markdown
    if body.strip() in {"", _EMPTY_NOTION_BODY}:
        return PatchResult(markdown=rendered, action="CREATE")

    bounds = _section_bounds(body)
    if bounds is None:
        # Append at the end of the RQ body. One newline is sufficient because
        # Notion itself owns visual block spacing and strips ordinary blank lines.
        separator = "" if body.endswith("\n") else "\n"
        return PatchResult(markdown=f"{body}{separator}{rendered}", action="CREATE")

    lines = body.splitlines()
    start, end = bounds
    current = "\n".join(lines[start:end]).rstrip()
    if _notion_sections_equal(current, rendered):
        return PatchResult(markdown=body, action="NOOP")

    replacement_lines = rendered.splitlines()
    patched_lines = [*lines[:start], *replacement_lines, *lines[end:]]
    return PatchResult(markdown="\n".join(patched_lines), action="REPLACE")


def working_answer_section_matches(page_markdown: str, analysis: Mapping[str, Any]) -> bool:
    """Return whether the unique body section equals the current deterministic rendering."""

    if not isinstance(page_markdown, str):
        raise ValueError("page_markdown must be a string")
    bounds = _section_bounds(page_markdown)
    if bounds is None:
        return False
    lines = page_markdown.splitlines()
    start, end = bounds
    current = "\n".join(lines[start:end]).rstrip()
    return _notion_sections_equal(current, render_working_answer_section(analysis))


def working_answer_projection_state(page_markdown: str, analysis: Mapping[str, Any]) -> str:
    """Derive body projection state for Workflow 00 completion logic.

    Returns one of ``MISSING``, ``STALE``, ``CURRENT``, or ``BLOCKED``.
    ``BLOCKED`` is reserved for ambiguous duplicate target headings.
    """

    try:
        bounds = _section_bounds(page_markdown)
    except DuplicateWorkingAnswerSectionError:
        return "BLOCKED"
    if bounds is None:
        return "MISSING"
    return "CURRENT" if working_answer_section_matches(page_markdown, analysis) else "STALE"


def build_projection_log_v2(
    *,
    target_rq_url: str,
    rq_id: str,
    source_investigation_id: str,
    source_30_analysis_commit_sha: str,
    projection_timestamp: str,
    result: str,
    note: str | None = None,
) -> dict[str, Any]:
    """Build the v2 body-section projection provenance record.

    Historical v1 ``projection_log.json`` records use ``target_property`` and
    are intentionally left untouched. New body projections use the structured
    ``projection_target`` field and are written separately as
    ``projection_log_v2.json``.
    """

    normalized_result = result.upper()
    if normalized_result not in {"SUCCESS", "FAILURE"}:
        raise ValueError("result must be SUCCESS or FAILURE")

    record: dict[str, Any] = {
        "schema_version": "2.0.0",
        "report_type": "projection_log",
        "target_rq_url": _nonempty_text(target_rq_url, field="target_rq_url"),
        "rq_id": _nonempty_text(rq_id, field="rq_id"),
        "source_investigation_id": _nonempty_text(
            source_investigation_id, field="source_investigation_id"
        ),
        "source_30_analysis_commit_sha": _nonempty_text(
            source_30_analysis_commit_sha, field="source_30_analysis_commit_sha"
        ),
        "projection_timestamp": _nonempty_text(projection_timestamp, field="projection_timestamp"),
        "projection_target": {
            "surface": "page_body",
            "section_heading": WORKING_ANSWER_HEADING,
        },
        "result": normalized_result,
    }
    if note is not None and note.strip():
        record["note"] = note.strip()
    return record
