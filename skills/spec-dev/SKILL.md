---
name: spec-dev
description: >
  Use this skill whenever Harshul is starting a new project, feature, or tool and wants
  to work spec-first before writing code. Triggers include: "spec-driven development",
  "spec this out", "write a spec for X", "requirements for X", "let's plan X properly",
  "create the spec", "write requirements.md", "tasks.md", "spec.md", or any request
  to plan a project or feature before building. The output is a .spec-dev/ folder with
  requirements → spec → tasks. At the start, ask where to document (local or Notion);
  if Notion, publish the docs as separate sub-pages plus a task board on the given page.
---

# Spec-Driven Development Skill

## The Workflow

Think before you build. Every project starts with three documents in sequence.
No code until tasks.md is finalized.

```
.spec-dev/
├── requirements.md   ← What problem are we solving and for whom?
├── spec.md           ← How will we solve it? (decisions, architecture, scope)
└── tasks.md          ← What exactly needs to be built, in what order?
```

Drafting always happens locally in `.spec-dev/` for fast iteration. Where the
**finalized** docs live is Harshul's choice — ask up front (Step 0). Once all
three are signed off, they either stay local or get published to Notion.

---

## Step 0: Choose where to document (ask first)

Before writing anything, ask Harshul where the finalized spec docs should live:

> "Where should I document this spec dev — **local** (`.spec-dev/` folder only)
> or **Notion**? If Notion, paste the Notion page link and I'll create the
> requirements, design, and task board on that page."

**If local** → skip Notion publishing (Step 4). The three markdown files in
`.spec-dev/` are the source of truth.

**If Notion**:
- Ask for the **Notion page link** — the parent page everything hangs off of.
- Call `notion-fetch` on that link to confirm it resolves and grab its page ID.
- Drafting still happens locally in `.spec-dev/`. On sign-off, publish per Step 4:
  requirements and design/spec become **separate sub-pages** under the parent, and
  tasks become a **task board** (database) on that same page.
- After publishing, the Notion **task board is the source of truth for task
  status** — update it there as work progresses, not the local `tasks.md`.

Record the choice (and the Notion page link/ID) so later steps route correctly.

---

## Step 1: requirements.md

The "what and why" — no solutions yet.

```markdown
# Requirements: [Project/Feature Name]

## Problem Statement
[1-2 sentences: what is broken or missing, and for whom?]
[Be specific. "Engineers waste time X" is better than "the process is inefficient."]

## Goals
- [Goal 1 — measurable if possible]
- [Goal 2]
- [Goal 3]

## Non-Goals (explicitly out of scope)
- [Thing we are NOT building]
- [Edge case we are NOT handling in v1]

## Success Criteria
[How will we know this worked? What metrics, behaviors, or outcomes signal success?]

## Constraints
- [Technical constraint — e.g., "must work with existing Redis setup"]
- [Time constraint — e.g., "needs to ship before X"]
- [Resource constraint]

## Open Questions
- [Things we don't know yet that affect the design]
```

---

## Step 2: spec.md

The "how" — decisions made, architecture chosen, scope locked.
Only write this after requirements.md is stable.

```markdown
# Spec: [Project/Feature Name]

Status: Draft | In Review | Finalized
Last updated: [date]

## Summary
[2-3 sentences: what we're building and the core approach]

## Design Decisions

### Decision 1: [Topic]
**Options considered**: [A], [B], [C]
**Chosen**: [A]
**Why**: [Reasoning — tradeoffs made explicit]

### Decision 2: [Topic]
...

## Architecture / Approach

[Describe the system, flow, or implementation approach.
Use diagrams if helpful (ASCII or mermaid).
Be specific enough that someone else could implement it from this doc.]

## Data Model / Schema (if applicable)
[Tables, fields, types, relationships]

## API / Interface Design (if applicable)
[Endpoints, inputs, outputs, error states]

## Edge Cases and Error Handling
- [Edge case 1 → how handled]
- [Edge case 2 → how handled]

## What's Explicitly Not in v1
[Repeat non-goals from requirements + any new ones discovered during design]

## Dependencies
- [External service or library relied upon]
- [Internal system or team dependency]

## Open Questions (resolved)
- [Q from requirements.md] → [Answer]
```

---

## Step 3: tasks.md

The "what gets built, in what order" — atomic, actionable, sequenced.
Only write this after spec.md is finalized.

```markdown
# Tasks: [Project/Feature Name]

## Status
[ ] Not started  [x] In progress  [✓] Done

## Phase 1: [Phase name — e.g., "Foundation"]
- [ ] [Task 1 — specific enough to know when it's done]
- [ ] [Task 2]
- [ ] [Task 3]

## Phase 2: [Phase name — e.g., "Core feature"]
- [ ] [Task 4]
- [ ] [Task 5]

## Phase 3: [Phase name — e.g., "Testing + cleanup"]
- [ ] Write tests for [X]
- [ ] Update docs / README
- [ ] Code review
- [ ] Deploy / ship

## Blocked by
- [Task X is blocked by Y]

## Notes
- [Any sequencing rationale or implementation notes]
```

**Task quality bar**: Each task should be completable in one focused session (2-4 hours max).
If a task would take longer, break it down.

If Notion was chosen in Step 0, each `Phase` becomes the `Phase` select and each
checkbox becomes a row on the Notion task board (Step 4) — the checkbox legend
above maps directly to the board's `Status` values.

---

## Step 4: Publish to Notion (only if Notion was chosen in Step 0)

Skip this whole step if Harshul chose **local** in Step 0.

If **Notion** was chosen, once requirements, spec, and tasks are signed off,
publish everything onto the Notion **parent page** Harshul gave (the link from
Step 0). The layout on that page:

```
<parent page from Step 0>
├── Requirements     ← sub-page  (contents of requirements.md)
├── Design / Spec    ← sub-page  (contents of spec.md)
└── Tasks            ← task board / database  (rows from tasks.md, status tracked here)
```

**1. Requirements + Design as separate sub-pages**
- `notion-fetch` the parent page (from Step 0) to confirm the page ID.
- `notion-create-pages` with the parent as the destination, creating two child
  pages: **"Requirements"** (body = requirements.md) and **"Design / Spec"**
  (body = spec.md). Convert the markdown faithfully — keep headings and lists.

**2. Tasks as a task board on the same parent page**
- `notion-create-database` as a child of the parent page, titled **"Tasks"**,
  with these properties:
  - `Task` (title) — the task text
  - `Phase` (select) — the phase name from tasks.md (Phase 1, Phase 2, …)
  - `Status` (select) — `Not started` · `In progress` · `Done` · `Blocked`
  - `Notes` (text) — optional, for sequencing rationale / blockers
- Then `notion-create-pages` (one row per task) into that database, mapping each
  `tasks.md` checkbox to a row: `[ ]` → `Not started`, `[x]` → `In progress`,
  `[✓]` → `Done`; items under "Blocked by" → `Blocked`.

**3. Status is tracked in Notion from here on**
- The Notion task board is now the source of truth for task status. As work
  progresses, update rows with `notion-update-page` (flip `Status` to
  `In progress` / `Done`). Don't hand-maintain checkboxes in the local
  `tasks.md` in parallel — mention that the board is authoritative.

> If a Notion page/database from a previous run already exists on the parent,
> `notion-fetch` / `notion-search` first and update in place instead of creating
> duplicates.

**Optional cross-link**: if the project also belongs in a second-brain database
(a talk/paper → CFP DB, or a research project → Notes DB), also create that entry
per the `notion` routing skill and link it to the parent page. This is in
addition to — not a replacement for — the sub-pages + task board above.

---

## Workflow Summary

```
0. Choose location  →  local or Notion?  (if Notion, get the page link)
1. requirements.md  →  Harshul reviews  →  approved?
2. spec.md          →  Harshul reviews  →  approved?
3. tasks.md         →  Harshul reviews  →  approved?
4. Publish          →  if Notion: Requirements + Design sub-pages + Tasks board
5. Build            →  work through tasks phase by phase
                       (status tracked on the Notion task board if Notion)
```

Steps 1-3 can't be skipped. If requirements aren't clear, don't write the spec.
If the spec has open decisions, don't write tasks. The three docs force clarity
before code.
