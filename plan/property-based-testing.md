# Planned: property-based tests with Hypothesis in the pipeline

Summary of a discussion on 16 December 2026, revised on 17 December. Not yet implemented:
it comes after the [domain glossary](domain-glossary.md) has been tried.

## The idea

Add Hypothesis property-based tests to the TDD pipeline, written by a subagent.

## Evidence that agents can do this

Maaz, DeVoe, Hatfield-Dodds and Carlini built a Claude Code agent, described in a paper
and an Anthropic Frontier Red Team write-up, that reads a module, infers properties from
code and docs, writes and runs Hypothesis tests, then reflects on failures. Run on 100
popular Python packages, it found real bugs, including one in NumPy whose fix was merged.
The authors reviewed 50 of its 984 bug reports by hand: 56% were valid, and 32% were valid
and worth reporting. So a review step is still needed.

This is evidence about finding bugs in existing code. Neither the paper's command nor
`/hypothesis` says anything about writing properties during TDD.

- Write-up: https://www.anthropic.com/research/property-based-testing
- Paper and code: https://arxiv.org/abs/2510.09907, https://github.com/mmaaz-git/agentic-pbt
  (we found no licence on the repository's page, so check before copying from it)
- The `/hypothesis` Claude Code command:
  https://hypothesis.works/articles/claude-code-plugin/ (source:
  https://github.com/HypothesisWorks/hypothesis/blob/master/.claude/commands/hypothesis.md)

## Proposal

- **Reuse the `/hypothesis` command** as the basis for a new agent (for example
  `resources/agents/property-test-writer.md`) rather than writing a prompt from scratch.
- **Run it once, after the last test in the plan**, not after each green. Early cycles
  deliberately contain faked values, so a true property would often fail against them.
- **Make it an explicit exception to test-first.** A property test that passes first time
  would otherwise count as an accidental green. In exchange, the agent must show that
  each test can fail, by naming a change to the code that would break it. (Still open:
  whether it should make that change and run the test, and whether some properties could
  be written test-first from the plan.)
- **A genuine failure goes back through Red.** Its shrunk input becomes a new `[TEST]`
  line, which the user confirms.
- **Derive properties from the domain glossary and RDD responsibilities**, not only from
  the implementation, so tests state domain invariants instead of restating the code.
- **Reviewer checklist** for weak property tests:
  - the test re-implements the function under test;
  - heavy `assume()` or filtering discards most generated inputs;
  - the property is too weak ever to fail.
- **Keep shrunk failures** as `@example(...)` decorators too, so the property test always
  tries them.

## Next steps

1. Read the `/hypothesis` command and decide what to keep.
2. On an experimental branch, draft the agent and its place in
   `resources/skills/tdd-pipeline/SKILL.md`.
3. Try it on the project the pipeline has been used on, and compare with the example-based
   tests.
