---
name: refactoring
description: Python refactoring — the refactor step of a TDD cycle, or a planned clean-up: diagnose code smells, write a refactoring plan (REFACTOR.md), pin behaviour with characterization tests, then apply one structural change at a time behind a quality gate (tests untouched, pytest green, no new ruff or pyright issues). Includes a catalogue of transformations (dictionary dispatch, polymorphism, hierarchy collapse, sentinel-padded sequences, regex-driven readers, accessor methods, typing.cast for impossibilities). Use whenever the user asks to refactor, simplify, clean up, restructure, untangle, find code smells, plan a refactoring, apply a row from REFACTOR.md, or "make less isinstance-y" any Python code — including parsers and tokenizers — even if they don't say the word "refactor". Also use when the user asks "can you use a dispatcher / regex / find / cast / peek / sentinel here?" or "why is the match/assert necessary?" — those are refactoring invitations.
---

# Python Refactoring

The planned workflow is adapted from Real Python's "How to Refactor Python Code With an AI Agent" (realpython.com/ai-refactor-python). Characterization tests come from Michael Feathers' *Working Effectively with Legacy Code*; named refactorings come from Martin Fowler's catalogue.

Refactoring is green-to-green: the code's structure changes, its behaviour doesn't. Never mix refactoring with new behaviour or bug fixes.

Refactor only when the tests are green and there are no known bugs. In TDD those are the same condition: a known bug is a failing test that hasn't been written yet. If you find a bug, stop refactoring and fix it first, with a failing test (the bug fix process in the global CLAUDE.md), then come back to the refactoring.

## Which Kind of Refactoring?

Decide this first, because the rules differ.

1. **The refactor step of a TDD cycle** (the usual case in an interactive session). A test has just gone green, and you and the user look at how to improve the test or the code. Discuss the options with the user, apply what they choose, and run the tests. Test code may be refactored too, as long as each test still asserts the same behaviour and everything stays green. No plan file, no baseline, no gate. Use `references/techniques.md` and `references/smells.md` for ideas, and "Choosing Between Options" below to compare them.
2. **Planned refactoring with a person present.** The user wants a larger clean-up of existing code. Follow phases 1–4 below. From phase 3 onwards the tests are the fixed reference: don't change them, and stop after each row so the user can review the diff. If a row needs a test change, say so and let the user decide.
3. **Unattended refactoring** (scheduled or headless run, nobody to ask). Always planned. Follow phases 1–4 strictly, including the unattended rules in phase 4. Never start phase 4 unless `REFACTOR.md` has been reviewed by a person and committed, its Known Bugs section has none outstanding, and the baseline is tagged. Tests are never touched.

If you're unsure which applies, and a person is present, ask. If nobody is present, it's the third kind.

## Planned Refactoring

The work has four phases. Phases 1–3 happen once per refactoring effort; phase 4 repeats for each row of the plan.

1. **Diagnose** → write `REFACTOR.md`, then stop for review
2. **Pin** → make sure the tests assert the behaviour the plan will touch
3. **Baseline** → record what the quality gate reports on the clean tree
4. **Refactor** → one row per turn, gate after every change

## Phase 1: Diagnose

Touching code without a named root cause tends to produce false-start simplifications that make things worse. A good diagnosis names the pattern, not the symptom. "The parser runs three parallel type systems (Token / CAT_int / Node) and translates between them" is a diagnosis. "There are a lot of isinstance calls" is a symptom.

1. Run the tools and note what they report:
   - `ruff check` (see `assets/pyproject-snippet.toml` for refactoring-oriented rules)
   - `pyright src/`
   - `radon cc src/ -s -nb` if radon is installed (blocks ranked B or worse)
2. Read every module in scope against `references/smells.md`. Tools measure structure but miss intent; the reading matters more than the tool output.
3. Read the tests to learn which behaviour they pin. Don't report smells in the tests themselves.
4. Copy `assets/REFACTOR-template.md` to `REFACTOR.md` at the project root and fill it in:
   - One row per refactoring, small enough that its diff fits on one screen.
   - Exact file paths and current line ranges. Report only what you can point to.
   - The technique, by name and section number from `references/techniques.md`.
   - Anything that behaves incorrectly is a bug, not a smell: list it under **Known Bugs** with a way to trigger it, not in the refactoring table. If it's both a smell and a bug, it's a bug. Each one must be fixed, failing test first, and committed before phase 3; the person reviewing the plan decides how.
   - Mark rows that need a test or a public interface (signature, CLI option, message, exit code) to change. Those rows are interactive-only.
   - Order rows from smallest to largest. Say when a row builds on an earlier one.
5. Stop. Don't start refactoring. Summarise how many rows and bugs you found.

When the user has pushed back on earlier attempts, confirm the diagnosis with them before going further. If they say a refactoring made things worse, revert and re-diagnose rather than trying another variation of the same change.

## Phase 2: Pin the Behaviour

Coverage shows which lines run, not which results are checked.

1. Run `coverage run -m pytest` and `coverage report -m` (branch coverage on). Below about 85% for the code in the plan, improve the tests before refactoring.
2. For each row, open the tests that cover its code and check that they assert results, including error and edge cases (empty input, zero, negative or out-of-range values, malformed files).
3. Where a case isn't asserted, add a **characterization test** that pins what the code does today. If what it does today is wrong, that's a bug: add it to Known Bugs and fix it, failing test first, before going on.
4. Optionally run `mutmut` on the modules in the plan; surviving mutants show code the tests don't really pin.
5. Commit the tests. From here on they are the fixed reference. Don't record the baseline until every known bug is fixed and the tests are green.

## Phase 3: Record the Baseline

On a clean, green tree:

```bash
python <this-skill>/scripts/gate.py baseline
git add REFACTOR-baseline.json && git commit -m "Refactoring baseline" && git tag -f refactor-baseline
```

`<this-skill>` is the directory containing this file. The baseline records the passing test count and the ruff and pyright issues that are accepted for now. Issues are compared without line numbers, so code that moves doesn't count as new.

## Phase 4: One Row at a Time

For each row of `REFACTOR.md`, in order:

1. Read the row and its note. Apply exactly that change, using the technique from `references/techniques.md`. Decompose large changes into baby steps: each changes one thing (one class, one method, one dispatch site), leaves the tests green and could be reverted on its own. Commit before bulk replacements.
2. Run `python <this-skill>/scripts/gate.py check`. It passes only when nothing under `tests/` differs from the baseline tag, pytest passes with no fewer passing tests, and ruff and pyright report nothing new.
3. If the gate fails, fix *your change*, never the tests or the baseline, and run it again.
4. Check your own diff against the row: did anything outside the row change? Did you introduce any of the agent-written smells in `references/smells.md`?
5. Then, by mode:
   - **With a person present:** stop and show the diff and gate output. If the gate can't be made green, stop and explain why.
   - **Unattended:**
     - Gate passes → commit with the message `Refactor #<row>: <technique> in <file>`, then go to the next row.
     - Gate still fails after three attempts, or the diff has outgrown one screen → `git reset --hard HEAD` and `git clean -fd` on the source directory, append the row number, the last gate output and your explanation to `BLOCKED.md`, commit `BLOCKED.md` on its own, and skip every row that builds on this one.
     - Stop after the last row, or after two consecutive blocked rows.
     - If you find a bug, don't fix it and don't carry on: the plan assumed there were none. Write the bug and how to trigger it to `BLOCKED.md`, commit `BLOCKED.md` on its own, and stop.

Rules for planned refactoring, with or without a person present:

- Preserve behaviour: same inputs, same outputs. If you discover a bug while refactoring, don't fix it inside a row. With a person present, stop and tell them, so it can be fixed test first before the refactoring resumes; unattended, follow the rule above.
- Never edit, add or delete anything under `tests/`, and never edit `REFACTOR-baseline.json` or move the tag. A row that needs a test change is for the user to decide; unattended runs skip it.
- Don't add imports of new packages or change dependencies.
- Report anything you notice outside the current row (in the reply, or as a note under the row in `REFACTOR.md` when unattended) instead of fixing it.

## Choosing Between Options

When more than one technique would work, compare them on:

1. **Clarity of intent** — does the code express what it means? Will a reader understand *why*?
2. **Change to code length** — does it reduce or increase total lines? Fewer is usually better.
3. **Scope of change / ease of testing** — how many files change? How easy to verify?

Present a brief comparison when offering design choices, rather than asking abstract questions.

### Pitfall: raw-count metrics can mislead

Tracking "isinstance count" or "assert count" as a goal can reward churn without reducing complexity. If `.type == X` comparisons are rewritten to `isinstance(x, X)`, the isinstance number rises while the actual structural complexity is unchanged.

Track the metric that matches the refactoring's actual intent:
- **Branch count** (unique `if/elif` arms) — for flattening dispatch.
- **LOC** — for collapsing boilerplate.
- **Translation-step count** — for unifying parallel hierarchies.
- **Field / class count** — for shrinking type taxonomies.

If the metric you quote doesn't move in the expected direction, the refactoring probably didn't land.

## When NOT to Refactor

- Don't refactor code you're about to delete
- Don't add abstractions for a single use case — wait for the second instance
- Don't mix refactoring with new features or bug fixes in the same commit
- Don't pursue type perfection at the cost of readability — `object` is sometimes honest
- Don't refactor a file you haven't diagnosed

## Files

- `references/techniques.md` — the catalogue of transformations, numbered
- `references/smells.md` — smells to look for, including those agents tend to write, each mapped to a technique
- `assets/REFACTOR-template.md` — the plan format
- `assets/pyproject-snippet.toml` — ruff and coverage settings for refactoring work
- `scripts/gate.py` — the quality gate (`baseline` and `check`)
