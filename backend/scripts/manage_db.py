"""Manage the PostgreSQL corpus.

py scripts/manage_db.py init              create tables
py scripts/manage_db.py load [--note ..]  load corpus/packages/*.jsonl as a NEW corpus version
py scripts/manage_db.py versions          list versions
py scripts/manage_db.py activate N        make version N active (rollback = activate an older one)
"""

import argparse
import json
from pathlib import Path

from psycopg.types.json import Jsonb

from app.config import settings
from app.corpus.models import NormRecord
from app.db import connect

SQL_INIT = Path(__file__).resolve().parents[1] / "sql" / "001_init.sql"

COLS = (
    "corpus_version, record_id, act_id, revision, effective_from, effective_to, "
    "commencement_conditions, source_url, chapter, article, article_title, paragraph, "
    "subparagraph, unit, status, text, parent_text, article_notes, locator"
)


def read_records(folder: Path) -> list[NormRecord]:
    records: list[NormRecord] = []
    for f in sorted(folder.glob("*.jsonl")):
        with f.open(encoding="utf-8") as fh:
            records.extend(NormRecord.model_validate(json.loads(x)) for x in fh if x.strip())
    ids = [r.record_id for r in records]
    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate record_id values: more than one .jsonl file for the same act?")
    return records


def cmd_init() -> None:
    with connect() as conn:
        conn.execute(SQL_INIT.read_text(encoding="utf-8"))
    print("tables ready")


def cmd_load(note: str) -> None:
    records = read_records(settings.corpus_packages_dir)
    if not records:
        raise SystemExit(
            f"No records in {settings.corpus_packages_dir}. Run build_corpus.py first."
        )
    with connect() as conn:  # one transaction: all or nothing
        cur = conn.cursor()
        cur.execute("INSERT INTO corpus_versions (note) VALUES (%s) RETURNING id", (note,))
        row = cur.fetchone()
        assert row is not None
        version = int(row[0])
        for a in {r.act_id: r for r in records}.values():
            cur.execute(
                "INSERT INTO acts (act_id, title, number, language, source_url) "
                "VALUES (%s,%s,%s,%s,%s) ON CONFLICT (act_id) DO UPDATE SET "
                "title=EXCLUDED.title, number=EXCLUDED.number, source_url=EXCLUDED.source_url",
                (a.act_id, a.title, a.number, a.language, a.source_url),
            )
        cur.executemany(
            f"INSERT INTO norms ({COLS}) VALUES ({', '.join(['%s'] * 19)})",
            [
                (
                    version,
                    r.record_id,
                    r.act_id,
                    r.revision,
                    r.effective_from,
                    r.effective_to,
                    r.commencement_conditions,
                    r.source_url,
                    r.chapter,
                    r.article,
                    r.article_title,
                    r.paragraph,
                    r.subparagraph,
                    r.unit,
                    r.status,
                    r.text,
                    r.parent_text,
                    Jsonb(r.article_notes),
                    r.locator,
                )
                for r in records
            ],
        )
        cur.execute("UPDATE corpus_versions SET active = false WHERE active")
        cur.execute("UPDATE corpus_versions SET active = true WHERE id = %s", (version,))
    print(f"loaded {len(records)} records as corpus version {version} (now active)")


def cmd_versions() -> None:
    with connect() as conn:
        rows = conn.execute(
            "SELECT v.id, v.created_at, v.active, v.note, count(n.id) "
            "FROM corpus_versions v LEFT JOIN norms n ON n.corpus_version = v.id "
            "GROUP BY v.id ORDER BY v.id"
        ).fetchall()
    for vid, created, active, note, n in rows:
        print(f"{'*' if active else ' '} v{vid}  {created:%Y-%m-%d %H:%M}  {n} records  {note}")


def cmd_activate(version: int) -> None:
    with connect() as conn:
        exists = conn.execute("SELECT 1 FROM corpus_versions WHERE id=%s", (version,)).fetchone()
        if not exists:
            raise SystemExit(f"No corpus version {version}")
        conn.execute("UPDATE corpus_versions SET active = false WHERE active")
        conn.execute("UPDATE corpus_versions SET active = true WHERE id = %s", (version,))
    print(f"corpus version {version} is now active")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    p_load = sub.add_parser("load")
    p_load.add_argument("--note", default="")
    sub.add_parser("versions")
    p_act = sub.add_parser("activate")
    p_act.add_argument("version", type=int)
    a = ap.parse_args()
    if a.cmd == "init":
        cmd_init()
    elif a.cmd == "load":
        cmd_load(a.note)
    elif a.cmd == "versions":
        cmd_versions()
    else:
        cmd_activate(a.version)


if __name__ == "__main__":
    main()
