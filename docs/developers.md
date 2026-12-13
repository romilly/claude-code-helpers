# For developers

This page is for people changing claude-code-helpers itself.

## Set up and run the tests

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements-test.txt
pytest
```

The tests cover the scripts: the refactoring gate
(`resources/skills/refactoring/scripts/gate.py`) and the collaboration tracer
(`resources/skills/crc-cards/scripts/trace_collaborations.py`). The skills and agents are
prose, so they have no automated tests.

## Repository layout

```
resources/
  CLAUDE.md          the global CLAUDE.md, linked to ~/.claude/CLAUDE.md
  skills/            one folder per skill, each with a SKILL.md
  agents/            subagents for the TDD pipeline
src/                 placeholder package (the code is the gate script)
tests/               tests for the scripts
docs/                this site, served by GitHub Pages
plan/                planning mind map
```

## Branches

Experimental work, such as a new pipeline or a change of approach, lives on a branch under
`experimental/` until it has been tried on real work. Say in the README what has and hasn't
been evaluated before it merges to `main`.

## Changing the documentation

The site is the `docs/` folder of `main`, built by GitHub Pages with its default Jekyll
build. Links between pages are relative links to `.md` files.

- Add a new skill to [Skills](reference/skills.md), and an agent to [Agents](reference/agents.md).
- Credit any idea you build on in [Credits](explanation/credits.md), and with a line in the
  skill itself so that the credit travels with it.
- The `project-docs` skill in `resources/skills/` sets the rules this documentation follows.
  Ask Claude to audit the docs with it after large changes.

---

[Documentation home](index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
