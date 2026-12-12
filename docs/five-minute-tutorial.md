# Five Minute Tutorial

In this tutorial you start a small Python project and watch Claude Code plan it with ports
and adapters, then write a failing test before any production code. You need
claude-code-helpers [installed](installation.md) and Python 3.

## 1. Make an empty project

```bash
mkdir reading-list && cd reading-list
git init
python -m venv venv
venv/bin/pip install pytest coverage pyright PyHamcrest
claude
```

## 2. Ask for a walking skeleton

Type:

```
/hexagonal I want a tiny app that keeps a reading list: add a book, list the books I haven't read. Start with a walking skeleton.
```

## 3. Review the plan

Claude writes the use case in Alistair Cockburn's style (system, actor, goal, main
scenario, extensions) and proposes a layout like this:

```
src/reading_list/
├── domain/      the reading list itself, no I/O
├── ports/       an abstract repository (an ABC)
└── adapters/    real storage, later
tests/
└── adapters/    an in-memory fake repository
```

Ask questions or push back. The global `CLAUDE.md` tells Claude to ask rather than guess,
and to say when something seems overcomplicated.

## 4. Watch the first cycle

When you agree the plan, Claude writes one failing test, runs it and shows you it fails.
Only then does it write the minimal code to make it pass. Next it asks how you'd like to
improve the test or the code, and then commits.

Notice what it doesn't do: no mocks or monkeypatching (the test uses the in-memory fake),
and no tests for dataclasses or other code that can't usefully break.

## What you've seen

The global `CLAUDE.md` sets the TDD cycle for every session, and the `hexagonal` skill sets
the architecture. To learn more:

- [Run the TDD pipeline](how-to/run-the-tdd-pipeline.md) to hand each cycle to subagents.
- [The approach](explanation/approach.md) explains why the rules are as they are.

---

[Documentation home](index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
