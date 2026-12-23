from app.corpus.parser import parse_act

SAMPLE = """
Глава 1. Общие положения
Статья 1. Основные понятия
В настоящем Законе используются следующие основные понятия:
1) персональные данные – сведения, относящиеся к определенному субъекту;
2) блокирование персональных данных – действия по временному
прекращению сбора данных.
Статья 2. Сфера действия
1. Настоящий Закон регулирует отношения в сфере персональных данных.
2. Действие Закона не распространяется на:
1) личные нужды;
2) архивы.
Статья 3. Заключительная
Текст без нумерации.
"""

KW = dict(act_id="test", title="Тест", number="1", revision="2026-01-01")


def by_locator(records):
    return {r.locator: r for r in records}


def test_parses_articles_paragraphs_subparagraphs():
    recs = by_locator(parse_act(SAMPLE, **KW))
    assert "ст. 1" in recs  # lead-in of article 1
    assert recs["ст. 1 пп. 1"].text.startswith("персональные данные")
    assert recs["ст. 1 пп. 1"].parent_text.startswith("В настоящем Законе")
    assert recs["ст. 2 п. 1"].text.startswith("Настоящий Закон регулирует")
    assert recs["ст. 2 п. 2 пп. 2"].text == "архивы."
    assert recs["ст. 2 п. 2 пп. 1"].chapter == "1"


def test_continuation_lines_are_joined():
    recs = by_locator(parse_act(SAMPLE, **KW))
    assert "временному прекращению сбора данных" in recs["ст. 1 пп. 2"].text


def test_article_without_numbering():
    recs = by_locator(parse_act(SAMPLE, **KW))
    assert recs["ст. 3"].text == "Текст без нумерации."
    assert recs["ст. 3"].article_title == "Заключительная"