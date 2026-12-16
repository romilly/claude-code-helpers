# Planned: property-based tests with Hypothesis in the pipeline

Summary of a discussion on 16 December 2026. Not yet implemented.

## The idea

Add Hypothesis property-based tests to the TDD pipeline, written by a subagent.

## Evidence that agents do this well

Anthropic's Frontier Red Team (Maaz, DeVoe, Hatfield-Dodds, Carlini) built a Claude Code
agent that reads a module, infers properties from code and docs, writes and runs
Hypothesis tests, then reflects on failures. Across 100 popular PyPI packages it found
real bugs in numpy, pandas and others. About 56% of its bug reports were valid, so a
review step is still needed.

- Write-up: https://red.anthropic.com/2026/property-based-testing
- Paper and code: https://arxiv.org/abs/2510.09907, https://github.com/mmaaz-git/agentic-pbt
- The `/hypothesis` Claude Code command: https://hypothesis.works/articles/claude-code-plugin/

## Proposal

- **Reuse the `/hypothesis` command** as the basis for a new agent (for example
  `resources/agents/property-test-writer.md`) rather than writing a prompt from scratch.
- **Place it after green** as a separate step: properties are easier to state precisely
  once the code exists. (Still open: whether some properties could be written test-first
  from the plan.)
- **Derive properties from the domain glossary and RDD responsibilities**, not only from
  the implementation, so tests state domain invariants instead of restating the code.
- **Reviewer checklist** for weak property tests:
  - the test re-implements the function under test;
  - heavy `assume()` or filtering discards most generated inputs;
  - the property is too weak ever to fail.
- **Keep shrunk failures** as `@example(...)` decorators so they become permanent
  regression cases.

## Next steps

1. Read the `/hypothesis` command and decide what to keep.
2. Draft the agent and its place in `resources/skills/tdd-pipeline/SKILL.md`.
3. Try it on the project the pipeline has been used on, and compare with the example-based
   tests.
