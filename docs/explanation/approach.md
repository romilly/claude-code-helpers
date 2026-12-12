# The approach

These instructions encode one way of developing software with Claude Code. It follows much of
the process in Steve Freeman and Nat Pryce's
[*Growing Object-Oriented Software, Guided by Tests*](https://www.amazon.co.uk/Growing-Object-Oriented-Software-Guided-Signature/dp/0321503627)
(GOOS), adapted for Python.

## Test first, always

Every change to behaviour starts with a failing test, bug fixes included. A coding agent
writes code quickly and confidently, and the failing test is what shows that the code does
what was asked rather than what the agent assumed. Seeing the test fail first also shows
that it can fail.

The global `CLAUDE.md` is just as firm about which tests not to write. An agent asked to
"add tests" will happily test dataclasses, constructors and return types. Those tests slow
every later change and catch nothing, so the rule is to ask: "If this broke in production,
would anyone notice or care?"

## Ports and adapters

Domain code does no I/O. It talks to the outside world through ports, which are abstract
base classes, and adapters implement them. Tests use in-memory fake adapters passed in
through constructors, never monkeypatching, so every dependency is visible where the object
is made. Contract tests check that each real adapter behaves as its port promises.

A new project starts as a walking skeleton: the thinnest end-to-end slice, with fakes
returning fixed results, built from a use case written in Alistair Cockburn's style. It
proves the architecture before any real functionality depends on it.

Cockburn's recent books cover both ideas:
[*Hexagonal Architecture Explained*](https://www.amazon.co.uk/s?k=9798998586200) (with Juan
Manuel Garrido de Paz), [*The Mini-Book on Use Cases*](https://www.amazon.co.uk/s?k=9798998586231)
and [*Unifying User Stories, Use Cases, and Story Maps*](https://www.amazon.co.uk/s?k=9798998586255).

## Strict types and expressive tests

pyright in strict mode catches a whole class of mistakes before the tests run, and it means
the tests don't need to check types. PyHamcrest matchers make assertions read as statements
about behaviour, and give failure messages that say what was wrong.

## The human stays in the loop

In an interactive session, Claude discusses each refactoring with you before making it. The
[refactoring gate](refactoring-design.md) is what makes unattended work safe to review
afterwards.

The [TDD pipeline](tdd-pipeline-design.md) hands the mechanical stages to subagents, but you
still agree the plan and choose the refactorings, and it stops and shows you whenever
something unexpected happens:

![Flow of the TDD pipeline](../images/tdd-pipeline-flow.svg)

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
