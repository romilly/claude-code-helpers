# Two Minute Tutorial

In this tutorial you run a skill as a slash command and see it change how Claude Code
works. You need claude-code-helpers [installed](installation.md).

You'll use the `five-whys` skill, which finds the root cause of a bug you've already fixed.
It needs no code changes, so it's safe to try in any project.

## 1. Start Claude Code

Open a terminal in a project where you fixed a bug recently, and start Claude Code:

```bash
claude
```

## 2. Run the skill

Type:

```
/five-whys
```

Claude asks you to describe the defect. Describe it in a sentence or two, for example:
"The report showed yesterday's totals because the cache was never cleared."

## 3. Answer the whys

Claude asks "Why did this happen?", then "Why?" again about each answer. Keep answering.
After three to six rounds it stops at something systemic rather than a symptom.

## 4. Read the result

Claude summarises the chain of causes, puts the root cause in a category such as
**Missing guard** or **Knowledge gap**, and proposes one concrete change: a test to add, a
line for `CLAUDE.md`, or a short practice note. Accept, change or reject it.

## What you've seen

A skill is a set of instructions that Claude Code loads when you type its name, or when
your request matches its description. The [Five Minute Tutorial](five-minute-tutorial.md)
shows the skills and the global `CLAUDE.md` shaping new code.

---

[Documentation home](index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
