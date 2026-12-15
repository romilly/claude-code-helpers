# Credits

These instructions build on other people's ideas and work.

## Books and methods

- **Steve Freeman and Nat Pryce**,
  [*Growing Object-Oriented Software, Guided by Tests*](https://www.amazon.co.uk/Growing-Object-Oriented-Software-Guided-Signature/dp/0321503627)
  (GOOS): the overall process, walking skeletons, and test data builders (the `builders`
  skill).
- **Hamcrest**, created by Joe Walnes, Nat Pryce and Steve Freeman, and its Python port
  [PyHamcrest](https://github.com/hamcrest/PyHamcrest): the testing style and the
  `matchers` skill.
- **Alistair Cockburn**: hexagonal architecture (ports and adapters), the walking skeleton,
  and the use case format in the `hexagonal` skill. His recent books are
  [*Hexagonal Architecture Explained*](https://www.amazon.co.uk/s?k=9798998586200) (with Juan
  Manuel Garrido de Paz),
  [*The Mini-Book on Use Cases*](https://www.amazon.co.uk/s?k=9798998586231) and
  [*Unifying User Stories, Use Cases, and Story Maps*](https://www.amazon.co.uk/s?k=9798998586255).
- **Martin Fowler**, [*Refactoring*](https://refactoring.com/catalog/): the catalogue that
  `references/smells.md` in the `refactoring` skill points to.
- **Rebecca Wirfs-Brock and Alan McKean**,
  [*Object Design: Roles, Responsibilities, and Collaborations*](https://www.amazon.co.uk/s?k=9780201379433):
  responsibility-driven design, role stereotypes, control styles and trust regions, in
  the `rdd` skill.
- **Kent Beck and Ward Cunningham**,
  [A Laboratory for Teaching Object-Oriented Thinking](https://c2.com/doc/oopsla89/paper.html)
  (OOPSLA 1989): CRC cards.
- **Michael Feathers**, *Working Effectively with Legacy Code*: characterization tests,
  used to pin behaviour before planned refactoring.
- **Sakichi Toyoda** and the Toyota Production System: the Five Whys, in the `five-whys`
  skill.
- **Kent Beck**: test-driven development, and the Canon TDD that the pipeline's test list
  follows.
- **James Grenning**: the ZOMBIES checklist used in the pipeline's planning.

## People

- **Joe Walnes**, who introduced me to the idea of a Two Minute Tutorial and a Five Minute
  Tutorial, which this documentation and the `project-docs` skill use.

## Projects and articles

- **Paul Hammond's [dotfiles](https://github.com/citypaul/.dotfiles)**: the testing
  principles in the global `CLAUDE.md`, in particular "test behaviour, not
  implementation" and testing through public interfaces.
- **[HTTP4py](https://www.http4py.org/)** (David Denton): the Type Annotations section of
  the global `CLAUDE.md`, adapted from HTTP4py's `CLAUDE.md`.
- **Real Python**,
  [How to Refactor Python Code With an AI Agent](https://realpython.com/ai-refactor-python/):
  the diagnose, pin, baseline and apply workflow in the `refactoring` skill.
- **Jon Reid's [TDDSkill](https://github.com/jonreid/TDDSkill)**: the test list, ZOMBIES
  check, predicted failures and simplify step in the TDD pipeline.
- **Matt Pocock's [skills](https://github.com/mattpocock/skills)**: agreeing seams first,
  the tautological-test check and the separate spec reviewer in the TDD pipeline.
- **[VibeArch](https://github.com/stigmergist/VibeArch)** (stigmergist): the idea behind
  the `arch-sync` skill, of reading the architecture back from the code into a living
  record and using the drift to choose the next change.
- **Anthropic's guide to building skills for Claude**: the basis of the
  [Building Skills for Claude](../course/building-skills-for-claude.md) course.
- **The [Divio documentation system](https://docs.divio.com/documentation-system/)**: the
  structure of this documentation and the `project-docs` skill.

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
