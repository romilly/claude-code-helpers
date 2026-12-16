# How the TDD pipeline is designed

![The pipeline stages](../images/tdd-pipeline.svg)

*You can see a more detailed flowchart in* [The approach](approach.md)

## Status

The pipeline is experimental. It has been used on one real project for three days, with
results that exceeded expectations, but it hasn't yet been compared formally with a single
session doing the same tasks.

## Why split TDD into agents

In a single session, the agent that writes the test also writes the code, so it can shape
each to fit the other. Giving each stage to a separate subagent with narrow instructions
keeps them honest:

- the test writer can't touch `src/`, and must predict how its test will fail;
- the implementer can't touch tests, and the conductor checks that the staged test is
  unchanged;
- the reviewers can only read, and each has one job: architecture and test value, or scope.

Each subagent also starts with a fresh context, so a long feature doesn't fill one
session's context with every earlier cycle.

## Why a conductor

Subagents can't hand work to each other. The main session acts as the conductor: it starts
each stage, checks the result, commits and decides what happens next. It runs on the
session's model (Opus 5.5 by default), and the subagents run on Sonnet. The careful
judgement is in the conductor, and the routine work is done more cheaply in the subagents.

## Why the handoff is files

The conductor passes each subagent file paths and a sentence or two, never a summary of
earlier work. Summaries lose detail and add the conductor's interpretation, but the files
(the tracked plan, and the scratch files in `.pipeline/`) say exactly what was agreed and
what happened.

## Why planning is done with you

Most TDD mistakes are planning mistakes: a test at the wrong seam, a missing case, or a test
that can't fail because an earlier one already made it pass. So the pipeline doesn't start
until you've agreed the seams and the test list. The list is checked against ZOMBIES and
ordered so that each test should fail first. If a test passes at once or fails unexpectedly,
the pipeline stops and shows you, rather than carrying on with a wrong plan.

An import-linter contract makes the main architecture rule mechanical: the domain and ports
may not import adapters.

## Why there's no mutation testing

A mutation tester changes the new code one small step at a time (`<` to `<=`, `and` to
`or`, a call removed) and reruns the tests. A change no test notices marks code that no
test needs. That's a gap worth finding, and the pipeline looks for it a cheaper way: the spec
reviewer is told to make the same changes in its head. For each condition, operator,
constant and call a commit adds, it names the test that would fail without it, or proposes
one.

Running real mutants was tried and set aside. It runs deliberately broken code on your
machine. It assumes a `src/` layout and pytest. And if the project is installed in editable
mode, the tests import the original code rather than the mutant, so every mutant survives
and the report is wrong without saying so. Experiments so far suggest that the reviewers
find many, if not all, of the gaps a mutation tester would find, by reading the code alone.
They haven't been compared directly with a mutation tester on the same code. The
unfinished mutation check is kept on the `experimental/mutation-check` branch.

## What it costs

Each cycle starts at least four subagents, each reading the files it needs, so a feature
uses more tokens than the same work in one session. Running the subagents on Sonnet offsets
some of that. Whether the quality is worth the cost is what the formal comparison should
show.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
