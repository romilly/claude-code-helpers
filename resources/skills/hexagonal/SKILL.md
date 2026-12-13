---
name: hexagonal
description: Hexagonal architecture (ports and adapters) and walking skeleton guide for Python projects. Use when planning or architecting a project, adding a port or adapter, or starting a new feature end to end.
---

# Hexagonal Architecture and Walking Skeleton

Hexagonal architecture, the walking skeleton and the use case format come from Alistair Cockburn; the process follows *Growing Object-Oriented Software, Guided by Tests* by Steve Freeman and Nat Pryce.

## Architecture Principles

Use hexagonal (ports and adapters) architecture:

- **Domain logic**: Completely independent of I/O, persistence, external systems
- **Ports**: Abstract interfaces (Python ABCs) defining boundaries
- **Adapters**: Implement ports for specific technologies
- Dependencies flow inward: adapters depend on ports, never reverse

Structure:
```
src/project_name/
├── domain/           # Pure business logic, no I/O
├── ports/            # Abstract interfaces (ABCs)
└── adapters/         # Real implementations only

tests/
└── adapters/         # Fake implementations for testing
```

## Walking Skeleton

1. Define the use case (Cockburn style: system, actor, goal, main scenario, extensions)
   - If it isn't obvious which objects should know, do or decide what, design them
     with `/crc-cards` before writing tests
2. Build minimal end-to-end with fake adapters returning hardcoded results
3. Verify with end-to-end tests in clean environment
4. Iterate with TDD, replacing fakes incrementally

The skeleton proves the architecture works before investing in real functionality.

## Testing: Fake Adapters, Not Monkeypatching

**Never monkeypatch** (pyfakefs, unittest.mock.patch for dependencies):
- Creates invisible dependencies
- Tests can pass without verifying anything meaningful
- "Action at a distance" — setup disconnected from calls

**Use explicit dependency injection:**
- Ports as ABCs with explicit signatures
- Fake adapters implementing the port interface
- Constructor injection so dependencies are visible
- Contract tests verifying real adapters satisfy ports

Fake adapters must be fully functional, just using in-memory storage. Fakes are test infrastructure — do NOT write tests for fakes. Contract tests exist to verify *real* adapters (e.g. Postgres, filesystem) correctly implement the port interface.
