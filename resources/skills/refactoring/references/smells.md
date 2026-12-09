# Code Smells

Check each module against both tables. Each smell points to a technique: a number refers to `techniques.md`, a name refers to Martin Fowler's catalogue (refactoring.com/catalog).

Name the smell in the plan, but describe the root cause in the note (see "Diagnose" in `SKILL.md`). Several smells often share one cause, and then one row that removes the cause beats several rows that treat symptoms.

## Smells in Human-Written Code

| Smell | What it looks like | Technique |
| --- | --- | --- |
| isinstance / hasattr chains | Type checks choosing what to do (outside `__eq__`) | 1, 9, 11 |
| Parallel hierarchies | Two type families for the same concepts, with translation between them | 8 |
| `object` / `Any` parameters | A loose type because several types arrive | 6 |
| Primitive obsession | Strings, ints or dicts standing in for a domain concept | 7, Replace Primitive with Object |
| Complex condition | A boolean expression you have to read twice, or one that shows how a decision is made instead of naming what it decides | 2, 5 |
| Nested conditionals | `if` inside `if` inside `if` | Replace Nested Conditional with Guard Clauses |
| Repeated conditionals | The same `if`/`elif` chain in several places | 1, 11 |
| Long function | Validation, calculation and formatting in one body | Extract Function |
| Explanatory comment | A comment saying what the next block does | Extract Function, Rename |
| Duplicated code | The same logic in two places | Extract Function |
| Shared-state functions | Several functions passing the same values around | 3, 4 |
| Long parameter list / data clump | The same group of values always travelling together | Introduce Parameter Object |
| Feature envy | A function more interested in another object's data than its own | Move Function |
| Large class | One class with unrelated responsibilities | Extract Class |
| Magic numbers | Unnamed literals with meaning | Replace Magic Literal (named constant) |
| Unclear naming | A name that doesn't say what the thing is or does | Rename |
| Dead code | Unreachable branches, functions nothing calls | 14, Remove Dead Code |
| Circular imports | Modules importing each other, `TYPE_CHECKING` workarounds | 13 |
| First-item special case | The same rule written before a loop and inside it | 15 |
| Raw offset indexing | `self._source[self._pos + 2]` scattered about | 16 |
| Bounds checks on every read | `pos < len(...)` guards before each character test | T1 |
| Hand-rolled scanner flags | `has_dot`, `in_exponent` state in a character loop | T2 |
| Accumulating loop to a terminator | Building a string char by char up to a closing quote | T3 |
| Assert as type narrowing | `assert x is not None` for something that can't happen | 17 |
| Obscure deep failure | Bad input surfacing as a bare error far from its cause | 18 |

## Smells Agents Tend to Write

Look for these in code an agent has written, including your own changes during phase 4.

| Smell | What it looks like | Technique |
| --- | --- | --- |
| Inlined repeats | The same helper logic pasted into several functions | Extract Function |
| Do-everything procedure | One long function where a few named steps belong | Extract Function |
| Beginner idioms | Manual index loops and append-loops where a comprehension, `enumerate` or `zip` says it directly | Replace Loop with Pipeline |
| Speculative generality | Flags, parameters or hooks that nothing uses | Remove Dead Code |
| Scattered modules | Many small files with no clear reason to be separate | Move Function, merge modules |
| Over-defensive guards | `is not None` and `try`/`except` around things that can't fail | 14, 17, Remove Redundant Guard |
| Broad exception handling | `except Exception:` that hides real failures | Narrow the exception; let the rest propagate |
