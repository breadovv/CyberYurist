import json
from functools import lru_cache
from pathlib import Path

from app.config import settings
from app.corpus.models import NormRecord
from app.demo.search import Bm25, tokenize


class Store:
    def __init__(self, records: list[NormRecord]) -> None:
        self.records = records
        self.bm25 = Bm25(
            [tokenize(f"{r.article_title} {r.parent_text or ''} {r.text}") for r in records]
        )

    @classmethod
    def from_dir(cls, path: Path) -> "Store":
        records: list[NormRecord] = []
        for f in sorted(path.glob("*.jsonl")):
            with f.open(encoding="utf-8") as fh:
                records.extend(
                    NormRecord.model_validate(json.loads(line)) for line in fh if line.strip()
                )
        return cls(records)

    def acts(self) -> list[dict[str, str | int]]:
        seen: dict[str, dict[str, str | int]] = {}
        for r in self.records:
            a = seen.setdefault(
                r.act_id,
                {
                    "act_id": r.act_id,
                    "title": r.title,
                    "number": r.number,
                    "revision": r.revision,
                    "records": 0,
                },
            )
            a["records"] = int(a["records"]) + 1
        return list(seen.values())

    def lookup(
        self, act_id: str, article: str, paragraph: str | None = None, sub: str | None = None
    ) -> list[NormRecord]:
        out = [r for r in self.records if r.act_id == act_id and r.article == article]
        if paragraph is not None:
            out = [r for r in out if r.paragraph == paragraph]
        if sub is not None:
            out = [r for r in out if r.subparagraph == sub]
        return out

    def search(
        self, query: str, limit: int = 5, include_excluded: bool = False
    ) -> list[tuple[NormRecord, float]]:
        hits = self.bm25.top(tokenize(query), limit * 4)
        res = [(self.records[i], s) for i, s in hits]
        if not include_excluded:
            res = [(r, s) for r, s in res if r.status == "active"]
        return res[:limit]


@lru_cache(maxsize=1)
def get_store() -> Store:
    return Store.from_dir(settings.corpus_packages_dir)
