# Skills

Each skill is a folder in `resources/skills/` with a `SKILL.md`. Claude Code loads a skill
when you type its name as a slash command, or when your request matches its description.

| Skill | Use it when | Needs in the project |
| --- | --- | --- |
| `/hexagonal` | Planning a project, adding a port or adapter, or starting a feature end to end with a walking skeleton | — |
| `/builders` | Test setup is verbose, deeply nested or repeated across many tests | — |
| `/matchers` | Several tests check the same object's properties, or assertions give unhelpful failure messages | `PyHamcrest` |
| `/logging` | Adding logging through a port and adapter, with a fake logger for tests | — |
| `/sqlite-repository` | Adding SQLite storage behind a repository port | — |
| `/postgres-repository` | Adding PostgreSQL storage behind a repository port, with contract tests, `.env` connection URLs and full-text search | `psycopg[binary]`, `python-dotenv`, a PostgreSQL server |
| `/fastapi-app` | Building a FastAPI web app with an app factory, Jinja2, htmx, Bootstrap and Playwright end-to-end tests | `fastapi`, `uvicorn`, `jinja2`; for tests `httpx`, `playwright`, `pytest-playwright` |
| `/playwright` | Writing or fixing Playwright tests in Python | `playwright`, `pytest-playwright` |
| `/refactoring` | Refactoring after a green test, or a planned clean-up with a written plan and a quality gate | `pytest`, `ruff`, `pyright`, `coverage`; optionally `radon`, `mutmut` |
| `/five-whys` | Finding the root cause of a defect after it has been fixed | — |
| `/tdd-pipeline` | Building a planned feature as TDD cycles run by subagents (experimental) | the [agents](agents.md); `pytest`, `pyright`, `ruff`, `import-linter` |
| `/rdd` | Responsibility-driven design: deciding which objects know, do and decide what, with CRC cards, role stereotypes and a chosen control style, before writing the test list | Python 3.12+ for the collaboration tracer |
| `/arch-sync` | Reading back the architecture the code has, recording drift from the intended one in `.arch/`, and ranking what to fix next (experimental) | Python 3.10+ for the import graph; optionally `import-linter` |
| `/project-docs` | Writing, restructuring or auditing a project's README and documentation | — |

Every Python project these skills are used in also needs what the
[global CLAUDE.md](global-claude-md.md) expects: `pytest`, `coverage`, `pyright` and
`PyHamcrest`.

## Supporting files

The `rdd` skill has:

- `references/rdd-vocabulary.md`: the terms, role stereotypes and control styles.
- `assets/crc-template.md`: the format of a card file.
- `scripts/trace_collaborations.py`: records which classes call which while the tests
  run, and compares that with the cards.

The `arch-sync` skill has:

- `scripts/import_graph.py`: prints a Mermaid diagram of which components import which,
  and the third-party packages each one imports.

The `refactoring` skill has more files than its `SKILL.md`:

- `references/techniques.md`: the numbered catalogue of transformations.
- `references/smells.md`: smells to look for, each mapped to a technique.
- `assets/REFACTOR-template.md`: the format of `REFACTOR.md`.
- `assets/pyproject-snippet.toml`: ruff and coverage settings for refactoring work.
- `scripts/gate.py`: the [quality gate](refactoring-gate.md).

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
