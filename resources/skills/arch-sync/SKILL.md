---
name: arch-sync
description: Read the architecture the code actually has, compare it with the intended hexagonal architecture and recorded decisions, and keep a short architecture record in .arch/ (overview, decisions, drift, next steps). Use when asked to sync, update, review or critique the architecture, after finishing a feature, or before planning one in a project that has .arch/.
---

# Architecture Sync

The idea comes from VibeArch (github.com/stigmergist/VibeArch): don't only impose an
architecture on the code, also read back the architecture the code has, keep it as a
small record in the repository, and use the gap to choose the next change.

Here the intended architecture is already known: the `hexagonal` skill, the global
CLAUDE.md and the project's own decisions. The record exists to show where the code
has drifted from it, and what to do next.

## Two sources of truth

- **The code** (everything outside `.arch/`) is the truth about what exists.
- **`.arch/decisions.md`**, with the `hexagonal` skill, is the truth about what is
  intended.
- A difference between them is drift. Record it in `drift.md`. Never resolve it by
  quietly editing a decision to match the code: either the code changes or the user
  records a new decision.

## The record

Four files in `.arch/` at the project root, committed with the code. Git history is the
change log; don't keep one.

| File | Holds |
| --- | --- |
| `overview.md` | What the system is for (one paragraph); the component diagram from the script; one line per component: its role (domain, port, adapter, application service, entry point) and what it's responsible for; the third-party table; the commit it was synced at |
| `decisions.md` | Numbered decisions: date, decision, why, status (`accepted` or `superseded by N`). Only decisions the user made or confirmed |
| `drift.md` | Open drift, each with evidence (`file:line`), which rule or decision it breaks, and the smallest fix. Then a short `## Resolved` list with the commit that resolved each |
| `next-steps.md` | At most five actions, ranked, each with the drift or risk it addresses |

Keep every file short enough to read in a minute. If `overview.md` passes about 150
lines, use a smaller depth for the diagram (see below).

## Sync

1. **Facts first.** From the project root, run:
   - `venv/bin/lint-imports` if the project has an import-linter contract;
   - `venv/bin/python <this-skill>/scripts/import_graph.py src <package>` for the
     component diagram and third-party imports (add `1` as a third argument for
     top-level components only, on larger projects).

   Use the script's output as the diagram in `overview.md`. Don't draw edges by hand.
2. **Read the code** for the facts the script can't give. Check each of these, and
   record any failure as drift:
   - **Domain purity:** no I/O in domain code, including the clock, randomness,
     environment variables, files, the network and logging that isn't through a port.
     A third-party import in a domain component (from the script's table) is drift
     unless a decision allows it (e.g. `attrs`).
   - **Ports:** ABCs; their signatures use domain types, not an adapter's (no
     `psycopg` rows, `Request` objects or ORM models in a port).
   - **Adapters:** translate and delegate. A business rule in an adapter or an entry
     point is drift: it belongs in the domain or an application service.
   - **Application services:** each use case has one, and entry points only call it.
   - **Errors:** each entry point catches what's left and logs it with a traceback;
     per-item loops live in application services; infrastructure failures are
     translated into the ports' own error types.
   - **Tests:** fakes live under `tests/adapters/`, not in `src/`; each real adapter has
     a contract test; no monkeypatching of dependencies.
   - **Trust boundaries:** where untrusted input enters (HTTP, files, messages), it is
     validated before it reaches the domain.
   - **Size:** a module or class that does unrelated things (more than one reason to
     change). Report it with the responsibilities you see.
3. **Compare with the record.** Read the existing `.arch/` files. For each open drift
   item: still true (keep it, update the evidence), resolved (move it to `## Resolved`
   with the commit), or no longer relevant (remove it and say why in your report). Add
   new drift.
4. **Re-rank `next-steps.md`.** Remove done or stale actions. Rank by what would hurt
   most if left: correctness and data loss first, then boundaries that are eroding,
   then the rest.
5. **Decisions.** Don't add or change a decision yourself. If the code shows a choice
   nobody recorded (a new adapter technology, a deliberate exception to a rule), list
   it in your report as a proposed decision for the user to accept or reject.
6. **Update `overview.md`**, including `Synced at <short hash>, <date>`.
7. **Report** to the user, before committing: new drift, resolved drift, the top next
   steps, and proposed decisions. Commit `.arch/` only with the user's approval, as
   `Architecture sync: <one line>`.

The first sync in a project creates the four files. Ask the user for the one-paragraph
purpose rather than inventing it, and propose (don't record) decisions for anything the
code shows was chosen deliberately.

## When planning or writing code

If `.arch/` exists, read `decisions.md` and `next-steps.md` before planning a feature,
and `drift.md` before changing a component it mentions. Don't add to a drift item in
passing; if a change would, say so and offer the smallest compliant alternative.

## Rules

- Evidence for every claim: a `file:line`, the script's output, or a check's output.
  If you can't point at it, it's an assumption: label it as one or leave it out.
- Don't invent components, flows or infrastructure the code doesn't show.
- Report only what affects correctness, the boundaries or the ability to change the
  code. Skip style and naming.
- Keep human-written text in the `.arch/` files unless it is now false; if it is, say so
  in your report rather than deleting it silently.
