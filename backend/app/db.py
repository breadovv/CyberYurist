from typing import Any

import psycopg

from app.config import settings

Conn = psycopg.Connection[tuple[Any, ...]]


def connect() -> Conn:
    return psycopg.connect(settings.database_url)
