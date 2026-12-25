from pathlib import Path

import psycopg
import pytest

from app.db import connect

SQL = Path(__file__).resolve().parents[1] / "sql" / "001_init.sql"


def test_schema_is_idempotent() -> None:
    try:
        conn = connect()
    except psycopg.OperationalError:
        pytest.skip("PostgreSQL is not available")
    with conn:
        conn.execute(SQL.read_text(encoding="utf-8"))
        conn.execute(SQL.read_text(encoding="utf-8"))
        row = conn.execute("SELECT to_regclass('public.norms')").fetchone()
        assert row is not None and row[0] == "norms"
