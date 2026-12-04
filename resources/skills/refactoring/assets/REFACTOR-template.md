# Refactoring Plan

Line numbers refer to the code at commit `<short hash>`, before any row is applied. Rows that build on earlier rows say so in their note.

Status: draft | reviewed by <name> on <date>

## Refactorings

| # | File | Lines | Smell | Technique | Mode |
| --- | --- | --- | --- | --- | --- |
| 1 | `src/<package>/example.py` | 12–20 | Over-defensive guards | 17 | any |

Mode is `any` (safe unattended) or `interactive` (needs a test or public interface to change, or moves code between modules).

### Notes

1. Root cause, evidence (tool output or what the code does), and the exact change intended, e.g. "Replace lines 15–18 with `return _create_database(db_path)`; the first guard stays."

## Bugs

Not to be fixed during refactoring. Each is pinned by a characterization test.

| # | File | Lines | Trigger | Current behaviour | Pinning test |
| --- | --- | --- | --- | --- | --- |
| B1 | | | | | |

## Out of Scope

Things noticed during diagnosis or refactoring that need a decision first.
