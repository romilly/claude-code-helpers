# The global CLAUDE.md

`resources/CLAUDE.md` is linked to `~/.claude/CLAUDE.md`, so Claude Code reads it at the
start of every session, in every project. This page summarises its sections; the file
itself is the authority.

| Section | What it sets |
| --- | --- |
| Working Together | Be direct; push back on wrong or overcomplicated approaches; ask rather than guess; say "I don't know" |
| Project Conventions | Each project has a `venv/`, activated by a startup hook; read `requirements.txt` |
| General Preferences | Simple, readable code; follow existing patterns; never drop tables that hold real data; put one-off scripts in `src/<project>/helpers/` for review before running |
| Development Approach | Strict TDD: red, green, refactor (discussed with you), commit, repeat. No bug fix or feature without a failing test first |
| TDD Cycle Tracking | Track each cycle's four steps with the to-do tool |
| Bug Fix Process | Reproduce, failing end-to-end test, failing unit test, fix, verify, refactor, commit |
| TDD Guidelines | Test behaviour, not implementation; one logical change per commit; test naming |
| What to Test (and What Not To) | Test domain rules, edge cases, contracts and state changes. Don't test dataclasses, language features, private methods, types pyright already checks, or "smoke tests" |
| Type Annotations | Full annotations and return types; pyright strict; `other: object` in `__eq__` |
| Planning | Read any skill a task involves before writing a plan |
| Architecture | Use `/hexagonal` when planning or architecting; respect `.arch/decisions.md` and `.arch/drift.md` if the project has them |
| Project Commands | Installing with `uv pip`, running pytest and coverage |
| Testing Structure | Tests in `tests/`, test data in `tests/data/`, output in `tests/output/` |
| Key Dependencies | pytest, coverage, pyright, PyHamcrest |
| Static Analysis | Run `pyright src/` before committing; fix errors, don't ignore them |
| Testing Style | PyHamcrest matchers; custom matchers in `tests/matchers.py` (see `/matchers`) |

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
