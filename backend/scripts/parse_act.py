"""Parse an act (Adilet .html or plain .txt) into JSONL and print sanity statistics."""

import argparse
import collections
from pathlib import Path

from app.corpus.html_source import html_to_lines
from app.corpus.parser import Line, lines_from_text, parse_act, write_jsonl


def article_key(a: str) -> tuple[int, ...]:
    return tuple(int(x) for x in a.split("-"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--act-id", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--number", required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--source-url")
    a = ap.parse_args()

    raw = Path(a.input).read_text(encoding="utf-8", errors="replace")
    lines: list[Line] = (
        html_to_lines(raw) if a.input.lower().endswith((".html", ".htm")) else lines_from_text(raw)
    )
    recs = parse_act(
        lines,
        act_id=a.act_id,
        title=a.title,
        number=a.number,
        revision=a.revision,
        source_url=a.source_url,
    )
    if not recs:
        raise SystemExit("No articles found: check the input format ('Статья N.' headings).")
    write_jsonl(recs, Path(a.output))

    heading_articles = {
        ln.text.split()[1].rstrip(".")
        for ln in lines
        if ln.kind == "heading" and ln.text.startswith("Статья")
    }
    parsed = {r.article for r in recs}
    n_art = len(parsed)
    print(f"records: {len(recs)}, articles: {n_art} (headings in source: {len(heading_articles)})")
    print("headings without records:", sorted(heading_articles - parsed, key=article_key))
    print("status:", dict(collections.Counter(r.status for r in recs)))
    n_sub = sum(1 for r in recs if r.subparagraph)
    print("with subparagraph:", n_sub)
    locs = collections.Counter(r.locator for r in recs)
    print("repeated locators (source repeats numbers):", [k for k, v in locs.items() if v > 1])
    longest = max(recs, key=lambda r: len(r.text))
    print(f"longest record: {longest.locator}, {len(longest.text)} chars")
    for r in (recs[0], recs[len(recs) // 2], recs[-1]):
        print("-", r.locator, "|", r.text[:100])


if __name__ == "__main__":
    main()
