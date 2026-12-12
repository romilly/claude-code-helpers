# How the refactoring skill is designed

The refactoring skill combines a catalogue of Python refactorings with a workflow adapted
from Real Python's
[How to Refactor Python Code With an AI Agent](https://realpython.com/ai-refactor-python/).

## Three kinds of refactoring

The refactor step of a TDD cycle is small and interactive: you and Claude look at the code
that has just gone green and choose what to improve. No plan or gate is needed, and tests
may be refactored too.

A planned clean-up of existing code is different. The changes are larger, there are more of
them, and it's tempting to let an agent work through them alone. That is where the plan and
the gate come in. The skill tells the kinds apart first, because the rules differ.

## Why a written plan

An agent that starts changing code without a diagnosis tends to make plausible-looking
changes that make things worse. Writing `REFACTOR.md` first forces a diagnosis that names
the pattern, not the symptom. It also gives a person something short to review before any
code changes, with one row per change, small enough to read as one diff.

## Why bugs come first

Refactoring keeps behaviour the same. If the code has a known bug, "the same behaviour"
includes the bug, and a refactoring that happens to fix it can't be told apart from one
that breaks something. So known bugs are fixed first, each with a failing test, and
refactoring starts only when the tests are green and there are no known bugs.

## Why the tests are frozen

During planned refactoring the tests are the fixed reference. An agent that may edit tests
can make any change pass. The gate fails if anything under `tests/` differs from the tagged
baseline, so the only way to pass is to keep the behaviour the tests pin.

## Why issues are compared without line numbers

Refactoring moves code. If the gate compared ruff and pyright issues by line number, every
move would look like a new issue. Comparing by file, rule and message means only genuinely
new issues fail the gate.

## The result

An agent can work through the plan unattended, and a person can review one commit per row
afterwards.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
