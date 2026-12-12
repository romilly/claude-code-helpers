# The refactoring gate

`resources/skills/refactoring/scripts/gate.py` decides whether a refactoring step may be
committed. Run it from the project root, inside the project's venv.

## Commands

| Command | When | What it does |
| --- | --- | --- |
| `python <skill>/scripts/gate.py baseline` | Once, on a clean, green tree | Writes `REFACTOR-baseline.json`: the passing test count and the ruff and pyright issues accepted for now |
| `python <skill>/scripts/gate.py check` | After every refactoring step | Compares the working tree with the baseline |

`<skill>` is the refactoring skill's folder, for example `~/.claude/skills/refactoring`.
After `baseline`, commit `REFACTOR-baseline.json` and tag the commit `refactor-baseline`.

## What `check` requires

- Nothing under `tests/`, and not the baseline file itself, differs from the commit tagged
  `refactor-baseline`, even if the change has been committed since.
- pytest passes, and no fewer tests pass than in the baseline.
- ruff and pyright report nothing that isn't already in the baseline.

Issues are compared by file, rule and message, ignoring line numbers, so code that only
moves doesn't count as new.

## Exit status

`0` if the step passes, `1` if it fails.

## From Python

The functions can be imported or pasted into a notebook: call `record_baseline()` or
`check()` directly.

## Needs

`git`, and `pytest`, `ruff` and `pyright` in the project's venv.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
