# Keep an architecture record

Use this to see where a project's code has drifted from its intended ports-and-adapters
architecture, and to keep a short record of that in the repository. The skill is
experimental.

The record is four files in `.arch/`, committed with the code:

| File | Holds |
| --- | --- |
| `overview.md` | The system's purpose, a component diagram generated from the imports, and one line per component |
| `decisions.md` | Architecture decisions you have made or confirmed |
| `drift.md` | Where the code breaks the hexagonal rules or a decision, with evidence and the smallest fix |
| `next-steps.md` | Up to five ranked actions |

## Before you start

- Python 3.10 or later in the project's venv.
- Optionally, an import-linter contract (the [TDD pipeline](run-the-tdd-pipeline.md)
  proposes one). The skill runs `lint-imports` if there is one.

## Sync by hand

1. Ask Claude: "Use /arch-sync to sync the architecture."
2. The first time, Claude asks you for a one-paragraph purpose for the system, and
   proposes decisions for choices the code shows were made deliberately. Accept or
   reject each one: Claude records only the ones you accept.
3. Claude reports new drift, resolved drift and the top next steps, and shows you the
   changes to `.arch/`. Approve the commit, or ask for changes.

For a review by an agent that didn't write the code, ask instead: "Use the
arch-reviewer agent to sync the architecture."

## In the TDD pipeline

You don't need to do anything. After the last test, the pipeline starts `arch-reviewer`
and shows you its report before committing `.arch/`. When you plan the next feature,
the pipeline reads `decisions.md`, `drift.md` and `next-steps.md` first, and tells you
if the feature touches a component with open drift.

## Fix drift

Drift isn't fixed during a sync. To fix an item, plan it like any other change: a
refactoring with `/refactoring`, or new behaviour with `/tdd-pipeline`. The next sync
moves the item to `## Resolved`.

If the code is right and the rule is wrong for this project, tell Claude to record a
decision that allows it. The next sync stops reporting it.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
