# Run the TDD pipeline

Use this to build a planned feature as a series of TDD cycles, each run by subagents, while
you make the decisions. The pipeline is experimental: see
[How the TDD pipeline is designed](../explanation/tdd-pipeline-design.md).

![The pipeline stages](../images/tdd-pipeline.svg)

## Before you start

- Link the agents into `~/.claude/agents` (see [Installation](../installation.md)). Check
  that `/agents` lists `tdd-test-writer`, `tdd-implementer`, `hex-reviewer`,
  `spec-reviewer`, `tdd-refactorer` and `arch-reviewer`.
- The project's venv needs `pytest`, `pyright`, `ruff` and `import-linter`.
- Commit or stash any work in progress.

## Steps

1. **Start it.** Describe the feature and ask Claude to run the pipeline, for example:
   "Use /tdd-pipeline to add discount codes to the checkout."
2. **Agree the plan.** In plan mode, Claude agrees with you:
   - the use case;
   - the seams: the ports and entry points the tests may use;
   - the test list, checked against ZOMBIES and ordered so that every test fails first;
   - an import-linter contract that stops the domain importing adapters.

   It writes these to `.pipeline/PLAN.md` and won't start until you approve them.
3. **Let the cycles run.** For each test, a subagent writes the failing test, another makes
   it pass, and Claude commits. Two reviewers then check the commit in parallel.
4. **Choose the refactorings.** After each cycle Claude shows you `.pipeline/REVIEW.md`.
   Choose any changes you want, or none. A subagent applies them and Claude commits them
   as `Refactor: ...`.
5. **Confirm new tests.** If anyone finds new behaviour, Claude adds it to `PLAN.md` as a
   new test and asks you to confirm it before the next cycle.

## When it stops

- **Blocked:** Claude shows you `.pipeline/BLOCKED.md`. Fix the plan or the code, then ask
  it to carry on.
- **Accidental green or unexpected red:** the new test passed at once, or failed in a way
  nobody predicted. That usually means the plan needs changing.
- **Finished:** after the last test, `spec-reviewer` checks the whole feature against the
  plan, and `arch-reviewer` updates the project's architecture record in `.arch/` (see
  [Keep an architecture record](keep-an-architecture-record.md)). Claude shows you what
  changed, commits `.arch/` if you approve, and reports the commits it made.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
