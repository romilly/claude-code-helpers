# Agents

The agents in `resources/agents/` are subagents used by the
[TDD pipeline](../how-to/run-the-tdd-pipeline.md). The conductor (the main session)
starts each one in turn. Each runs on the model named in its own file; the conductor runs on
the session's model.

| Agent | Stage | Model | Tools | Reads | Writes |
| --- | --- | --- | --- | --- | --- |
| `tdd-test-writer` | Red | Sonnet | Read, Grep, Glob, Write, Edit, Bash | `PLAN.md`, one `[TEST]` line, existing tests and fakes | one failing test, staged; `prediction.md` |
| `tdd-implementer` | Green | Sonnet | Read, Grep, Glob, Write, Edit, Bash | the staged test | minimal production code, then simplified; never tests |
| `hex-reviewer` | Review | Sonnet | Read, Grep, Glob | the commit, `PLAN.md` | findings on architecture and test value |
| `spec-reviewer` | Review | Sonnet | Read, Grep, Glob | the commit, its `[TEST]` line, `PLAN.md` | findings on scope: no more and no less than the test asked |
| `tdd-refactorer` | Refactor | Sonnet | Read, Grep, Glob, Write, Edit, Bash | `REVIEW.md` and your choices | the chosen refactorings, keeping everything green |
| `arch-reviewer` | After the last test | Sonnet | Read, Grep, Glob, Write, Edit, Bash | the whole project, the feature's commits, `PLAN.md`, `.arch/` | an updated `.arch/` record and a short report; never source code |

The two reviewers run in parallel and have no shell, so the conductor gives them the diff.

## Pipeline files

All in `.pipeline/` at the project root, which should be in `.gitignore`.

| File | Contents |
| --- | --- |
| `PLAN.md` | The use case, the agreed seams and the ordered test list |
| `prediction.md` | How the test writer expects the current test to fail |
| `red.patch` | The current cycle's test, as staged, used to check the implementer didn't change it |
| `REVIEW.md` | Both reviewers' findings, and the conductor's own refactoring suggestions |
| `BLOCKED.md` | Written by any stage that can't go on; the pipeline stops when it exists |

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
