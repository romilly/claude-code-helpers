# Agents

The agents in `resources/agents/` are subagents used by the
[TDD pipeline](../how-to/run-the-tdd-pipeline.md). The conductor (the main session)
starts each one in turn. Each runs on the model named in its own file; the conductor runs on
the session's model.

| Agent | Stage | Model | Tools | Reads | Writes |
| --- | --- | --- | --- | --- | --- |
| `tdd-test-writer` | Red | Sonnet | Read, Grep, Glob, Write, Edit, Bash | the plan, one `[TEST]` line, existing tests and fakes | one failing test, staged; `prediction.md` |
| `tdd-implementer` | Green | Sonnet | Read, Grep, Glob, Write, Edit, Bash | the staged test | minimal production code, then simplified; never tests |
| `hex-reviewer` | Review | Sonnet | Read, Grep, Glob | the commit, the plan | findings on architecture and test value |
| `spec-reviewer` | Review | Sonnet | Read, Grep, Glob | the commit, its `[TEST]` line, the plan | findings on scope (no more and no less than the test asked) and on new code no test pins; names that don't use the glossary's terms |
| `tdd-refactorer` | Refactor | Sonnet | Read, Grep, Glob, Write, Edit, Bash | `REVIEW.md` and your choices | the chosen refactorings, keeping everything green |

The two reviewers run in parallel and have no shell, so the conductor gives them the diff.
Every agent except `hex-reviewer` also reads the project's glossary, if it has one.

## Pipeline files

The plan, `plan/<feature>.md`, is tracked in git: it holds the use case, the agreed seams, the
ordered test list and your decisions. The glossary, `design/glossary.md`, is tracked too, and
shared by every feature. The other files are scratch data for one cycle, in
`.pipeline/` at the project root, which should be in `.gitignore`.

| File | Contents |
| --- | --- |
| `design/glossary.md` | The business terms you have agreed, which the agents use in names (tracked) |
| `plan/<feature>.md` | The use case, the agreed seams, the ordered test list and your decisions (tracked) |
| `prediction.md` | How the test writer expects the current test to fail |
| `red.patch` | The current cycle's test, as staged, used to check the implementer didn't change it |
| `REVIEW.md` | Both reviewers' findings, and the conductor's own refactoring suggestions |
| `BLOCKED.md` | Written by any stage that can't go on; the pipeline stops when it exists |

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
