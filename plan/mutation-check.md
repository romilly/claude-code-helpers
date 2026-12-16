# Mutation check for the TDD pipeline

## Context

The `tdd-pipeline` skill checks that each test fails first. It doesn't check that the
cycle's tests actually pin the new production code. A mutation tester already exists in
romilly/opencode-tests (`quality.py`, on `main` at GitHub): it mutates the syntax tree
one change at a time and reports mutants the tests miss. But it mutates the whole of
`src/` and depends on radon. The pipeline needs a small, stdlib-only version that only
mutates **the lines the last commit changed**. The conductor runs it after each green
commit, and survivors go into `REVIEW.md` as findings for the refactor step (agreed:
report them, don't block).

## Approach

- **One script**, `resources/skills/tdd-pipeline/scripts/mutate.py`, stdlib only,
  following the pattern of `resources/skills/refactoring/scripts/gate.py`
  (module docstring with usage; functions importable; `main()` sets the exit status).
  No ports or adapters, and no import-linter contract (agreed).
- **Port from `quality.py`:** `_Mutator` (with its `_COMPARE`, `_BINARY` and `_BOOL`
  tables), `_mutants_with_lines`, `_changed_lines`, `_run` (pytest with
  `PYTHONDONTWRITEBYTECODE`, timeout counts as killed), the copy into a temp dir with
  ignore patterns, and the `surviving_mutants` report format. Code is copied only as
  each test demands it, with full annotations for strict pyright. Credit
  romilly/opencode-tests in the docstring.
- **New:** the changed lines come from `git diff -U0 <base> HEAD -- src/`, parsed from
  the `@@ ... +start,count @@` hunk headers (default base `HEAD~1`). A mutation site
  counts only if its node's line is one of those lines.
- **Usage:** `python <skill>/scripts/mutate.py [--timeout SECONDS]`, run from the
  project root inside its venv. It prints one line per survivor,
  `src/demo/calc.py:4: if score > 90:  ->  if score <= 90:`. Exit status: 0 if none
  survive, 1 if some do, 2 if the tests fail before any mutation.
- **Safety (agreed 2026-12-16):** mutants are deliberately wrong programs nobody has
  reviewed, and the temp copy protects only `src/`, not the home directory, databases
  or the network. So:
  - **Opt-in per feature.** The conductor runs `mutate.py` only when the feature's
    plan turns it on (`Mutation check: on`). Otherwise it skips the step and notes
    the skip in REVIEW.md. This is skill-doc work, not script work.
  - **Sandbox recommended, not enforced.** The skill says to run it only in a sandbox
    (a container or devcontainer, or Claude Code's sandboxed Bash) when the code touches
    files outside temp dirs, databases, the network or child processes. The script
    doesn't try to detect a sandbox: there is no reliable way to, and a check would
    give false confidence.
  - **In the script:** each pytest run starts in its own process group, and on
    timeout the whole group is killed, so servers or browsers the tests started don't
    outlive the run. Each run gets `MUTATION_TESTING=1` in its environment, so a
    project's `conftest.py` can refuse to touch real resources.
- **Tests:** `tests/test_mutate.py`, loading the script by path with `importlib`, as
  `tests/test_gate.py` does (reuse its `git`, `commit_all`, `write` helpers and the
  `project` fixture shape: temp dir, `src/demo`, `tests/`, git init).

## Use case

- **Actor:** the pipeline conductor. **Goal:** know which new lines the cycle's tests
  don't pin.
- **Main scenario:** after the green commit, the conductor runs `mutate.py` at the
  project root. The script finds the `src/` lines that HEAD changed, makes every
  single-change mutant on them, and runs the tests against each mutant in a temp copy.
  It lists the survivors, and the conductor adds them to `REVIEW.md` under
  "Surviving mutants".
- **Extensions:** no `src/` lines changed → nothing to mutate, exit 0. The tests fail
  before any mutation → message, exit 2. A mutant makes the tests hang → the timeout
  counts it as killed.

## Seams

1. **`mutants(source, lines)`**, a pure function giving `(line, mutant source)`
   pairs. Fast tests of what gets mutated and how. Misses git, the copy and pytest.
2. **The script run on a small temp git project** (like `test_gate.py`). Catches the
   diff parsing, the temp copy, the pytest runs, the report and the exit status.
   Slower: each mutant is a pytest run.

## Test list

- [x] [TEST] Commit that changes no source has nothing to mutate and passes (seam 2: walking skeleton)
- [x] [TEST] Source with no mutation sites has no mutants
- [x] [TEST] Comparison on changed line is flipped (`<` to `>=` and so on)
- [x] [TEST] Each comparison operator is flipped to its opposite (parametrized; passes on arrival; prove by temporarily mapping `Gt` to `Lt` in the table)

  Proof run by the conductor after committing c2fde37: with `Gt` mapped to `Lt`, only `[>-<=]` failed; table restored, 36 passed.

- [x] [TEST] Comparison on unchanged line is left alone
- [x] [TEST] Comparison spanning a changed line is mutated (match the node's line span, `lineno`..`end_lineno`, against the changed lines)
- [x] [TEST] Each mutation site gives its own mutant (two comparisons, two mutants, one change each)
- [x] [TEST] Chained comparison (`a < b < c`) gives one mutant per operator, each with one flip
- [x] [TEST] Arithmetic operators are swapped (`+`/`-`, `*`/`/`, `//` to `*`)
- [x] [TEST] Remaining arithmetic operators are swapped too (`%` to `/`, `**` to `*`, `<<`/`>>`, `&`/`|`, `^` to `&`; only `@` is left alone)
- [x] [TEST] Matrix multiplication is left alone (`@` gives no mutant and no error; passes on arrival; prove by temporarily deleting the operator guard in visit_BinOp)

  Proof run by the conductor after committing 8086e12: with the guard removed, only this test failed (KeyError: MatMult); guard restored, 29 passed.

- [x] [TEST] Augmented assignments are swapped (`+=` to `-=` and so on, using the same table)
- [x] [TEST] Arithmetic on unchanged line is left alone (passes on arrival; prove by temporarily skipping the line check for BinOp)

  Proof run by the conductor after committing 39002ee: with the line check skipped for BinOp and AugAssign, only this test failed; restored, 34 passed.

- [x] [TEST] Nested arithmetic (`a += b * c`) gives one mutant per operator, one for `+=` and one for `*` (passes on arrival; prove by temporarily not visiting a BinOp's children)

  Proof run by the conductor after committing 7e71da3: the `*` is a child of the AugAssign, so the break was `visit_AugAssign` returning without visiting children; only this test failed; restored, 35 passed.

- [x] [TEST] Arithmetic inside a comparison gives a mutant for each operator (`a + b * c < d`: three mutants, for `<`, `+` and `*`; passes on arrival; prove by dropping `generic_visit` from `visit_BinOp`, then from `visit_Compare`)

  Proof run by the conductor after committing 23a7220: dropping `generic_visit` from `visit_BinOp` failed only this test; so did dropping it from `visit_Compare`; restored, 36 passed.

- [x] [TEST] `and` and `or` are swapped
- [x] [TEST] Nested boolean operators (`a and (b or c)`) give one mutant per operator (passes on arrival; prove by dropping `generic_visit` from `visit_BoolOp`)

  Proof run by the conductor after committing bcb5a06: with `visit_BoolOp` returning the node without `generic_visit`, only this test failed; restored, 39 passed.

- [x] [TEST] `not` is dropped
- [x] [TEST] Other unary operators (`-a`, `+a`, `~a`) are left alone (passes on arrival; prove by deleting the `isinstance` guard in `visit_UnaryOp`)

  Proof run by the conductor after committing f61da85: with the `Not` check removed from `visit_UnaryOp`, only this test failed (all three operators); restored, 43 passed.

- [x] [TEST] `not` around a comparison (`not a < b`) gives two mutants, one dropping the `not` and one flipping the comparison (passes on arrival; prove by dropping `generic_visit` from `visit_UnaryOp`)

  Proof run by the conductor after committing 1971abb: with `generic_visit` removed from `visit_UnaryOp`, only this test failed; restored, 44 passed.

- [x] [TEST] Numbers are incremented
- [x] [TEST] Booleans are flipped, not incremented
- [x] [TEST] Floats are incremented too
- [x] [TEST] Float too large to change when incremented gives no mutant (`1e16`: `1e16 + 1 == 1e16`, so the mutant would equal the original and show as a false survivor)
- [ ] [TEST] Mutant the tests miss is listed with file, line, old and new text, and fails the run; the old text is the original line, comment and formatting kept; a node spanning several lines is reported at its first line (seam 2)
- [ ] [TEST] Mutant the tests catch is not listed (seam 2)
- [ ] [TEST] Only lines the last commit changed are mutated (an older, weakly tested line isn't reported) (seam 2)
- [ ] [TEST] Changes outside src/ are not mutated (seam 2)
- [ ] [TEST] Source files are left as committed after a run (seam 2)
- [ ] [TEST] Failing tests before mutation stop the run with a message (exit 2) (seam 2)
- [ ] [TEST] Repository with a single commit (no parent) has nothing to compare against, and says so (exit 0) (seam 2)
- [ ] [TEST] Mutant that makes the tests hang counts as killed (`--timeout`) (seam 2)
- [ ] [TEST] Child process the tests start is gone after a hanging mutant is killed (the timeout kills the whole process group) (seam 2)
- [ ] [TEST] Tests run against a mutant see `MUTATION_TESTING=1` in their environment (seam 2)

ZOMBIES: Zero = 1, 2; One = 3; Many = 5; Boundaries = 4, 13, 14; Interface = 11 (report
format, exit codes); Exceptions = 16, 17; Simple throughout. A source file deleted by
the commit adds no lines to the diff, so it needs no test of its own. The two safety
tests (process group, `MUTATION_TESTING`) are further Exceptions.

## After the tests (docs, no TDD cycle)

- [ ] `tdd-pipeline` SKILL.md: the mutation step after each green commit, run only when
  the plan says `Mutation check: on`; otherwise skipped and noted in REVIEW.md.
  Survivors go into REVIEW.md under "Surviving mutants".
- [ ] `tdd-pipeline` SKILL.md: a safety section. Mutants are unreviewed wrong programs;
  the temp copy protects only `src/`. Run only in a sandbox when the code touches
  outside files, databases, the network or child processes. Use `MUTATION_TESTING=1`
  in `conftest.py` to guard real resources.
- [ ] `docs/`: the same, following the `project-docs` skill.

## The checks (this repo)

- `venv/bin/python -m pytest`
- `venv/bin/python -m pyright` (finds the venv from `pyproject.toml`)
- `venv/bin/python -m ruff check`
- No import-linter contract (agreed: single stdlib script, no package).

## Reference

The code being ported is `quality.py` on `main` in romilly/opencode-tests. Read it with
`git -C /home/romilly/git/active/opencode-tests show origin/main:quality.py`.
Port only what the current test needs.
