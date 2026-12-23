"""Read an Adilet page saved as HTML ("Веб-страница, только HTML") into parser lines."""

from bs4 import BeautifulSoup

from app.corpus.parser import NOTE_PREFIX, Line


def html_to_lines(html: str) -> list[Line]:
    soup = BeautifulSoup(html, "html.parser")
    lines: list[Line] = []
    for div in soup.select("div.law-paragraph"):
        text = " ".join(div.get_text().split())
        if not text:
            continue
        if div.find("h3") is not None:
            kind = "heading"
        elif text.startswith(NOTE_PREFIX):
            kind = "note"
        else:
            kind = "body"
        lines.append(Line(text, kind))
    return lines
