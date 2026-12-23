from app.corpus.html_source import html_to_lines
from app.corpus.parser import lines_from_text, parse_act

SAMPLE = """
Глава 1. Общие положения
Статья 1. Основные понятия
В настоящем Законе используются следующие основные понятия:
1) исключен Законом РК от 09.01.2026 № 256-VIII
2) персональные данные – сведения, относящиеся к определенному субъекту;
2-1) блокирование – действия по временному прекращению сбора данных.
Сноска. Статья 1 с изменениями, внесенными законом РК от 25.06.2020 № 347-VI.
Статья 2. Сфера действия
1. Настоящий Закон регулирует отношения в сфере персональных данных.
Второй абзац первого пункта.
2. Действие Закона не распространяется на:
1) личные нужды;
2) архивы.
Статья 3. Заключительная
Текст без нумерации.
Второй абзац статьи.
"""

KW = {"act_id": "t", "title": "Тест", "number": "1", "revision": "x"}


def parse():
    return {r.locator: r for r in parse_act(lines_from_text(SAMPLE), **KW)}


def test_structure_and_locators():
    recs = parse()
    assert recs["ст. 1"].text.startswith("В настоящем Законе")
    assert recs["ст. 1 пп. 2"].text.startswith("персональные данные")  # number stripped
    assert recs["ст. 1 пп. 2"].parent_text.startswith("В настоящем Законе")
    assert recs["ст. 1 пп. 2-1"].subparagraph == "2-1"
    assert recs["ст. 2 п. 1"].text.startswith("Настоящий Закон регулирует")
    assert recs["ст. 2 п. 1 абз. 2"].text == "Второй абзац первого пункта."
    assert recs["ст. 2 п. 2 пп. 2"].text == "архивы."
    assert recs["ст. 2 п. 2 пп. 1"].chapter == "1"


def test_excluded_and_notes():
    recs = parse()
    assert recs["ст. 1 пп. 1"].status == "excluded"
    assert recs["ст. 1 пп. 2"].status == "active"
    assert recs["ст. 1 пп. 2"].article_notes[0].startswith("Сноска. Статья 1")
    assert recs["ст. 2 п. 1"].article_notes == []


def test_unnumbered_paragraphs_get_abz():
    recs = parse()
    assert recs["ст. 3 абз. 1"].text == "Текст без нумерации."
    assert recs["ст. 3 абз. 2"].article_title == "Заключительная"


def test_duplicate_numbers_get_unique_ids():
    text = "Статья 9. X\n9-5) первое;\n9-5) второе."
    recs = parse_act(lines_from_text(text), **KW)
    assert [r.locator for r in recs] == ["ст. 9 пп. 9-5", "ст. 9 пп. 9-5"]
    assert recs[0].record_id != recs[1].record_id


def test_html_source():
    html = (
        '<div class="law-paragraph"><p>Вниманию пользователей!</p></div>'
        '<div class="law-paragraph"><h3>Статья 1. Цель</h3></div>'
        '<div class="law-paragraph"><p>1. Первый <a href="#">пункт</a>.</p></div>'
        '<div class="law-paragraph"><p>Сноска. Статья 1 изменена.</p></div>'
    )
    recs = parse_act(html_to_lines(html), **KW)
    assert len(recs) == 1
    assert recs[0].text == "Первый пункт."
    assert recs[0].article_notes == ["Сноска. Статья 1 изменена."]
