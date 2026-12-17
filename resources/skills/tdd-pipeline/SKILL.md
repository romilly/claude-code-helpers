---
name: tdd-pipeline
description: Run a TDD feature as a pipeline of subagents (test writer, implementer, two reviewers, refactorer), one cycle per planned test, handing off through a tracked plan and scratch files in .pipeline/. Use when the user asks to run the pipeline, or to build a planned feature with the TDD agents.
---

# TDD Pipeline

> **Experimental.** This skill and the agents in `resources/agents/` have been used on a
> real project with good results, but haven't yet been compared formally with a single
> session on the same tasks.

The conductor is the main session, so it runs on the session's model (Opus 5.5 by
default; check with `/model`). The subagents' models are set in their own files.

The test list, ZOMBIES check, predicted failures and the simplify step are adapted
from Jon Reid's TDD skill (github.com/jonreid/TDDSkill), which builds on Kent Beck's
Canon TDD and James Grenning's ZOMBIES. Agreeing seams first, the tautological-test
check and the separate spec reviewer come from Matt Pocock's skills
(github.com/mattpocock/skills).

You are the conductor. Subagents can't hand work to each other, so you start each stage
in turn, check its result, and pass the next stage the paths it needs. Subagents get
file paths and one or two sentences, never a summary of earlier work: the files are the
handoff.

## Files

**The plan** is a tracked file, `plan/<feature>.md` at the project root (in this skill,
"the plan"). It holds the use case, the agreed seams, the ordered test list and the
user's decisions, so it is committed: when the user approves it, and with every cycle
that ticks a test or changes it. Pass its path to every subagent that reads it.

**The glossary** is a tracked file too, `design/glossary.md`: the business terms agreed
with the user, shared by every feature. The subagents know its path and take their names
from it. Only you change its entries, with the user's agreement, except that
`tdd-refactorer` updates it as part of a rename the user chose.

**The handoff files** are scratch data for one cycle. They live in `.pipeline/` at the
project root, which must be in `.gitignore`; check that before you start. Never put the
plan there.

- `.pipeline/prediction.md`: the test writer's predicted failure for the current test.
- `.pipeline/red.patch`: the test written in the current cycle, as staged.
- `.pipeline/REVIEW.md`: both reviewers' findings for the current cycle.
- `.pipeline/BLOCKED.md`: written by any stage that can't go on.

## Before the first cycle (with the user)

1. Read the `hexagonal` skill, and the project's glossary if it has one. Agree the use
   case with the user, in plan mode.
   **Agree the terms** at the same time: list the business terms the use case needs
   that `design/glossary.md` lacks, and agree a definition of each with the user. If
   there is no glossary yet, start one from
   `~/.claude/skills/rdd/assets/glossary-template.md`, with only the terms this use
   case needs.
2. **Agree the seams.** List the ports (and, for the walking skeleton, the end-to-end
   entry point) that tests will exercise, each with one line on what testing there
   catches and what it misses. No test is planned at a seam the user hasn't agreed.
   If it isn't obvious which objects should know, do or decide what, design them
   with the `rdd` skill first, and record each control centre's style in
   the plan.
3. **Write the test list** in the plan, one line per test, as `- [ ] [TEST] ...`.
   Name tests in the glossary's terms, describing behaviour, without articles:
   `Empty cart totals zero`, not `calculate_total returns 0 when the list is empty`.
4. **Check completeness with ZOMBIES.** For each letter, name the test that covers it
   or add one:
   - **Z**ero: the initial or empty state.
   - **O**ne: the first item or first transition.
   - **M**any: several items, more complex cases.
   - **B**oundaries: transitions in both directions (empty to not-empty and back).
   - **I**nterface: what the tests reveal the port needs; don't design it up front.
   - **E**xceptions: error cases last, and that the object still works afterwards.
     Besides the errors you can predict, plan for the ones you can't. An unexpected
     exception must never stop a run with nothing in the log. Tell two kinds apart:
     - **A failure that affects one item** (one file, record or request): a
       **catch-all** around each item logs as much as it can (which item, the
       exception's type and message, the traceback) and carries on with the next.
     - **A disaster** that dooms every later item (database gone, disk full): it must
       end the run, not fail every remaining item one by one. Declare a disaster type
       in the ports (e.g. `RunAborted`), have adapters translate infrastructure
       failures into it, and have per-item catch-alls re-raise it. As a safety net
       for disasters nobody classified, stop after a set number of items fail in a
       row (a named constant), saying so in the log.
     Every entry point (script `main`, request handler) catches whatever is left, logs
     it with its traceback and exits non-zero. Catch `Exception`, never
     `BaseException`, so Ctrl-C still works. Put the per-item loop in the application
     service, behind ports, so a fake can raise there: test catch-alls with fakes
     only, never with real inputs engineered to fail in ways you don't expect.
   - **S**imple: simple scenarios, simple solutions, throughout.
5. **Order the list so every test fails first.** Walk it top to bottom asking: "Given
   only the minimal code to pass the tests above, will this test fail?" If not, move
   it before the tests that would make it pass, or drop it if it adds no behaviour.
   Start with the simplest case that forces new code; each later test should force
   one small generalisation. Put a negative case before its positive pair.
6. **Architecture gate.** If the project has no import-linter contract, propose one in
   `pyproject.toml` (and `import-linter` in `requirements-test.txt`):

   ```toml
   [tool.importlinter]
   root_package = "<package>"

   [[tool.importlinter.contracts]]
   name = "Domain and ports don't depend on adapters"
   type = "forbidden"
   source_modules = ["<package>.domain", "<package>.ports"]
   forbidden_modules = ["<package>.adapters"]
   ```

   Add any frameworks the domain must not import (e.g. `fastapi`, `sqlalchemy`) to
   `forbidden_modules`. Commit the contract with the user's approval.
7. Don't start until the user has approved the terms, the seams, the list and the
   contract. Then commit the plan and the glossary.

## The checks

"Run the checks" means all of these, through the venv:

- `venv/bin/python -m pytest`
- `venv/bin/python -m pyright src/`
- `venv/bin/python -m ruff check`
- `venv/bin/lint-imports` (prefix `PYTHONPATH=src` if the package isn't installed in
  the venv)

## Each cycle

Take the first unchecked test in the plan. Stop the pipeline whenever
`.pipeline/BLOCKED.md` exists, and show it to the user.

1. **Red.** Start `tdd-test-writer` with the test's line and the path to the plan.
   Afterwards check:
   - `git diff --cached --name-only` lists only files under `tests/`;
   - `venv/bin/python -m pytest` fails on the new test, in the way
     `.pipeline/prediction.md` predicted.
   If the test passes on its first run (**accidental green**) or fails some other way
   (**unexpected red**), stop and show the user the test, the prediction and the
   output: it usually means a planning mistake. Otherwise save the staged test:
   `git diff --cached -- tests/ > .pipeline/red.patch`.
2. **Green.** Start `tdd-implementer` with the test file's path. Afterwards check
   `git diff HEAD -- tests/ | cmp -s - .pipeline/red.patch` (the test is unchanged),
   then run the checks. If any fails, start `tdd-implementer` once more with the
   failing output. If it fails again, write `.pipeline/BLOCKED.md` and stop.
3. **Tick the test in the plan, then commit** the test, the implementation and the
   plan together, with a message naming the test.
4. **Review.** Start `hex-reviewer` and `spec-reviewer` together, in parallel. Give both
   the commit hash, the output of `git show --stat HEAD`, the path to the plan, and
   the production diff itself (neither reviewer has a shell, so neither can run
   `git show`); give `spec-reviewer` the test's line from the plan as well. Don't
   point the reviewers at other skills: their own definitions say what to check.
   Write both sets of findings to `.pipeline/REVIEW.md`, under separate headings.
5. **Refactor (with the user).** First read the code and tests this cycle changed
   against the `refactoring` skill's `references/smells.md`, and add each smell you
   find, with its technique, to `REVIEW.md` as a suggestion of your own. The reviewers
   don't do this: hex-reviewer checks architecture and test value, spec-reviewer
   checks scope. Then show the user `REVIEW.md`. If the user chooses changes, start
   `tdd-refactorer` with `REVIEW.md` and the user's choices, then run the checks (and
   the patch comparison in step 2 unless the user chose a test refactoring or a rename that the tests use) and commit
   with a `Refactor:` message. If the user chooses none, go on. If `spec-reviewer`
   proposed glossary terms, agree each definition with the user, add it to the glossary
   and commit it. A rename that changes a term changes the glossary in the same commit.
6. **New behaviour found** at any stage (by an agent, a reviewer or the user) goes into
   the plan as a new `[TEST]` line, placed by the ordering rule in step 5 of the
   planning, and the user confirms it before the next cycle. Code new behaviour only
   through Red.
7. Go to the next test.

## Stopping

Stop after the last test, or whenever the user says so. Before finishing, ask
`spec-reviewer` to check the whole feature against the plan for behaviour with no test
and faked values no test has forced to be general. Report the commits made, anything in
`BLOCKED.md`, and the usage figures from `/usage` if the user asks for them.
