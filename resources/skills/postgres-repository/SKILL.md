---
name: postgres-repository
description: Guide for implementing PostgreSQL persistence using ports and adapters (hexagonal architecture) with psycopg 3. Use when adding PostgreSQL storage to a Python project, creating a repository backed by Postgres, writing contract tests for a Postgres adapter, or setting up full-text search with tsvector. Also use when the user mentions database migrations, schema creation, or connecting psycopg to a project with hexagonal architecture.
---

# PostgreSQL Repository — Ports & Adapters

This skill covers how to add PostgreSQL persistence to a Python project using hexagonal architecture with psycopg 3. It follows strict TDD and the patterns below have been validated in practice.

## Connection Type

psycopg 3 connections need an explicit row type for pyright strict mode:

```python
import psycopg

conn: psycopg.Connection[tuple[object, ...]]
```

Use this type in constructor signatures and `create_schema()` functions.

## Schema Creation

Always idempotent — the function should be safe to call on every startup:

```python
SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS things (
    uuid TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_things_name ON things (...);
"""

def create_schema(conn: psycopg.Connection[tuple[object, ...]]) -> None:
    conn.execute(SCHEMA_SQL)
    conn.commit()
```

Never drop tables. Use `CREATE TABLE IF NOT EXISTS` to preserve existing data.

## Idempotent Saves (Upserts)

Use `ON CONFLICT ... DO UPDATE` so re-importing the same data is safe:

```python
conn.execute(
    """
    INSERT INTO things (uuid, name)
    VALUES (%s, %s)
    ON CONFLICT (uuid) DO UPDATE SET
        name = EXCLUDED.name
    """,
    (thing.uuid, thing.name),
)
conn.commit()
```

Always commit after the full save operation, not after each individual INSERT.

## Full-Text Search with tsvector

For search columns, use a generated `tsvector` column with a GIN index:

```sql
CREATE TABLE IF NOT EXISTS messages (
    uuid TEXT PRIMARY KEY,
    text TEXT NOT NULL,
    search_vector tsvector GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
);

CREATE INDEX IF NOT EXISTS idx_messages_search ON messages USING GIN (search_vector);
```

Query with `plainto_tsquery` (handles plain user input safely — no special syntax needed):

```python
rows = conn.execute(
    """
    SELECT uuid, text FROM messages
    WHERE search_vector @@ plainto_tsquery('english', %s)
    """,
    (term,),
).fetchall()
```

## Repository Adapter Structure

The adapter implements the port ABC and takes a connection in its constructor:

```python
from eustace.ports.conversation_repository import ConversationRepository

class PostgresConversationRepository(ConversationRepository):
    def __init__(self, conn: psycopg.Connection[tuple[object, ...]]) -> None:
        self._conn = conn

    def save(self, conversation: Conversation) -> None:
        # upsert logic + self._conn.commit()
        ...

    def search(self, term: str) -> list[SearchResult]:
        # query + return mapped results
        ...
```

## Configuration

Database URLs never appear in code. `.env` holds one URL per environment, under different keys: the production database and a dedicated test database that tests may truncate and drop.

```
DATABASE_URL=postgresql://app_user:secret@db.example.com:5432/myapp
TEST_DATABASE_URL=postgresql://app_user:secret@localhost:5432/myapp_test
```

Each URL names the host, port, user and password in full. Don't use the socket shortcut (`postgresql:///myapp`): it hides who connects and how, and it stops working the moment the database moves off the local machine. `.env` is never committed.

Code passes the *name of the key*, never the URL. A small `connect(url_key)` function in the adapters reads `.env` with `python-dotenv` and returns a connection; the repository keeps taking a connection. Production code calls `connect("DATABASE_URL")`, tests call `connect("TEST_DATABASE_URL")`, so the key is the only thing that differs. Don't write a separate test for reading the environment: every adapter test exercises it.

```python
import os

import psycopg
from dotenv import load_dotenv

type Connection = psycopg.Connection[tuple[object, ...]]


def connect(url_key: str) -> Connection:
    load_dotenv()
    return psycopg.connect(os.environ[url_key])
```

Tests must never fall back to the production key: a test run would then truncate real data.

## Connection Lifetime

Production code opens one connection and keeps it for as long as the work lasts: don't connect per call. The composition root opened the connection, so an object there owns it and closes it. The repository adapters keep taking a connection and never close it themselves.

```python
class SearchSession:
    def __init__(self, connection: Connection, searcher: VaultSearcher) -> None:
        self._connection = connection
        self._searcher = searcher

    def search(self, word: str) -> list[str]:
        return self._searcher.search(word)

    def close(self) -> None:
        self._connection.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


def open_session(vault_path: Path, url_key: str = "DATABASE_URL") -> SearchSession:
    connection = connect(url_key)
    return SearchSession(connection, VaultSearcher(..., PostgresNoteIndex(connection)))
```

A long-running program calls `open_session()` once, uses the session for many calls, and calls `close()` at shutdown; a script uses `with open_session(...) as session:`. An unclosed connection that has run a query without committing holds a lock on the table, which blocks TRUNCATE, DROP and ALTER from any other connection.

Test it end to end: after `close()` (or the end of the `with` block), a separate connection sets `lock_timeout = '2s'` and takes `LOCK TABLE ... IN ACCESS EXCLUSIVE MODE`, then rolls back. The lock times out if the session is still holding its connection.

## Contract Tests

Contract tests verify the adapter against the port's behavioural contract. They subclass a shared abstract test class that defines the expected behaviour.

```python
import psycopg
import pytest
from collections.abc import Generator

from eustace.adapters.postgres_repository import PostgresConversationRepository, connect, create_schema

TEST_URL_KEY = "TEST_DATABASE_URL"

@pytest.mark.postgres
class TestPostgresRepository(ConversationRepositoryContract):
    @pytest.fixture(autouse=True)
    def _setup_db(self) -> Generator[None]:
        self._conn = connect(TEST_URL_KEY)
        create_schema(self._conn)
        self._conn.execute("TRUNCATE messages, conversations CASCADE")
        self._conn.commit()
        yield
        self._conn.close()

    def make_repository(self) -> ConversationRepository:
        return PostgresConversationRepository(self._conn)
```

### Critical: Connection Teardown

Always close the connection in fixture teardown using a yield fixture. Without this, the next test's TRUNCATE will block waiting for a lock held by the previous test's unclosed connection, causing tests to hang indefinitely.

The pattern is: connect, setup, `yield`, `self._conn.close()`. The return type is `Generator[None]`.

### Never Skip Tests

When the database is unavailable, tests must fail loudly — not skip silently. A `KeyError` from `os.environ["TEST_DATABASE_URL"]` or a connection error from psycopg is the signal to set up the database. Never use `pytest.skip()` to hide missing infrastructure.

## pytest Markers

Register markers in `pyproject.toml`:

```toml
[tool.pytest.ini_options]
markers = [
    "postgres: requires PostgreSQL",
    "e2e: end-to-end tests requiring infrastructure",
]
```

## Dependencies

Add to `requirements.txt`:
- `psycopg[binary]` — PostgreSQL adapter
- `python-dotenv` — .env file loading
