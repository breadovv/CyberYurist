from fastapi.testclient import TestClient

from app.corpus.models import NormRecord
from app.demo.store import Store, get_store
from app.main import app


def rec(
    article: str, text: str, paragraph: str | None = None, status: str = "active"
) -> NormRecord:
    return NormRecord(
        act_id="a",
        title="T",
        number="1",
        revision="r",
        article=article,
        paragraph=paragraph,
        text=text,
        status=status,
        locator=f"ст. {article}",
        record_id=f"a/{article}/{paragraph}",
    )


STORE = Store(
    [
        rec("1", "Биометрические данные субъекта", "1"),
        rec("2", "Согласие субъекта на сбор данных", "1"),
        rec("3", "Исключен законом", "1", status="excluded"),
    ]
)
app.dependency_overrides[get_store] = lambda: STORE
client = TestClient(app)


def test_lookup_exact_and_missing():
    assert client.get("/api/norm", params={"act": "a", "article": "2"}).json()[0]["article"] == "2"
    assert client.get("/api/norm", params={"act": "a", "article": "99"}).status_code == 404


def test_search_finds_inflected_words_and_hides_excluded():
    hits = client.get("/api/search", params={"q": "биометрических данных"}).json()
    assert hits[0]["record"]["article"] == "1"
    hits = client.get("/api/search", params={"q": "исключен"}).json()
    assert hits == []
    hits = client.get("/api/search", params={"q": "исключен", "include_excluded": True}).json()
    assert hits[0]["record"]["status"] == "excluded"


def test_index_page_served():
    r = client.get("/")
    assert r.status_code == 200 and "CyberYurist" in r.text
