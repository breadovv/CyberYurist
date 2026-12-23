from datetime import date

from pydantic import BaseModel


class NormRecord(BaseModel):

    act_id: str
    title: str
    number: str
    language: str = "ru"
    revision: str
    effective_from: date | None = None  
    effective_to: date | None = None
    commencement_conditions: str | None = None
    source_url: str | None = None
    corpus_version: int = 0

    chapter: str | None = None
    article: str
    article_title: str = ""
    paragraph: str | None = None
    subparagraph: str | None = None

    text: str
    parent_text: str | None = None  
    locator: str  # e.g. "ст. 12 п. 2 пп. 1"