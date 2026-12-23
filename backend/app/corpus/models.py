from datetime import date

from pydantic import BaseModel


class NormRecord(BaseModel):
    """One smallest citable unit of a legal act (paragraph, subparagraph or article body)."""

    act_id: str
    title: str
    number: str
    language: str = "ru"
    revision: str
    effective_from: date | None = None  # fill from revision history, NOT from ingestion date
    effective_to: date | None = None
    commencement_conditions: str | None = None
    source_url: str | None = None
    corpus_version: int = 0

    chapter: str | None = None
    article: str
    article_title: str = ""
    paragraph: str | None = None
    subparagraph: str | None = None
    unit: int | None = None  # ordinal of an unnumbered paragraph (абзац) within its parent

    status: str = "active"  # "active" | "excluded"
    text: str
    parent_text: str | None = None  # lead-in of the paragraph, for subparagraphs
    article_notes: list[str] = []  # "Сноска." amendment notes of the article, verbatim
    locator: str  # e.g. "ст. 12 п. 2 пп. 1"
    record_id: str = (
        ""  # unique id; the source law itself repeats some numbers (e.g. ст. 9 пп. 9-5)
    )
