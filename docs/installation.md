# Installation

You need [Claude Code](https://claude.com/claude-code) and git. Projects that use these
instructions need Python with a `venv/` in the project root.

## 1. Clone the repository

```bash
git clone https://github.com/romilly/claude-code-helpers.git
```

## 2. Link the global CLAUDE.md, skills and agents

Linking rather than copying means a `git pull` updates every machine. Move any existing
files aside first, or merge them into this repository.

```bash
mv ~/.claude/CLAUDE.md ~/.claude/CLAUDE.md.old 2>/dev/null
mv ~/.claude/skills ~/.claude/skills.old 2>/dev/null
mv ~/.claude/agents ~/.claude/agents.old 2>/dev/null

ln -s "$PWD/claude-code-helpers/resources/CLAUDE.md" ~/.claude/CLAUDE.md
ln -s "$PWD/claude-code-helpers/resources/skills" ~/.claude/skills
ln -s "$PWD/claude-code-helpers/resources/agents" ~/.claude/agents
```

If you'd rather copy, `cp resources/CLAUDE.md ~/.claude/`, `cp -r resources/skills ~/.claude/`
and `cp -r resources/agents ~/.claude/` work too.

The agents are only used by the [TDD pipeline](how-to/run-the-tdd-pipeline.md). Leave out
the agents link if you don't want it.

## 3. Check it worked

Start Claude Code in any folder and type `/`. The skills, such as `/hexagonal` and
`/refactoring`, appear in the list. `/agents` lists the five pipeline agents.

## Notes

- If you use claude.ai skill sync, it creates `~/.claude/skills/synced/`, which with the
  link above lands in `resources/skills/synced/`. That folder is in `.gitignore`.
- The global `CLAUDE.md` assumes a startup hook activates each project's `venv/`. Without
  one, activate the venv yourself or ask Claude to.
- Projects need `pytest`, `coverage`, `pyright` and `PyHamcrest` in their venv. Some skills
  need more: see [Skills](reference/skills.md).

---

[Documentation home](index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
