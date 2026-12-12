<!--
author:   Romilly Cocking
email:    
version:  0.1.0
language: en
narrator: UK English Male

comment:  A practical course on building Skills for Claude — from planning through testing to distribution. Based on Anthropic's Complete Guide to Building Skills for Claude.

link:     https://cdn.jsdelivr.net/chartist.js/latest/chartist.min.css

-->

# Building Skills for Claude

Welcome to this interactive course on building **Skills** for Claude.

By the end of this course you will be able to plan, build, test and distribute a working Claude Skill in a single sitting.

> **What is a Skill?**
>
> A skill is a folder containing instructions — packaged as Markdown — that teaches Claude how to handle specific tasks or workflows.
> Instead of re-explaining your preferences in every conversation, you teach Claude once and benefit every time.

---

**What you'll learn:**

1. What a Skill is and why it matters
2. How to plan and structure a Skill
3. How to write effective frontmatter and instructions
4. How to test and iterate
5. How to distribute and share your Skill

---

**Prerequisites:** Basic familiarity with Markdown and using Claude.

## What is a Skill?

A Skill is simply a **folder** that you upload to Claude. At its heart is a single required file — `SKILL.md` — written in Markdown with YAML frontmatter.

Think of it this way: instead of writing the same detailed prompt every time you want Claude to follow a particular workflow, you write it *once* as a Skill. Claude then loads those instructions automatically whenever the task comes up.

### Folder Structure

Every Skill follows the same basic layout:

```text
your-skill-name/
├── SKILL.md          ← Required: main instructions
├── scripts/          ← Optional: executable code
│   ├── process_data.py
│   └── validate.sh
├── references/       ← Optional: extra documentation
│   └── api-guide.md
└── assets/           ← Optional: templates, fonts, icons
    └── report-template.md
```

The only **required** file is `SKILL.md`. Everything else is there if you need it.

### Quiz: Skill Basics

What is the one required file in a Skill folder?

    [[ SKILL.md ]]

Which of the following are valid optional sub-folders? (Select all that apply.)

    [[X]] scripts/
    [[X]] references/
    [[ ]] modules/
    [[X]] assets/
    [[ ]] plugins/
    ***********************************************

    The three optional sub-folders are `scripts/`, `references/`, and `assets/`. There is no `modules/` or `plugins/` convention in the Skill format.

    ***********************************************

## Core Design Principles

Skills are built around three key principles. Understanding these will help you make good design decisions.

### Progressive Disclosure

Claude doesn't load your entire Skill all at once. Instead, it uses a **three-level system** to minimise token usage:

```text  Three-level progressive disclosure

  Level 1                Level 2               Level 3
  ───────────────        ──────────────        ──────────────
  YAML frontmatter  ──▶  SKILL.md body    ──▶  Linked files
  (always loaded)        (loaded when          (discovered
                          relevant)             as needed)
```

| Level | What is loaded | When |
|-------|---------------|------|
| **1** | YAML frontmatter | Always — part of Claude's system prompt |
| **2** | SKILL.md body | When Claude thinks the Skill is relevant |
| **3** | Linked files in `references/`, `scripts/`, etc. | Only when specifically needed |

This means your **frontmatter** is the most important part of the Skill — it's what Claude reads every single time to decide whether to load the rest.

### Composability

Claude can load **multiple skills simultaneously**. Your Skill should work well alongside others and not assume it's the only capability available. Keep your Skill focused on a single responsibility.

### Portability

Skills work identically across Claude.ai, Claude Code, and the API. Create a Skill once and it works on all surfaces without modification, provided the environment supports any dependencies the Skill requires.

### Quiz: Design Principles

Which level of progressive disclosure is always loaded?

    [( )] SKILL.md body
    [(X)] YAML frontmatter
    [( )] Linked reference files

What does the **composability** principle mean for Skill design?

    [( )] Each Skill should contain every capability the user might need
    [(X)] Each Skill should work well alongside other Skills
    [( )] Skills can only run one at a time

## Planning Your Skill

Before writing any code or Markdown, start by identifying **2–3 concrete use cases** your Skill should enable.

### Defining a Use Case

A good use case definition looks like this:

> **Use Case: Weekly Report Generation**
>
> **Trigger:** User says "generate weekly report" or "create status update"
>
> **Steps:**
>
> 1. Gather data from the user
> 2. Apply standard report template
> 3. Generate formatted document with charts
>
> **Result:** A polished weekly report document

Ask yourself four questions:

1. What does the user want to **accomplish**?
2. What **multi-step workflows** does this require?
3. Which **tools** are needed (Claude's built-in capabilities)?
4. What **domain knowledge** or best practices should be embedded?

### Use Case Categories

Anthropic identifies two main categories for standalone Skills (excluding MCP-specific workflows):

**Category 1: Document & Asset Creation**

These Skills create consistent, high-quality output — documents, presentations, apps, designs, code.

Key techniques include embedded style guides, template structures, and quality checklists before finalising.

**Category 2: Workflow Automation**

These Skills guide multi-step processes that benefit from consistent methodology.

Key techniques include step-by-step workflows with validation gates, templates for common structures, and iterative refinement loops.

### Quiz: Planning

How many concrete use cases should you identify before building a Skill?

    [(X)] 2–3
    [( )] 5–10
    [( )] As many as possible
    [( )] Just 1
    ***********************************************

    Starting with 2–3 use cases keeps you focused without being too narrow. You can always add more later.

    ***********************************************

Which category would a "slide deck generator with brand guidelines" fall under?

    [(X)] Document & Asset Creation
    [( )] Workflow Automation

## Technical Requirements

Getting the technical details right is essential — small mistakes in naming or formatting can prevent your Skill from loading at all.

### Critical Naming Rules

| Rule | Correct | Wrong |
|------|---------|-------|
| SKILL.md is case-sensitive | `SKILL.md` | `skill.md`, `SKILL.MD` |
| Folder uses kebab-case | `report-generator` | `Report Generator`, `report_generator` |
| No README.md inside Skill folder | *(omit it)* | `README.md` |
| No reserved words in name | `my-assistant` | `claude-helper`, `anthropic-tool` |

### YAML Frontmatter

The frontmatter is the **most important part** of your Skill. It determines when Claude will load your Skill.

Here is the minimal required format:

```yaml
---
name: your-skill-name
description: What it does. Use when user asks to [specific phrases].
---
```

The two required fields:

**`name`** — must be kebab-case, no spaces or capitals, must match the folder name.

**`description`** — must include both *what* the Skill does and *when* to use it. Under 1024 characters. No XML angle brackets (`<` or `>`).

Optional fields include `license`, `compatibility`, and `metadata` (for author, version, etc.).

### Security Restrictions

There are some absolute restrictions on frontmatter content:

- **No XML angle brackets** (`<` or `>`) — because frontmatter appears in Claude's system prompt
- **No "claude" or "anthropic" in the Skill name** — these are reserved

### Quiz: Technical Requirements

Which of these Skill names are valid? (Select all that apply.)

    [[X]] data-analyzer
    [[ ]] Data Analyzer
    [[ ]] data_analyzer
    [[X]] my-report-skill
    [[ ]] claude-assistant
    ***********************************************

    Valid names use kebab-case only, with no spaces, underscores, or capitals. The name `claude-assistant` is invalid because "claude" is a reserved word.

    ***********************************************

What must the `description` field include?

    [[X]] What the Skill does
    [[X]] When to use it (trigger conditions)
    [[ ]] A complete API reference
    [[ ]] The author's email address

## Writing Effective Descriptions

The description field is arguably the most important piece of text in your entire Skill. It determines whether Claude loads your Skill or ignores it.

### Description Structure

Follow this pattern:

```text
[What it does] + [When to use it] + [Key capabilities]
```

### Good vs Bad Descriptions

Here are examples to illustrate the difference:

**Good descriptions:**

> Analyzes uploaded CSV files and generates statistical reports with visualisations. Use when user uploads .csv files, asks for "data analysis", "statistical summary", or "chart from data".

> End-to-end customer onboarding workflow. Handles account creation, initial configuration, and welcome documentation. Use when user says "onboard new customer" or "set up new account".

**Bad descriptions:**

> Helps with projects.

*(Too vague — Claude can't tell when to load this.)*

> Creates sophisticated multi-page documentation systems.

*(Missing triggers — when should Claude use this?)*

> Implements the Project entity model with hierarchical relationships.

*(Too technical, no user-facing trigger phrases.)*

### Quiz: Descriptions

Which description would work best?

    [( )] "Helps with spreadsheets."
    [( )] "Implements recursive data transformation pipelines for tabular data."
    [(X)] "Converts messy CSV data into clean, formatted Excel spreadsheets. Use when user says 'clean up this data', 'fix my spreadsheet', or uploads a .csv file."
    ***********************************************

    The third option includes what it does, when to use it, and specific trigger phrases the user might say. This gives Claude the best signal for when to load the Skill.

    ***********************************************

## Writing Skill Instructions

After the frontmatter, the body of `SKILL.md` contains the actual instructions Claude will follow.

### Recommended Structure

A well-structured Skill body typically follows this pattern:

```markdown
---
name: your-skill
description: [What and when]
---

# Your Skill Name

## Instructions

### Step 1: [First Major Step]
Clear explanation of what happens.

Expected output: [describe what success looks like]

### Step 2: [Second Major Step]
...

## Examples

**Example 1: [common scenario]**

User says: "Set up a new marketing report"

Actions:
1. Gather report parameters
2. Apply template
3. Generate formatted output

Result: Polished report ready for download

## Troubleshooting

**Error: [Common error message]**
Cause: [Why it happens]
Solution: [How to fix]
```

### Best Practices

**Be specific and actionable:**

Good:

> Run `python scripts/validate.py --input {filename}` to check data format. If validation fails, common issues include missing required fields or invalid date formats (use YYYY-MM-DD).

Bad:

> Validate the data before proceeding.

**Include error handling** — tell Claude what to do when things go wrong.

**Reference bundled resources clearly** — if your Skill includes reference files, tell Claude exactly when and how to use them.

**Use progressive disclosure** — keep `SKILL.md` focused on core instructions. Move detailed documentation to `references/` and link to it.

**Keep it concise** — aim for under 5,000 words in `SKILL.md`. If you need more detail, use the `references/` folder.

### Quiz: Writing Instructions

What is the recommended maximum length for SKILL.md?

    [( )] 500 words
    [( )] 1,000 words
    [(X)] 5,000 words
    [( )] No limit

Which instruction style is better?

    [( )] "Make sure to validate things properly."
    [(X)] "Before calling create_project, verify: project name is non-empty, at least one team member is assigned, and start date is not in the past."
    ***********************************************

    Specific, actionable instructions give Claude clear criteria to check. Vague instructions like "validate things properly" leave too much to interpretation.

    ***********************************************

## Testing Your Skill

Skills can be tested at varying levels of rigour. The right level depends on how widely your Skill will be used.

### Three Testing Approaches

1. **Manual testing in Claude.ai** — Run queries directly and observe behaviour. Fast iteration, no setup required.
2. **Scripted testing in Claude Code** — Automate test cases for repeatable validation.
3. **Programmatic testing via the Skills API** — Build evaluation suites for systematic testing.

### Pro Tip: Start Small

> **Iterate on a single challenging task until Claude succeeds, then extract the winning approach into a Skill.**
>
> This leverages Claude's in-context learning and provides faster signal than broad testing. Once you have a working foundation, expand to multiple test cases for coverage.

### Three Testing Areas

**1. Triggering Tests**

Does your Skill load at the right times?

```text
Should trigger:
✅ "Help me generate a weekly report"
✅ "Create a status update for the team"
✅ "I need a formatted project summary"

Should NOT trigger:
❌ "What's the weather today?"
❌ "Help me write Python code"
❌ "Create a spreadsheet"  (unless your Skill handles that)
```

**2. Functional Tests**

Does the Skill produce correct outputs? Check that valid outputs are generated, error handling works, and edge cases are covered.

**3. Performance Comparison**

Compare the same task with and without the Skill:

| Metric | Without Skill | With Skill |
|--------|:------------:|:---------:|
| Back-and-forth messages | ~15 | ~2 |
| Failed API calls | ~3 | 0 |
| Token consumption | ~12,000 | ~6,000 |

### Iteration Signals

After initial testing, watch for these signals:

**Undertriggering** — the Skill doesn't load when it should. Fix: add more detail and keywords to the description.

**Overtriggering** — the Skill loads for unrelated queries. Fix: add negative triggers, be more specific about scope.

**Execution issues** — inconsistent results or user corrections needed. Fix: improve instructions, add error handling.

### Quiz: Testing

What is the recommended approach for starting Skill development?

    [( )] Write comprehensive test suites first
    [(X)] Iterate on a single challenging task until Claude succeeds
    [( )] Test across all possible inputs immediately
    [( )] Skip testing and publish
    ***********************************************

    Starting with one challenging task and iterating gives you the fastest feedback loop. Once the approach works, extract it into the Skill and then expand testing.

    ***********************************************

If your Skill loads for queries it shouldn't handle, what is that called?

    [( )] Undertriggering
    [(X)] Overtriggering
    [( )] Execution failure

## Distribution and Sharing

Once your Skill is working, you'll want to share it — with yourself across devices, with your team, or with the community.

### Installation Methods

There are several ways to install a Skill:

| Method | How |
|--------|-----|
| **Claude.ai** | Settings → Capabilities → Skills → Upload .zip |
| **Claude Code** | Place in the skills directory |
| **Organisation** | Admin deploys workspace-wide |
| **API** | `/v1/skills` endpoint |

### Hosting on GitHub

The recommended approach for sharing Skills publicly:

1. **Create a public repo** with a clear README (this README is for *humans* visiting the repo — the Skill folder itself should not contain a README.md)
2. **Include example usage** with screenshots
3. **Provide an installation guide** explaining how to download, zip, and upload

### Positioning Your Skill

When describing your Skill to potential users, focus on **outcomes** not features:

Good:

> "The Report Generator skill enables teams to produce polished weekly reports in seconds — including charts, summaries, and action items — instead of spending an hour on manual formatting."

Bad:

> "The Report Generator skill is a folder containing YAML frontmatter and Markdown instructions that generates documents."

### Skills as an Open Standard

Skills are published as an open standard. Like other open protocols, the goal is portability across tools and platforms — the same Skill should work whether you're using Claude or other AI platforms that adopt the format.

### Quiz: Distribution

Where do you upload a Skill in Claude.ai?

    [( )] Settings → Extensions → Upload
    [(X)] Settings → Capabilities → Skills → Upload
    [( )] File → Import → Skill
    [( )] Just paste the SKILL.md content into a chat

Should your Skill folder contain a README.md?

    [( )] Yes, always include one
    [(X)] No — put documentation in SKILL.md or references/
    ***********************************************

    The Skill folder should not contain a README.md. All documentation goes in SKILL.md or the `references/` sub-folder. If you host on GitHub, the repo-level README (outside the Skill folder) is for human visitors.

    ***********************************************

## Patterns That Work

These patterns have emerged from Skills created by early adopters and internal teams at Anthropic. They represent common approaches that work well across different use cases.

### Pattern 1: Sequential Workflow Orchestration

Use this when your users need **multi-step processes in a specific order**.

```text
Step 1: Gather Requirements
   │
   ▼
Step 2: Validate Inputs
   │
   ▼
Step 3: Generate Output
   │
   ▼
Step 4: Quality Check
   │
   ▼
Step 5: Deliver Result
```

Key techniques: explicit step ordering, dependencies between steps, validation at each stage, and rollback instructions for failures.

### Pattern 2: Iterative Refinement

Use this when **output quality improves with iteration**.

```text
  ┌─────────────────────────────────────┐
  │                                     │
  ▼                                     │
Draft  ──▶  Validate  ──▶  Refine  ────┘
                              │
                         Quality OK?
                              │
                              ▼
                          Finalise
```

Key techniques: explicit quality criteria, validation scripts, iterative improvement loops, and knowing when to stop.

### Pattern 3: Context-Aware Tool Selection

Use this when the **same outcome can be achieved with different tools** depending on context.

The Skill contains a decision tree that evaluates the input and routes to the appropriate approach. Key techniques include clear decision criteria, fallback options, and transparency about why a particular choice was made.

### Pattern 4: Domain-Specific Intelligence

Use this when your Skill adds **specialised knowledge** beyond simple tool access.

The Skill embeds domain expertise — compliance rules, best practices, industry standards — and applies them as part of the workflow. Key techniques include compliance checks before action, comprehensive audit trails, and clear governance.

### Quiz: Patterns

Which pattern would you use for a Skill that generates a report, then checks it against a quality rubric, and revises it until it passes?

    [( )] Sequential Workflow Orchestration
    [(X)] Iterative Refinement
    [( )] Context-Aware Tool Selection
    [( )] Domain-Specific Intelligence

Which pattern is best when the same task might need different approaches depending on input type?

    [( )] Sequential Workflow Orchestration
    [( )] Iterative Refinement
    [(X)] Context-Aware Tool Selection
    [( )] Domain-Specific Intelligence

## Troubleshooting

Here are the most common problems and how to fix them.

### Skill Won't Upload

| Error | Cause | Solution |
|-------|-------|----------|
| "Could not find SKILL.md" | Wrong filename | Rename to exactly `SKILL.md` (case-sensitive) |
| "Invalid frontmatter" | YAML formatting issue | Check for `---` delimiters and proper quoting |
| "Invalid skill name" | Spaces or capitals in name | Use kebab-case: `my-skill-name` |

### Skill Doesn't Trigger

If your Skill never loads automatically, the description is likely too vague or missing trigger phrases.

**Quick fix:** Ask Claude — *"When would you use the [skill name] skill?"* Claude will quote the description back to you. Adjust based on what's missing.

### Instructions Not Followed

Common causes and fixes:

1. **Too verbose** — Keep instructions concise. Use numbered steps, not long paragraphs.
2. **Critical instructions buried** — Put the most important instructions at the top.
3. **Ambiguous language** — Replace "validate things properly" with specific criteria.
4. **Use scripts for critical checks** — Code is deterministic; language interpretation isn't.

### Large Context Issues

If your Skill seems slow or responses are degraded:

- Keep `SKILL.md` under 5,000 words
- Move detailed docs to `references/`
- Evaluate whether you have too many Skills enabled simultaneously (more than 20–50)

### Quiz: Troubleshooting

Your Skill uploads fine but Claude never loads it automatically. What should you check first?

    [( )] The scripts/ folder
    [(X)] The description field in the frontmatter
    [( )] The file encoding
    [( )] The assets/ folder
    ***********************************************

    The description is what Claude reads to decide whether to load a Skill. If it's too vague or missing trigger phrases, Claude won't know when your Skill is relevant.

    ***********************************************

Claude loads your Skill but doesn't follow the key instructions. What is the MOST reliable fix?

    [( )] Make the instructions longer and more detailed
    [( )] Add "IMPORTANT" in capital letters
    [(X)] Use a validation script for critical checks
    [( )] Repeat the instructions three times
    ***********************************************

    Code is deterministic — language interpretation isn't. For critical validations, bundling a script that performs checks programmatically is more reliable than relying on language instructions alone.

    ***********************************************

## Quick Reference Checklist

Use this checklist when building your next Skill.

### Before You Start

- [ ] Identified 2–3 concrete use cases
- [ ] Tools identified (built-in capabilities)
- [ ] Reviewed example Skills
- [ ] Planned folder structure

### During Development

- [ ] Folder named in kebab-case
- [ ] `SKILL.md` file exists (exact spelling)
- [ ] YAML frontmatter has `---` delimiters
- [ ] `name` field: kebab-case, no spaces, no capitals
- [ ] `description` includes WHAT and WHEN
- [ ] No XML tags (`<` `>`) anywhere in frontmatter
- [ ] Instructions are clear and actionable
- [ ] Error handling included
- [ ] Examples provided

### Before Upload

- [ ] Tested triggering on obvious tasks
- [ ] Tested triggering on paraphrased requests
- [ ] Verified doesn't trigger on unrelated topics
- [ ] Functional tests pass
- [ ] Compressed as `.zip` file

### After Upload

- [ ] Tested in real conversations
- [ ] Monitored for under/over-triggering
- [ ] Collected user feedback
- [ ] Iterated on description and instructions

## Course Summary

Congratulations! You've covered the essentials of building Skills for Claude.

**Key takeaways:**

1. A Skill is a folder with a required `SKILL.md` file containing YAML frontmatter and Markdown instructions.

2. The **description field** is the most important part — it determines when Claude loads your Skill.

3. Follow **progressive disclosure**: keep frontmatter tight, put core instructions in the SKILL.md body, and move detail to `references/`.

4. **Test iteratively**: start with one hard task, get it working, then expand.

5. **Name things carefully**: kebab-case only, no reserved words, exact filename spelling.

6. **Four patterns** cover most use cases: sequential workflows, iterative refinement, context-aware selection, and domain-specific intelligence.

> **Next steps:**
>
> Try building your first Skill! Use Claude's built-in **skill-creator** to get started:
>
> *"Use the skill-creator skill to help me build a skill for [your use case]"*
>
> You should be able to build and test a functional Skill in 15–30 minutes.

### Final Quiz

A Skill's YAML frontmatter must include which two fields?

    [[X]] name
    [[ ]] license
    [[X]] description
    [[ ]] version
    [[ ]] author

Put these steps in the right order for building a Skill:

    [[1]] Identify 2–3 use cases
    [[2]] Write the YAML frontmatter
    [[3]] Write the SKILL.md instructions
    [[4]] Test triggering behaviour
    [[5]] Upload and iterate

What is the maximum recommended description length?

    [( )] 256 characters
    [(X)] 1024 characters
    [( )] 2048 characters
    [( )] No limit

---

[Documentation home](../index.md) · [Project on GitHub](https://github.com/romilly/claude-code-helpers)
