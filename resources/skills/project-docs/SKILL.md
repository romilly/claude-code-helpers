---
name: "project-docs"
description: "Use when writing, restructuring or auditing a software project's README or documentation (GitHub Pages docs, tutorials, how-tos, reference, explanation)."
---

# Project documentation

Follow these rules when you create, restructure or review documentation for a software project.

## Core principles

Documentation follows the Divio documentation system (https://docs.divio.com/documentation-system/), which has four distinct types:

- **Tutorials**: learning-oriented. They take a newcomer through a working example.
- **How-to guides**: goal-oriented. They give the steps to solve a specific problem.
- **Reference**: information-oriented. It is an accurate, complete technical description.
- **Explanation**: understanding-oriented. It gives background, design decisions and context.

Keep the types separate. Don't mix explanation into tutorials or reference.

## Where documentation lives

- Most of the documentation is published on **GitHub Pages** and is easy to navigate.
- The documentation site links back to the project on GitHub.
- A **master documentation page** (`docs/index.md`) lists the relevant documents, grouped as Tutorials, How-to guides, Reference and Explanation, followed by an "Installation and development" group.
- The README stays in the repo as the front door. It links to the master page and to the key pages.

The simplest setup is GitHub Pages serving the `docs/` folder of the default branch, with the default Jekyll build. Relative links between `.md` files then work on the site. Don't add a static-site generator unless the user asks for one.

## README.md rules

- **Fits on one screen.** A reader should see the whole README in a browser window without scrolling. As a rough guide, keep it to about 40 rendered lines. If it's longer, move content onto Pages.
- **Starts with the need.** The opening describes the need or needs the project satisfies, and for whom.
- **Passes the 5–10 second test.** A casual reader can tell within 5–10 seconds whether the project might be useful to them.
- **Shows a picture early.** At least one small picture or diagram near the top illustrates what the project does. Use an existing screenshot or diagram if there is one. Otherwise create a simple SVG in `docs/images/`.
- **Links to quick tutorials where possible.** Link to two separate pages titled **Two Minute Tutorial** and **Five Minute Tutorial**. Never put tutorial content in the README itself.
- **Keeps installation short.** If installation takes more than a few lines to describe, put it on its own Installation page and link to it.
- **Never includes developer information.** Contributing, building, testing and architecture always go on a separate developer page.

## Workflow

1. **Understand the project.** Read the code, the existing README and the docs. Identify the need the project meets and who it is for. If that isn't clear from the repo, ask the user rather than guessing.
2. **Inventory the existing documentation.** Classify each piece as tutorial, how-to, reference or explanation. Flag pieces that mix types, and content that is in the wrong place, such as developer information or long installation instructions in the README.
3. **Plan the structure.** Propose the file layout and the master page grouping, and get the user's agreement before making large moves.
4. **Write or revise the documentation**, using the skeletons below.
5. **Verify.**
   - Run through each tutorial's steps where possible, and fix any steps that don't work.
   - Check that every link resolves, both in the repo and as it will appear on Pages.
   - Check the README against every rule above.
6. **Report.** Tell the user what changed, what you couldn't verify, and any setting they must change themselves, such as enabling GitHub Pages from `docs/` in the repo settings.

When the user asks only for an audit, carry out steps 1, 2 and 5 against the current documentation, then report the gaps as a short checklist. Don't make changes.

## README skeleton

```markdown
# Project name

One or two sentences: the need this project meets, and for whom.

![What it does](docs/images/overview.svg)

## Get started
- [Two Minute Tutorial](https://<user>.github.io/<project>/two-minute-tutorial)
- [Five Minute Tutorial](https://<user>.github.io/<project>/five-minute-tutorial)

## Install
`pip install ...`   (or: see [Installation](https://<user>.github.io/<project>/installation))

## Documentation
[Full documentation](https://<user>.github.io/<project>/) ·
[For developers](https://<user>.github.io/<project>/developers)
```

## Master documentation page skeleton (docs/index.md)

```markdown
# Project name documentation

[View the project on GitHub](https://github.com/<user>/<project>)

## Tutorials
- [Two Minute Tutorial](two-minute-tutorial.md)
- [Five Minute Tutorial](five-minute-tutorial.md)

## How-to guides
- ...

## Reference
- ...

## Explanation
- ...

## Installation and development
- [Installation](installation.md)
- [For developers](developers.md)
```

Every page on the site should link back to the master page and to the GitHub repo.