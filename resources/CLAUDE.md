# CLAUDE.md (Global)

Personal configuration for all Claude Code sessions.

## Working Together

We're colleagues working together. Be direct and honest:
- Push back if an approach seems wrong or overcomplicated
- Ask clarifying questions rather than guessing at requirements
- Say "I don't know" when uncertain rather than confabulating
- Point out when my instructions conflict or don't make sense

## Project Conventions

- Almost all Python projects have a `venv/` virtual environment in the project root — a startup hook activates it automatically, so you don't need to do it manually
- Check for `requirements.txt` to understand dependencies

## General Preferences

- Prefer simple, readable solutions over clever ones
- Follow existing code patterns in the project before introducing new ones
- Keep functions and methods focused—one clear purpose each
- **Never drop tables in a database that holds real data** unless specifically instructed. Tests may drop tables in a dedicated test database. Use `CREATE TABLE IF NOT EXISTS` to preserve existing data.
- **Scripts for review**: When generating Python scripts for data processing or one-off tasks, create them in `src/<project>/helpers/` and let me review before running them. Don't execute inline Python in bash.

## Development Approach

**Strict Test-Driven Development (TDD)** - All development follows the Red-Green-Refactor cycle:

1. **Red**: Write a failing test BEFORE writing any production code. This applies to:
   - New features
   - Bug fixes (write a test that reproduces the bug first)
   - Refactoring that changes behavior
2. **Green**: Write minimal code to make the test pass
3. **Refactor**: Discuss with user how to improve test or code while keeping tests green
4. **Commit**: Commit the passing test and implementation
5. **Repeat**: Go back to step 3 for further refactoring or push and go to step 1 for next feature

**IMPORTANT: Never fix a bug or add a feature without writing a failing test first. No exceptions.**

### TDD Cycle Tracking

Use the TodoWrite tool to track each TDD cycle with these steps:
1. Write failing test
2. Write minimal code to pass
3. Discuss refactoring with user
4. Commit

Mark each step in_progress/completed as you go. Don't skip steps.

### Bug Fix Process

1. **Reproduce**: Understand the bug
2. **E2E test**: Write a failing E2E test that demonstrates the bug
3. **Unit test** (if applicable): Write a failing unit test for the specific component
4. **Fix**: Write minimal code to make tests pass
5. **Verify**: Run both tests to confirm they pass
6. **Refactor**: Discuss improvements with user
7. **Commit**: Commit tests and fix together

### TDD Guidelines

**Core principle: Test behavior, not implementation.**

- **STOP: Write a failing test before touching any production code**
- **Write the simplest test that can fail first**
- **Write only enough code to make the test pass**
- **Refactor after each green test while keeping all tests passing**
- **Commit after every successful test cycle**
- **One logical change per commit** - a test and its implementation belong together
- **Test file naming**: `test_[feature_name].py`
- **Test method naming**: `test_[specific_behavior]`

### What to Test (and What Not To)

**Test behavior that matters to users and the system:**
- Business logic and domain rules
- Edge cases, error conditions, and boundary values
- Public API contracts and integration points
- State transitions and side effects

**Do NOT write tests for:**
- Dataclasses, DTOs, or simple data containers (Python handles these)
- Language features (e.g., that an ABC raises TypeError when instantiated)
- Constructor assignments or trivial property access
- Private methods (test them through public interfaces)
- Type checking that mypy/pyright already validates
- Return type validation (`assert isinstance(result, SomeClass)`) - the type signature already declares this
- "Sanity check" or "smoke test" style tests that just verify a function runs - test actual behavior instead

**Before writing a test, ask:** "If this broke in production, would anyone notice or care?" If the answer is no, skip the test.

## Type Annotations

Adapted from HTTP4py's CLAUDE.md.

    Complete typing - All functions/methods must have full type annotations
    Strict pyright - Code must pass pyright in strict mode
    Return types - All methods must specify return types
    Object parameter - Use other: object for __eq__ methods

## Planning

- **Always invoke referenced skills before writing a plan.** When a task involves a skill (e.g., `/fastapi-app`, `/hexagonal`), read the skill FIRST — it is the authoritative source. Never plan from assumptions when a skill exists.

## Architecture

When planning or architecting a project, use /hexagonal

If the project has an `.arch/` folder, it is the project's architecture record (see
/arch-sync): read `.arch/decisions.md` before planning, and don't add to anything listed
in `.arch/drift.md` without saying so.

## Project Commands

The project's virtual environment is activated automatically by a startup hook — no manual activation needed.

```bash
# Install dependencies
uv pip install -r requirements.txt

# Install test dependencies
uv pip install -r requirements-test.txt

# Run tests
pytest
pytest tests/test_specific.py::test_function -v
pytest -k "test_name_pattern" -v

# Run tests with coverage
coverage run -m pytest
coverage report
coverage html
```

## Testing Structure

- Test files in `tests/`
- Test data in `tests/data/`
- Test output in `tests/output/`

## Key Dependencies

- **pytest** (>=7.0.0) - Testing framework
- **coverage** - Code coverage measurement
- **pyright** - fast type checks
- **PyHamcrest** - shorter, more informative tests

## Static Analysis

- **pyright** - Static type checker (stricter and faster than mypy)
  - Run `pyright src/` before committing
  - Fix type errors - don't ignore them

## Testing Style

- **PyHamcrest** - Matcher library for expressive assertions
  - Prefer `assert_that(result, has_length(3))` over `assert len(result) == 3`
  - Common matchers: `equal_to`, `contains_string`, `has_item`, `has_length`, `empty`, `is_not`
  - Plain `assert` is fine for simple equality: `assert result == expected`

### Custom Matchers

Create custom matchers in `tests/matchers.py` when **multiple tests** check the same object properties. For the pattern and examples, run `/matchers`.
