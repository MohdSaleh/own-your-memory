from __future__ import annotations

import os
import http.client
import json
import time
import re
import subprocess
import urllib.error
import urllib.request
from typing import Any, Iterable
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from .core import Cursor, MemoryError, Store

POSTGRES_SCHEMA = """
CREATE TABLE IF NOT EXISTS categories(
  name TEXT PRIMARY KEY, prefix TEXT UNIQUE NOT NULL, purpose TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS id_counters(prefix TEXT PRIMARY KEY, next_value BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS sources(
  id TEXT PRIMARY KEY, title TEXT NOT NULL, origin TEXT, domain TEXT NOT NULL,
  approval_state TEXT NOT NULL, content TEXT NOT NULL, content_hash TEXT NOT NULL,
  created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS source_units(
  source_id TEXT NOT NULL REFERENCES sources(id), unit_id TEXT NOT NULL,
  ordinal INTEGER NOT NULL, text TEXT NOT NULL, PRIMARY KEY(source_id, unit_id));
CREATE TABLE IF NOT EXISTS entities(
  id TEXT PRIMARY KEY, category TEXT NOT NULL REFERENCES categories(name),
  title TEXT NOT NULL, body_markdown TEXT NOT NULL, status TEXT NOT NULL,
  confidence TEXT NOT NULL, domain TEXT NOT NULL, metadata_json JSONB NOT NULL,
  version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
  search_vector TSVECTOR GENERATED ALWAYS AS
    (to_tsvector('simple', coalesce(id,'') || ' ' || coalesce(category,'') || ' ' ||
                 coalesce(title,'') || ' ' || coalesce(body_markdown,''))) STORED);
CREATE TABLE IF NOT EXISTS entity_versions(
  entity_id TEXT NOT NULL, version INTEGER NOT NULL, title TEXT NOT NULL,
  body_markdown TEXT NOT NULL, status TEXT NOT NULL, confidence TEXT NOT NULL,
  metadata_json JSONB NOT NULL, changed_at TEXT NOT NULL, change_reason TEXT,
  PRIMARY KEY(entity_id, version));
CREATE TABLE IF NOT EXISTS relationships(
  source_entity_id TEXT NOT NULL, target_entity_id TEXT NOT NULL,
  relation_type TEXT NOT NULL, created_at TEXT NOT NULL,
  PRIMARY KEY(source_entity_id, target_entity_id, relation_type));
CREATE TABLE IF NOT EXISTS provenance(
  entity_id TEXT NOT NULL, source_id TEXT NOT NULL, source_units_json JSONB NOT NULL,
  evidence TEXT, batch_id TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS batches(
  id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES sources(id),
  state TEXT NOT NULL, extraction_json JSONB, verification_json JSONB,
  created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS coverage(
  batch_id TEXT NOT NULL, unit_id TEXT NOT NULL, disposition TEXT NOT NULL,
  reason TEXT, PRIMARY KEY(batch_id, unit_id));
CREATE TABLE IF NOT EXISTS app_config(
  key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS oauth_clients(
  client_id TEXT PRIMARY KEY, client_name TEXT NOT NULL,
  redirect_uris JSONB NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS oauth_refresh_tokens(
  token_hash TEXT PRIMARY KEY, client_id TEXT NOT NULL, scope TEXT NOT NULL,
  expires_at DOUBLE PRECISION NOT NULL);
CREATE TABLE IF NOT EXISTS oauth_codes(
  code_hash TEXT PRIMARY KEY, client_id TEXT NOT NULL,
  redirect_uri TEXT NOT NULL, scope TEXT NOT NULL,
  challenge TEXT NOT NULL, expires_at DOUBLE PRECISION NOT NULL);
CREATE TABLE IF NOT EXISTS audit_log(
  id BIGSERIAL PRIMARY KEY, action TEXT NOT NULL, actor TEXT,
  details_json JSONB NOT NULL, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_entities_domain_status ON entities(domain,status);
CREATE INDEX IF NOT EXISTS idx_entities_category ON entities(category);
CREATE INDEX IF NOT EXISTS idx_entities_search ON entities USING GIN(search_vector);
CREATE INDEX IF NOT EXISTS idx_rel_source ON relationships(source_entity_id);
CREATE INDEX IF NOT EXISTS idx_rel_target ON relationships(target_entity_id);
"""

def translate_sql(sql: str) -> str:
    """Translate the small SQLite subset used by core.py to PostgreSQL."""
    translated = sql.replace("?", "%s")
    translated = re.sub(r"\bINSERT OR IGNORE INTO\b", "INSERT INTO", translated, flags=re.I)
    if re.search(r"\bINSERT INTO\b", translated, re.I) and "ON CONFLICT" not in translated.upper():
        # Only the core's former INSERT OR IGNORE statements need this. They are
        # identified by the original text, so check before losing that marker.
        if re.search(r"\bINSERT OR IGNORE INTO\b", sql, re.I):
            translated = translated.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"
    return translated

def normalise_database_url(url: str) -> str:
    if not url:
        raise MemoryError("DATABASE_URL is empty")
    parsed = urlparse(url)
    if parsed.scheme not in {"postgres", "postgresql"}:
        raise MemoryError("DATABASE_URL must be a PostgreSQL URL")
    query = dict(parse_qsl(parsed.query))
    host = parsed.hostname or ""
    if host.endswith(".neon.tech") and "sslmode" not in query:
        query["sslmode"] = "require"
    return urlunparse(parsed._replace(query=urlencode(query)))

def redacted_location(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.hostname or "postgresql"
    port = f":{parsed.port}" if parsed.port else ""
    database = parsed.path.lstrip("/") or "postgres"
    return f"postgresql://{host}{port}/{database}"

class PostgresConnection:
    backend = "postgresql"

    def __init__(self, database_url: str, *, connect_timeout: int = 15):
        try:
            import psycopg
            from psycopg.rows import dict_row
        except ImportError as exc:
            raise MemoryError(
                "PostgreSQL support requires psycopg. Install with: pip install 'substrate-memory-mcp[postgres]'"
            ) from exc
        self.database_url = normalise_database_url(database_url)
        self._conn = psycopg.connect(
            self.database_url, row_factory=dict_row, connect_timeout=connect_timeout,
            application_name="substrate-memory-mcp")

    def execute(self, sql: str, params: Iterable[Any] = (), *, retry_disconnects: int = 3):
        return Cursor(self._conn.execute(translate_sql(sql), tuple(params)))

    def executescript(self, sql: str) -> None:
        for statement in [s.strip() for s in sql.split(";") if s.strip()]:
            self._conn.execute(statement)

    def commit(self) -> None:
        self._conn.commit()

    def rollback(self) -> None:
        self._conn.rollback()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()
        return False


class _HttpCursor:
    def __init__(self, rows):
        self._rows = rows
    def fetchone(self):
        return self._rows[0] if self._rows else None
    def fetchall(self):
        return self._rows

class NeonHttpConnection:
    """Neon serverless HTTP transport.

    Useful where raw PostgreSQL TCP egress is unavailable. Each statement
    auto-commits, so this transport is for schema/admin/status work and
    single-statement operations. Use the TCP PostgresConnection for the
    production MCP server where interactive transactions matter.
    """
    backend = "postgresql"

    def __init__(self, database_url: str, *, timeout: int = 30):
        parsed = urlparse(normalise_database_url(database_url))
        query = [(k, v) for k, v in parse_qsl(parsed.query) if k != "channel_binding"]
        self.database_url = urlunparse(parsed._replace(query=urlencode(query)))
        host = parsed.hostname or ""
        if not host.endswith(".neon.tech"):
            raise MemoryError("Neon HTTP transport requires a neon.tech host")
        api_host = re.sub(r"^[^.]+\.", "api.", host)
        self.endpoint = f"https://{api_host}/sql"
        self.timeout = timeout

    def execute(self, sql: str, params: Iterable[Any] = (), *, retry_disconnects: int = 3):
        translated = " ".join(translate_sql(sql).split())
        counter = 0
        def repl(_match):
            nonlocal counter
            counter += 1
            return f"${counter}"
        translated = re.sub(r"%s", repl, translated)
        payload = json.dumps({"query": translated, "params": list(params)})
        # Use curl for the HTTPS request. In some sandboxed environments the
        # Python urllib proxy path intermittently disconnects on Neon SQL
        # requests, while curl's proxy handling is reliable. The connection
        # string is passed through curl's stdin config, never argv or logs.
        config = "\n".join([
            f'url = "{self.endpoint}"',
            'request = "POST"',
            'header = "Content-Type: application/json"',
            f'header = "Neon-Connection-String: {self.database_url}"',
            f'data = {json.dumps(payload)}',
            'silent',
            'show-error',
            'fail-with-body',
            f'max-time = {self.timeout}',
        ]) + "\n"
        result = None
        for attempt in range(retry_disconnects + 1):
            proc = subprocess.run(["curl", "-K", "-"], input=config, text=True,
                                  capture_output=True, timeout=self.timeout + 10)
            if proc.returncode == 0:
                result = json.loads(proc.stdout)
                break
            if attempt >= retry_disconnects:
                detail = (proc.stdout or proc.stderr)[:1000]
                raise MemoryError(f"Neon HTTP SQL failed: {detail}")
            time.sleep(min(2 ** attempt, 8))
        rows = result.get("rows", [])
        fields = [f.get("name") for f in result.get("fields", [])]
        if rows and isinstance(rows[0], list) and fields:
            rows = [dict(zip(fields, row)) for row in rows]
        return Cursor(_HttpCursor(rows))

    def executescript(self, sql: str) -> None:
        for statement in [s.strip() for s in sql.split(";") if s.strip()]:
            self.execute(statement, retry_disconnects=5)

    def commit(self) -> None:
        return None

    def rollback(self) -> None:
        return None

    def close(self) -> None:
        return None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

def open_postgres_store(database_url: str | None = None, *, transport: str = "tcp") -> Store:
    url = database_url or os.environ.get("DATABASE_URL") or os.environ.get("NEON_DATABASE_URL")
    if not url:
        raise MemoryError("Set DATABASE_URL or NEON_DATABASE_URL, or pass --database-url")
    connection = NeonHttpConnection(url) if transport == "neon-http" else PostgresConnection(url)
    return Store(connection=connection, backend="postgresql",
                 location=redacted_location(url), schema_sql=POSTGRES_SCHEMA)

def enable_pgvector(store: Store) -> dict[str, Any]:
    """Optional derived semantic-search table. Canonical entities remain unchanged."""
    if store.backend != "postgresql":
        raise MemoryError("pgvector is only available on PostgreSQL")
    with store.conn:
        store.conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        store.conn.execute("""
            CREATE TABLE IF NOT EXISTS entity_embeddings(
              entity_id TEXT PRIMARY KEY REFERENCES entities(id) ON DELETE CASCADE,
              model TEXT NOT NULL, dimensions INTEGER NOT NULL,
              embedding VECTOR NOT NULL, updated_at TEXT NOT NULL)""")
    return {"pgvector": "enabled", "table": "entity_embeddings"}

TABLE_ORDER = [
    "categories", "id_counters", "sources", "source_units", "entities",
    "entity_versions", "relationships", "provenance", "batches", "coverage", "audit_log",
]

def migrate_sqlite_to_postgres(source: Store, target: Store) -> dict[str, int]:
    """Copy a SQLite MVP store into an empty PostgreSQL store, preserving IDs."""
    if target.backend != "postgresql":
        raise MemoryError("Migration target must be PostgreSQL")
    existing = target.status()["entities"]
    if existing:
        raise MemoryError("Migration target already contains entities; refusing to overwrite")
    copied: dict[str, int] = {}
    with target.conn:
        for table in reversed(TABLE_ORDER):
            if table not in {"categories", "id_counters"}:
                target.conn.execute(f"DELETE FROM {table}")
        for table in TABLE_ORDER:
            rows = source.conn.execute(f"SELECT * FROM {table}").fetchall()
            if table == "entities":
                columns = ["id", "category", "title", "body_markdown", "status", "confidence",
                           "domain", "metadata_json", "version", "created_at", "updated_at"]
            else:
                columns = list(rows[0].keys()) if rows else []
            if table in {"categories", "id_counters"}:
                target.conn.execute(f"DELETE FROM {table}")
            for row in rows:
                placeholders = ",".join("?" for _ in columns)
                target.conn.execute(
                    f"INSERT INTO {table}({','.join(columns)}) VALUES({placeholders})",
                    tuple(row[column] for column in columns))
            copied[table] = len(rows)
    return copied
