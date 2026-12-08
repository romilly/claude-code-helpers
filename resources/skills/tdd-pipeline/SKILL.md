---
name: tdd-pipeline
description: Run a TDD feature as a pipeline of subagents (test writer, implementer, reviewer, refactorer), one cycle per behaviour, handing off through files in .pipeline/. Use when the user asks to run the pipeline, or to build a planned feature with the TDD agents.
---

# TDD Pipeline

> **Experimental and unevaluated.** This skill and the agents in `resources/agents/`
> live on the `experimental/tdd-pipeline` branch until they have been compared with a
> single session on the same tasks.

The conductor is the main session, so it runs on the session's model (Opus 5.5 by
default; check with `/model`). The subagents' models are set in their own files.

You are the conductor. Subagents can't hand work to each other, so you start each stage
in turn, check its result, and pass the next stage the paths it needs. Subagents get
file paths and one or two sentences, never a summary of earlier work: the files are the
handoff.

## Files

All pipeline files live in `.pipeline/` at the project root. Make sure `.gitignore`
contains `.pipeline/` before you start.

- `.pipeline/PLAN.md`: the use case and a checklist of behaviours, one per TDD cycle,
  in order. The walking skeleton comes first in a new project.
- `.pipeline/red.patch`: the test written in the current cycle, as staged.
- `.pipeline/REVIEW.md`: the reviewer's findings for the current cycle.
- `.pipeline/BLOCKED.md`: written by any stage that can't go on.

## Before the first cycle (with the user)

1. Read the `hexagonal` skill. Agree the use case and the behaviours with the user,
   in plan mode, and write `.pipeline/PLAN.md` as a checklist (`- [ ] ...`).
2. Don't start until the user has approved the plan.

## Each cycle

Take the first unchecked behaviour in `PLAN.md`. Stop the pipeline whenever
`.pipeline/BLOCKED.md` exists, and show it to the user.

1. **Red.** Start `tdd-test-writer` with the behaviour's text and the path to
   `PLAN.md`. Afterwards, check that the test is staged and fails:
   `git diff --cached --name-only` lists only files under `tests/`, and
   `venv/bin/python -m pytest` fails on the new test for the reason expected.
   Save the staged test: `git diff --cached -- tests/ > .pipeline/red.patch`.
2. **Green.** Start `tdd-implementer` with the test file's path. Afterwards check:
   - `git diff HEAD -- tests/ | cmp -s - .pipeline/red.patch` (the test is unchanged);
   - `venv/bin/python -m pytest` passes;
   - `venv/bin/python -m pyright src/` and `venv/bin/python -m ruff check` report nothing new.
   If any check fails, start `tdd-implementer` once more with the failing output.
   If it fails again, write `.pipeline/BLOCKED.md` and stop.
3. **Commit** the test and the implementation together, with a message naming the
   behaviour. Tick the behaviour in `PLAN.md`.
4. **Review.** Start `hex-reviewer` with the commit hash and the output of
   `git show --stat HEAD`. Write its findings to `.pipeline/REVIEW.md`.
5. **Refactor (with the user).** Show the user `REVIEW.md` and any refactoring of the
   test or code you would suggest yourself. If the user chooses changes, start
   `tdd-refactorer` with `REVIEW.md` and the user's choices, then run the checks in
   step 2 (except the patch comparison when the user chose a test refactoring) and
   commit with a `Refactor:` message. If the user chooses none, go on.
6. Go to the next behaviour.

## Stopping

Stop after the last behaviour, or whenever the user says so. Report the commits made,
anything in `BLOCKED.md`, and the usage figures from `/usage` if the user asks for them.
