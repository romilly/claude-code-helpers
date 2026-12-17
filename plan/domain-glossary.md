# A domain glossary for the pipeline

Summary of a design discussion on 16 December 2026. A first version was written on
17 December 2026; it hasn't been tried on a real project yet.

## The idea

Claude and the developer (or BA) build a glossary of the business domain together. It is
one Markdown file with a table of contents linking to a definition of each term, and the
definitions link to each other. It gives Claude and the developer a shared vocabulary,
and it keeps the names of classes, methods and tests in the domain's language.

This is Evans's *ubiquitous language* from domain-driven design. It suits agents
especially well: each subagent starts cold and picks its own synonyms, so one writes
`Customer`, the next `Client`, and the tests say `Account`. A glossary that every
agent reads first fixes that at the source.

## Decisions so far

- **Business domain only.** The method's own terms are already defined in
  `resources/skills/rdd/references/rdd-vocabulary.md`, and design objects such as
  coordinators get CRC cards with a purpose line, so the glossary does not cover them.
- **Location.** `design/glossary.md` in the project being built, next to `design/crc/`,
  using the same anchor-linking convention as the cards (`[Booking](#booking)`).
  GitHub-style heading anchors give the table of contents and cross-links with no
  tooling.
- **Positive wording for preferred terms.** LLMs sometimes ignore "not", so each entry
  states its preferred term positively: "Always use *Booking* instead of
  *Reservation*, *Order* or *Slot*." Put this rule in the glossary's header so every
  entry follows it.
- **Plan for several bounded contexts.** A word like "Account" can mean different things
  in billing and in authentication. Use a section (or a file) per context when that
  happens.
- **Keep it small enough to read whole.** Every agent should be able to read all of it.

## Where it fits

In the `rdd` skill's process:

- **Step 1, design story:** read the glossary first, and add any new terms the story
  brings up, with the user.
- **Step 2, candidates:** candidate names come from glossary terms. A candidate with no
  matching term prompts a choice: add the term (with the user), or confirm that it is a
  pure design object.
- **Step 3, cards:** each card's Purpose line links to its glossary entry, e.g.
  "A [Booking](../glossary.md#booking) is an information holder that ...".
  Responsibilities' strong verbs can draw on the glossary's verbs.

In the `tdd-pipeline` skill:

- **Before the first cycle:** the test list is already named in domain language; the
  glossary makes that checkable rather than a matter of taste. The pipeline agrees new
  terms itself, along with the use case, because it uses the `rdd` skill only when the
  object design isn't obvious.
- **Red and green:** the test writer and the implementer read the glossary before they
  name anything. The test writer matters most, because it names things first.
- **Refactoring:** when a name changes in the code, the glossary changes in the same
  commit. A stale glossary is worse than none.

## Enforcement

`spec-reviewer` flags any identifier that uses a listed alternative, and proposes terms the
glossary lacks. It is the one exception to the reviewers' rule of leaving names alone;
`hex-reviewer` still skips naming. If that proves unreliable, add a script check in the
style of `trace_collaborations.py`'s comparison with the cards. Not needed yet.

## Next steps

1. Try it on a real project. Look for synonyms that get past the test writer, and
   whether `spec-reviewer` catches them.
2. Decide from that whether a scripted check is worth adding.
