# claude-code-helpers

For Python developers who want Claude Code to work test-first, with ports-and-adapters
architecture, refactoring behind a quality gate, and an optional multi-agent TDD pipeline.

![A global CLAUDE.md, skills and agents, linked into ~/.claude and used by Claude Code](docs/images/overview.svg)

It's a global `CLAUDE.md` plus a set of skills and agents that you link into `~/.claude`.
It's opinionated: strict TDD, hexagonal architecture, strict pyright and PyHamcrest, in the
spirit of [GOOS](https://www.amazon.co.uk/Growing-Object-Oriented-Software-Guided-Signature/dp/0321503627).

**The TDD pipeline** runs each planned test through a cycle of subagents: test writer,
implementer, two reviewers and a refactorer. I've been running it on a real project for
three days, and the results have exceeded my expectations. It's still experimental: it
hasn't yet been compared formally with a single session on the same tasks. Experiments
suggest the reviewers find many, if not all, of the bugs a mutation tester would, without
running mutants: they're told how to look for them
([why](https://romilly.github.io/claude-code-helpers/explanation/tdd-pipeline-design.html#why-theres-no-mutation-testing)).

## Get started

- [Two Minute Tutorial](https://romilly.github.io/claude-code-helpers/two-minute-tutorial.html)
- [Five Minute Tutorial](https://romilly.github.io/claude-code-helpers/five-minute-tutorial.html)
- [Run the TDD pipeline](https://romilly.github.io/claude-code-helpers/how-to/run-the-tdd-pipeline.html)

## Install

Clone the repository and link `resources/CLAUDE.md`, `resources/skills` and
`resources/agents` into `~/.claude`: see
[Installation](https://romilly.github.io/claude-code-helpers/installation.html).

## Documentation

[Full documentation](https://romilly.github.io/claude-code-helpers/) ·
[For developers](https://romilly.github.io/claude-code-helpers/developers.html) ·
[Credits](https://romilly.github.io/claude-code-helpers/explanation/credits.html)

MIT licence.
