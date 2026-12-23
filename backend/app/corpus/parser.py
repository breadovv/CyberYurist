"""Structural parser for Russian-language Kazakhstan legal texts.

Input is a list of `Line` objects: one line per source paragraph. Build them with
`lines_from_text` (plain text) or `app.corpus.html_source.html_to_lines` (Adilet HTML).
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from app.corpus.models import NormRecord

NUM = r"\d+(?:-\d+)?"
CHAPTER_RE = re.compile(rf"^Глава\s+({NUM})\.\s*(.*)$")
ARTICLE_RE = re.compile(rf"^Статья\s+({NUM})\.\s*(.*)$")
PARA_RE = re.compile(rf"^({NUM})\.\s+(.*)$")
SUB_RE = re.compile(rf"^({NUM})\)\s+(.*)$")
EXCLUDED_RE = re.compile(rf"^{NUM}[.)]\s*исключен[аоы]?\b", re.IGNORECASE)
NOTE_PREFIX = "Сноска."


@dataclass(frozen=True)
class Line:
    text: str
    kind: str = "body"  # "heading" | "note" | "body"


def lines_from_text(text: str) -> list[Line]:
    """Plain text: every non-empty line is one source paragraph."""
    out: list[Line] = []
    for raw in text.splitlines():
        t = " ".join(raw.split())
        if t:
            out.append(Line(t, "note" if t.startswith(NOTE_PREFIX) else "body"))
    return out


def _locator(rec: NormRecord, show_unit: bool) -> str:
    parts = [f"ст. {rec.article}"]
    if rec.paragraph:
        parts.append(f"п. {rec.paragraph}")
    if rec.subparagraph:
        parts.append(f"пп. {rec.subparagraph}")
    if show_unit and rec.unit is not None:
        parts.append(f"абз. {rec.unit}")
    return " ".join(parts)


def _finalize(records: list[NormRecord], notes: list[str]) -> None:
    """Set article notes and locators once all units of the article are known."""
    group_size: dict[str | None, int] = {}
    for r in records:
        if r.subparagraph is None:
            group_size[r.paragraph] = group_size.get(r.paragraph, 0) + 1
    seen: dict[str, int] = {}
    for r in records:
        r.article_notes = list(notes)
        if r.subparagraph is not None or r.unit is None:
            r.locator = _locator(r, show_unit=False)
        elif r.paragraph is None:
            r.locator = _locator(r, show_unit=group_size[None] > 1)
        else:
            r.locator = _locator(r, show_unit=r.unit > 1)
        base = f"{r.act_id}/{r.locator}"
        seen[base] = seen.get(base, 0) + 1
        r.record_id = base if seen[base] == 1 else f"{base}#{seen[base]}"


def parse_act(
    lines: Iterable[Line],
    *,
    act_id: str,
    title: str,
    number: str,
    revision: str,
    source_url: str | None = None,
    corpus_version: int = 0,
    language: str = "ru",
) -> list[NormRecord]:
    out: list[NormRecord] = []
    cur: list[NormRecord] = []
    notes: list[str] = []
    chapter: str | None = None
    article: str | None = None
    article_title = ""
    paragraph: str | None = None
    unit = 0
    last_unit_text: str | None = None

    def close_article() -> None:
        nonlocal cur, notes
        if cur:
            _finalize(cur, notes)
            out.extend(cur)
        cur, notes = [], []

    def emit(
        text: str, *, sub: str | None, unit_no: int | None, parent: str | None, excluded: bool
    ) -> None:
        assert article is not None
        cur.append(
            NormRecord(
                act_id=act_id,
                title=title,
                number=number,
                language=language,
                revision=revision,
                source_url=source_url,
                corpus_version=corpus_version,
                chapter=chapter,
                article=article,
                article_title=article_title,
                paragraph=paragraph,
                subparagraph=sub,
                unit=unit_no,
                status="excluded" if excluded else "active",
                text=text,
                parent_text=parent,
                locator="",
            )
        )

    for ln in lines:
        text = ln.text.strip()
        if not text:
            continue
        if ln.kind != "note":
            if m := CHAPTER_RE.match(text):
                close_article()
                chapter, article = m.group(1), None
                continue
            if m := ARTICLE_RE.match(text):
                close_article()
                article, article_title = m.group(1), m.group(2).strip()
                paragraph, unit, last_unit_text = None, 0, None
                continue
        if article is None:
            continue  # preamble, notices, table of contents
        if ln.kind == "note":
            notes.append(text)
        elif m := SUB_RE.match(text):
            emit(
                m.group(2),
                sub=m.group(1),
                unit_no=None,
                parent=last_unit_text,
                excluded=bool(EXCLUDED_RE.match(text)),
            )
        elif m := PARA_RE.match(text):
            paragraph, unit, last_unit_text = m.group(1), 1, m.group(2)
            emit(
                m.group(2),
                sub=None,
                unit_no=unit,
                parent=None,
                excluded=bool(EXCLUDED_RE.match(text)),
            )
        else:
            unit += 1
            last_unit_text = text
            emit(text, sub=None, unit_no=unit, parent=None, excluded=False)
    close_article()
    return out


def write_jsonl(records: Iterable[NormRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(r.model_dump_json() + "\n")
