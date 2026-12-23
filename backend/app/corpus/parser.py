"""Structural parser for Russian-language Kazakhstan legal texts (plain text input)."""

import re
from collections.abc import Iterable
from pathlib import Path

from app.corpus.models import NormRecord

NUM = r"\d+(?:-\d+)?"
CHAPTER_RE = re.compile(rf"^Глава\s+({NUM})\.\s*(.*)$")
ARTICLE_RE = re.compile(rf"^Статья\s+({NUM})\.\s*(.*)$")
PARA_RE = re.compile(rf"^({NUM})\.\s+(.*)$")
SUB_RE = re.compile(rf"^({NUM})\)\s+(.*)$")


def _locator(article: str, paragraph: str | None, sub: str | None) -> str:
    parts = [f"ст. {article}"]
    if paragraph:
        parts.append(f"п. {paragraph}")
    if sub:
        parts.append(f"пп. {sub}")
    return " ".join(parts)


def parse_act(
    text: str,
    *,
    act_id: str,
    title: str,
    number: str,
    revision: str,
    source_url: str | None = None,
    corpus_version: int = 0,
    language: str = "ru",
) -> list[NormRecord]:
    records: list[NormRecord] = []
    chapter: str | None = None
    article: str | None = None
    article_title = ""
    paragraph: str | None = None
    sub: str | None = None
    buf: list[str] = []
    parent_text: str | None = None

    def flush() -> None:
        nonlocal buf
        body = " ".join(s for s in buf if s).strip()
        buf = []
        if article is None or not body:
            return
        records.append(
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
                text=body,
                parent_text=parent_text if sub else None,
                locator=_locator(article, paragraph, sub),
            )
        )

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := CHAPTER_RE.match(line):
            flush()
            chapter = m.group(1)
            article = None
            continue
        if m := ARTICLE_RE.match(line):
            flush()
            article, article_title = m.group(1), m.group(2).strip()
            paragraph = sub = parent_text = None
            continue
        if article is None:
            continue  
        if m := SUB_RE.match(line):
            if sub is None:
                lead_in = " ".join(buf).strip()
                flush()  
                parent_text = lead_in or None
            else:
                flush()
            sub = m.group(1)
            buf = [m.group(2)]
            continue
        if m := PARA_RE.match(line):
            flush()
            paragraph, sub, parent_text = m.group(1), None, None
            buf = [m.group(2)]
            continue
        buf.append(line)  
    flush()
    return records


def write_jsonl(records: Iterable[NormRecord], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(r.model_dump_json() + "\n")