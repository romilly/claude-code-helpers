# claude-code-helpers

Skills and other tools for augmenting Python development with Claude Code.

This is under rapid development, but I hope you'll find it useful as it is now.

It's opinionated. I follow much of the process described in [GOOS](https://www.amazon.co.uk/Growing-Object-Oriented-Software-Guided-Signature/dp/0321503627), but I have adapted the ideas for use with Python. I use TDD, Ports and adapters, and Alistair Cockburn's use cases.

It also contains material from Paul Hammond's [dotfiles project](https://github.com/citypaul/.dotfiles) and from [HTTP4py](https://www.http4py.org/). 


I use it in conjunction with a meta-project that creates new projects. I plan to make that public Real Soon Now(tm).

## Installation

### 1. Clone this repository

```bash
git clone https://github.com/romilly/claude-code-helpers.git
```

### 2. Link the global CLAUDE.md and skills

Linking rather than copying means a `git pull` updates every machine. Move any
existing files aside first, or merge them into this repository.

```bash
mv ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.old 2>/dev/null
mv ~/.claude/skills ~/.claude/skills.old 2>/dev/null

ln -s "$PWD/claude-code-helpers/resources/CLAUDE.md" ~/.claude/CLAUDE.md
ln -s "$PWD/claude-code-helpers/resources/skills" ~/.claude/skills
```

If you'd rather copy, `cp resources/CLAUDE.md ~/.claude/` and
`cp -r resources/skills ~/.claude/` work too.

If you use claude.ai skill sync, it creates `~/.claude/skills/synced/`, which with the
link above lands in `resources/skills/synced/`. That folder is in `.gitignore`.

The global `CLAUDE.md` assumes a startup hook activates each project's `venv/`. Without
one, activate the venv yourself or ask Claude to.

## What's Included

- `resources/CLAUDE.md` - Global configuration: strict TDD, what to test, pyright strict, PyHamcrest
- `resources/skills/` - Skills (also available as slash commands, e.g. `/hexagonal`):
  - `hexagonal` - Hexagonal architecture and walking skeleton guide
  - `matchers` - PyHamcrest custom matchers guide
  - `builders` - Test data builders guide
  - `fastapi-app` - FastAPI web application guide (hexagonal architecture, htmx, Playwright E2E testing)
  - `logging` - Logging through a port and adapter, with a fake for tests
  - `sqlite-repository`, `postgres-repository` - Persistence adapters behind repository ports
  - `playwright` - Playwright locator patterns for Python tests
  - `five-whys` - Root cause analysis after a defect has been fixed
  - `refactoring` - Refactoring with a written plan, characterization tests and a quality gate (see below)

## The Refactoring Skill

The skill combines a catalogue of Python refactorings with a workflow adapted from Real
Python's [How to Refactor Python Code With an AI Agent](https://realpython.com/ai-refactor-python/):

1. **Diagnose** the code and write a plan, `REFACTOR.md`, for a person to review.
2. **Pin** the behaviour the plan touches with characterization tests. Any bug found on the way is fixed first, failing test first: refactoring starts only when the tests are green and there are no known bugs.
3. **Record a baseline** with `scripts/gate.py baseline`, commit it and tag it `refactor-baseline`.
4. **Apply one row at a time**, running `scripts/gate.py check` after each.

The gate passes only if nothing under `tests/` (or the baseline) has changed since the
tag, pytest passes with no fewer passing tests, and ruff and pyright report nothing new.
It's designed so that an agent can work through the plan unattended and a person can
review one commit per row afterwards.

Projects using it need `pytest`, `ruff` and `pyright` in their venv, plus `coverage`
(and optionally `radon` and `mutmut`) for diagnosis.

## Running OpenCode in Docker

The container setup for running OpenCode with these instructions and skills is in
[opencode-tests](https://github.com/romilly/opencode-tests), under `docker/opencode/`.

## Development

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-test.txt
pytest
```
