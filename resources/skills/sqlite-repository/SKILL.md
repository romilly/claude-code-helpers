---
name: sqlite-repository
description: Guide for implementing SQLite persistence using ports and adapters. Use when adding SQLite storage to a project with hexagonal architecture.
---

# SQLite with Ports and Adapters

## Overview

Use SQLite as a persistence adapter behind a repository port. The domain and use cases never know about SQLite — they depend only on the abstract port.

## Structure

```
src/project_name/
├── domain.py                      # Dataclasses, pure logic
├── use_cases.py                   # Orchestration using ports
├── ports/
│   └── repository.py              # ABC defining storage contract
└── adapters/
    ├── fake_repository.py         # In-memory dict for testing
    └── sqlite_repository.py       # SQLite implementation
```

## The Port

Define the storage contract as an ABC. Keep it minimal — only the operations your use cases actually need.

```python
from abc import ABC, abstractmethod
from project_name.domain import Thing

class ThingRepository(ABC):
    @abstractmethod
    def save_all(self, things: list[Thing]) -> None: ...

    @abstractmethod
    def get_all(self) -> list[Thing]: ...
```

## The Fake Adapter

An in-memory implementation for testing. Must be fully functional, not a mock.

```python
class FakeThingRepository(ThingRepository):
    def __init__(self) -> None:
        self._things: dict[str, Thing] = {}

    def save_all(self, things: list[Thing]) -> None:
        for thing in things:
            self._things[thing.key] = thing

    def get_all(self) -> list[Thing]:
        return list(self._things.values())
```

## The SQLite Adapter

Key decisions:
- `CREATE TABLE IF NOT EXISTS` in the constructor — safe to call repeatedly, preserves existing data
- `INSERT OR REPLACE` for upsert semantics (keyed by primary key)
- Accept `db_path: str` so tests can pass `":memory:"` and production can pass a file path

```python
import sqlite3
from project_name.domain import Thing
from project_name.ports.repository import ThingRepository

class SqliteThingRepository(ThingRepository):
    def __init__(self, db_path: str) -> None:
        self._connection = sqlite3.connect(db_path)
        self._connection.execute(
            "CREATE TABLE IF NOT EXISTS things ("
            "  key TEXT PRIMARY KEY,"
            "  name TEXT NOT NULL"
            ")"
        )

    def save_all(self, things: list[Thing]) -> None:
        self._connection.executemany(
            "INSERT OR REPLACE INTO things (key, name) VALUES (?, ?)",
            [(t.key, t.name) for t in things],
        )
        self._connection.commit()

    def get_all(self) -> list[Thing]:
        cursor = self._connection.execute("SELECT key, name FROM things")
        return [Thing(key=row[0], name=row[1]) for row in cursor]
```

## Testing Strategy

### Unit tests (in-memory SQLite)

Pass `":memory:"` for fast, isolated tests. Each test creates its own repository instance.

```python
def test_saved_things_can_be_retrieved() -> None:
    repo = SqliteThingRepository(":memory:")
    repo.save_all([Thing(key="a", name="Alpha")])
    assert_that(repo.get_all(), contains_exactly(
        thing(key="a", name="Alpha"),
    ))
```

### Integration test (on-disk SQLite)

Verify data persists across separate connections using a temp file.

```python
def test_data_persists_across_connections() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_path = str(Path(tmp) / "things.db")
        repo = SqliteThingRepository(db_path)
        repo.save_all([Thing(key="a", name="Alpha")])

        repo2 = SqliteThingRepository(db_path)
        assert_that(repo2.get_all(), contains_exactly(
            thing(key="a", name="Alpha"),
        ))
```

### E2E test (walking skeleton with fakes)

Prove the architecture wiring works before adding real adapters.

```python
def test_things_are_stored_and_retrievable() -> None:
    source = FakeSource([Thing(key="a", name="Alpha")])
    repo = FakeThingRepository()

    save_things(source, repo)

    assert_that(repo.get_all(), contains_exactly(
        thing(key="a", name="Alpha"),
    ))
```

## Rules

- Never import SQLite (or any adapter) from domain or use case code
- Use dependency injection — pass the repository to use cases, don't construct it inside them
- Use fake adapters for testing, not mocks or monkeypatching
- Use custom PyHamcrest matchers for readable assertions on domain objects
- Use test data builders for constructing domain objects in tests

## Related Skills

These skills are available across all projects and complement this approach:

- `/hexagonal` — Hexagonal architecture principles, walking skeleton process, and fake-adapter testing strategy
- `/builders` — Test data builder pattern for constructing domain objects with sensible defaults
- `/matchers` — Custom PyHamcrest matcher pattern for expressive, readable test assertions
