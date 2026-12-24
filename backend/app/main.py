from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

from app.corpus.models import NormRecord
from app.demo.store import Store, get_store

app = FastAPI(title="CyberYurist", version="0.1.0")
STATIC = Path(__file__).parent / "static"

StoreDep = Annotated[Store, Depends(get_store)]


class SearchHit(BaseModel):
    score: float
    record: NormRecord


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/api/acts")
def acts(store: StoreDep) -> list[dict[str, str | int]]:
    return store.acts()


@app.get("/api/norm")
def norm(
    store: StoreDep, act: str, article: str, paragraph: str | None = None, sub: str | None = None
) -> list[NormRecord]:
    found = store.lookup(act, article, paragraph, sub)
    if not found:
        raise HTTPException(404, "No such provision in the local corpus")
    return found


@app.get("/api/search")
def search(
    store: StoreDep, q: str, limit: int = 5, include_excluded: bool = False
) -> list[SearchHit]:
    hits = store.search(q, limit=min(limit, 20), include_excluded=include_excluded)
    return [SearchHit(score=round(s, 3), record=r) for r, s in hits]
