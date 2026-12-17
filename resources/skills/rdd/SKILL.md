---
name: rdd
description: Responsibility-driven design (RDD) with CRC cards (Candidates, Responsibilities, Collaborators), following Wirfs-Brock and McKean's Object Design. Use when designing the objects for a use case before writing the test list, when deciding where decisions should live (control style), when a class is doing too much, or when the user mentions RDD, responsibility-driven design, CRC cards, roles, responsibilities, role stereotypes or control style.
---

# Responsibility-Driven Design with CRC Cards

This skill follows Rebecca Wirfs-Brock and Alan McKean, *Object Design: Roles,
Responsibilities, and Collaborations* (Addison-Wesley, 2003). CRC cards were invented by
Kent Beck and Ward Cunningham; Wirfs-Brock and McKean read the first C as Candidates.

Use the book's terms exactly. `references/rdd-vocabulary.md` defines them: candidate,
role, responsibility, collaborator, the six role stereotypes, control centre, the control
styles, neighbourhood, trust region and contract.

## When to use it

- After the use case and seams are agreed (see `/hexagonal`), before the test list.
- When a design choice is about who should know or decide something.
- When a class has grown too big, or one class makes every decision.

Skip it for a change that adds no new objects or decisions.

## Where the cards live

One Markdown file per use case or neighbourhood, at `design/crc/<use-case>.md`, using
`assets/crc-template.md`. Link each collaborator to its card (`[Step](#candidate-step)`), so
readers can follow a collaboration from card to card. Commit the cards with the plan. They are working notes: rename,
split and discard candidates freely, and update the cards when the code teaches you
something.

## The process

Work with the user, one step at a time. Show each step's result before going on.

1. **Design story.** Write a paragraph or two: what this part of the system does, what
   is similar that you can draw on, what success looks like, and what will be hardest.
   Pick out its themes. Read the project's glossary, `design/glossary.md`, first, and
   add any new business terms the story brings up, with the user. If there isn't one,
   start it from `assets/glossary-template.md`.
2. **Candidates.** From the story and use case, list candidate objects. Name those from
   the business with the glossary's terms. If a candidate has no matching term, ask the
   user whether to add one, or confirm that it is purely a design object (a coordinator,
   say), which the glossary leaves out. Keep a candidate
   only if you can name it, state its purpose in a sentence, give it a role stereotype,
   and give it one or two responsibilities. Look for roles, not just things: when more
   than one kind of object could do the same job, the job is a role.
3. **Cards.** For each candidate, fill in the unlined side (name, purpose, stereotypes)
   and the lined side (responsibilities and collaborators).
   - If the candidate has a glossary entry, link to it from the purpose line:
     "A [Booking](../glossary.md#booking) is an information holder that ...".
   - State responsibilities at a higher level than methods, with strong verbs
     (calculate, reserve, merge) rather than weak ones (process, handle, manage).
   - Tag each one as knowing, doing or deciding.
   - Keep behaviour with the information it uses. Keep information about one thing in
     one place.
   - For a big responsibility, choose one of the three options: the object does all the
     work itself, asks others to help with parts of it, or delegates the whole request
     to a helper.
4. **Control style.** For each control centre (where an event arrives and is acted on),
   choose and record a control style, with a sentence of rationale. Prefer delegated
   control unless the problem or a framework calls for something else:
   - **Centralised:** a controller makes most decisions and tells simple objects what
     to do. Easy to find the decisions; the controller grows complex and depends on its
     information holders' contents. **Clustered** is the variant with several
     controllers, each owning part of the decisions.
   - **Delegated:** a coordinator decides *what* should happen and the objects around it
     decide *how*. They both know and do things, and requests between them are
     higher-level.
   - **Dispersed:** decisions are spread so thin that no control centre can be found.
     Avoid it.
5. **Walk-through.** Simulate the main scenario and each extension with the cards: which
   object receives the event, what it asks of whom, and what each collaborator does.
   Stay at one level of detail. Add, move or drop responsibilities as gaps appear.
6. **Trust and contracts.** Mark the trust regions. Objects at the border of a region
   (adapters, and the application layer receiving driving requests) check what they
   receive and handle failures from outside. Objects inside trust each other and don't
   check defensively. For each role, note its contract: the conditions of use (what a
   client must ensure) and the aftereffect guarantees (what holds afterwards).
7. **Review each card.** Does the object stick to its purpose? Are its responsibilities
   clearly stated and do they match its stereotype? Is it of value to its neighbours?
   Then look for the warning signs below.

## Warning signs

Of centralised control (move decisions to the objects that hold the information):
- One card has a long list of deciding responsibilities, or many collaborators.
- Its collaborators are information holders with nothing to do but answer questions.
- It copies data from one object into another, coupling them through itself.
- Its name ends in Manager, Controller, Handler or Driver and it decides everything.
  (A Manager that only pools similar objects is a structurer and is fine.)

Of delegation carried too far (merge back):
- A small service provider used by only one client: make it a helper method.
- Awkward collaborations, because a delegated request carries too little context.
- Many collaborations, little work done; long chains just to reach some data.

## From cards to code

The cards feed the hexagonal design and the test list:

| Card | Becomes |
| --- | --- |
| A role (several possible players) | An ABC port, a fake for tests, and a contract test run against fake and real adapter |
| Interfacer | An adapter, with integration tests |
| Coordinator or controller | An application service behind a driving port |
| Information holder, structurer, service provider | Domain objects, with no I/O |
| Collaborator the object can't work without | A constructor parameter typed as the port |
| Each responsibility | At least one entry in the test list |
| Trust-region border | Where validation and failure handling are tested |

Mock or fake roles, never an object's internals.

## Checking the cards against running code

`scripts/trace_collaborations.py` (Python 3.12+) records which classes actually call
which while the tests run, and compares that with the cards. Each call records the
caller's class, the callee's class, and the callee's role: the abstract base class in
the package that it implements, so fakes and real adapters share the role named on the
cards. Construction (`__init__`) is recorded separately, as creations.

To use it, add this fixture to the project's `tests/conftest.py`, with the project's
top-level package in place of `shop`. Exclude the test modules if they live inside the
package, or test classes will appear as collaborators:

```python
import os
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def trace_collaborations() -> Iterator[None]:
    if not os.environ.get("TRACE_COLLABORATIONS"):
        yield
        return
    sys.path.insert(0, str(Path.home() / ".claude/skills/rdd/scripts"))
    from trace_collaborations import CollaborationTracer
    with CollaborationTracer("shop", exclude=("shop.tests",)) as tracer:
        yield
    tracer.save("tests/output/collaborations.json")
```

Run `TRACE_COLLABORATIONS=1 pytest`, then compare:

```python
from trace_collaborations import CollaborationTracer, Edge, compare_with_cards
import json
from pathlib import Path

saved = json.loads(Path("tests/output/collaborations.json").read_text())
edges = [Edge(**{**e, "ancestors": tuple(e["ancestors"])}) for e in saved["edges"]]
compare_with_cards(edges, Path("design/crc").glob("*.md"))
```

The result covers only classes that have cards. For each one whose behaviour differs
from its card, it lists the collaborators it uses that aren't on the card and the card's
collaborators it never used. A card may name the callee's class, its role, or any of its
base classes in the package. A class without a card of its own is checked
against the card of its nearest base class that has one, so a card for an abstract
base class covers its subclasses. Only object cards are checked: a role's calls come
from its players, and a module's functions (`- Kind: module`) are invisible to the
tracer, which records calls between objects. Discuss each
difference with the user: either the card or the code is wrong. The edge counts are also
a clue to control style: many different small requests from one class to an information
holder suggest centralised control.

The tracer only sees what the tests run, and reading a plain attribute isn't a call, so
it can't see "asks" of that kind.

## Diagrams

If the user wants a picture, draw a Mermaid `classDiagram` with the stereotype as an
annotation and dependencies on roles:

```mermaid
classDiagram
  class PlaceOrder
  <<coordinator>> PlaceOrder
  class PaymentGateway
  <<interfacer>> PaymentGateway
  PlaceOrder ..> PaymentGateway : charge
```
