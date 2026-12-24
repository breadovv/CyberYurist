"""Parse every downloaded act listed in corpus/manifest.yaml into corpus/packages/<id>.jsonl.

Usage (from backend/):  py scripts/build_corpus.py
"""

import collections
import json
from pathlib import Path

import yaml

from app.corpus.html_source import html_to_lines
from app.corpus.parser import parse_act, write_jsonl

CORPUS = Path(__file__).resolve().parents[2] / "corpus"


def main() -> None:
    manifest = yaml.safe_load((CORPUS / "manifest.yaml").read_text(encoding="utf-8"))
    for act in manifest["acts"]:
        act_id = act["id"]
        html_path = CORPUS / "raw" / f"{act_id}.html"
        if not html_path.exists():
            print(f"SKIP {act_id}: {html_path.name} not found")
            continue
        meta_path = CORPUS / "raw" / f"{act_id}.meta.json"
        fetched = "unknown"
        if meta_path.exists():
            fetched = json.loads(meta_path.read_text(encoding="utf-8"))["fetched_at"][:10]
        recs = parse_act(
            html_to_lines(html_path.read_text(encoding="utf-8", errors="replace")),
            act_id=act_id,
            title=act.get("title_ru") or act["title"],
            number=str(act["number"]),
            revision=f"adilet-snapshot-{fetched}",
            source_url=act.get("source_url"),
        )
        write_jsonl(recs, CORPUS / "packages" / f"{act_id}.jsonl")
        status = dict(collections.Counter(r.status for r in recs))
        articles = len({r.article for r in recs})
        print(f"OK   {act_id}: {len(recs)} records, {articles} articles, {status}")


if __name__ == "__main__":
    main()
