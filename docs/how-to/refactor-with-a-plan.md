# Refactor with a written plan

Use this when you want a larger clean-up of existing code, with the work planned up front
and reviewed one commit at a time. For the quick refactor step of a TDD cycle, just ask
Claude to refactor: no plan is needed.

## Before you start

The project's venv needs `pytest`, `ruff`, `pyright` and `coverage`. `radon` and `mutmut`
help with diagnosis but are optional.

## Steps

1. **Ask for a diagnosis.** For example: "Use /refactoring to plan a clean-up of
   `src/myapp/parser.py`." Claude reads the code, runs the tools and writes `REFACTOR.md`:
   one row per refactoring, with file paths, line ranges and the technique to use. It
   lists anything that behaves incorrectly under **Known Bugs**, then stops.
2. **Review `REFACTOR.md`.** Remove or reorder rows. Decide how each known bug should be
   fixed.
3. **Fix the known bugs first**, each with a failing test. Refactoring starts only when the
   tests are green and there are no known bugs.
4. **Pin the behaviour.** Claude checks coverage and adds characterization tests wherever
   the code the plan touches isn't asserted. Commit the tests.
5. **Record the baseline.** Claude runs `gate.py baseline`, commits `REFACTOR-baseline.json`
   and tags the commit `refactor-baseline`.
6. **Apply one row at a time.** Claude makes one row's change, runs `gate.py check`, and
   stops to show you the diff. Review it, then say "next row".

## Running it unattended

Once `REFACTOR.md` has been reviewed and committed, the bugs are fixed and the baseline is
tagged, Claude can work through the rows with nobody present. It commits each row that
passes the gate as `Refactor #<row>: ...`, and writes anything it can't do to
`BLOCKED.md`. Afterwards, review one commit per row.

See [The refactoring gate](../reference/refactoring-gate.md) for exactly what the gate
checks.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
