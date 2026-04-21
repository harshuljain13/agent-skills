---
name: notion
description: >
  Use this skill whenever you need to know WHERE in Harshul's Notion to put something,
  or when routing any capture/documentation task to the right database. Triggers include:
  "add this to Notion", "where does this go in Notion", "log this", "track this",
  "document this in Notion", or any time you're about to create a Notion page and
  need to pick the right database. Also use when Harshul asks to add a task to a project.
  This is the master map — always consult before writing to Notion.
---

# Notion Second Brain — Master Routing Skill

Harshul's Notion is his second brain. Everything gets captured. Here's where things go.

---

## Database Map

### 1. CFP (Tech talks, Workshops and Papers)
**URL**: https://www.notion.so/hj1393/4132a63bb32a4d93a724aeb027f92077
**Collection ID**: `collection://767f10ea-c283-4294-8c86-0c618651ce5d`
**Use for**: Tech talk proposals, workshop proposals, demo proposals, tutorial proposals, CFP submissions, JOSS/paper submissions, grants, Linux Foundation applications

**Schema**:
- `Proposal` (title) — the talk/paper/workshop title
- `Program` (select) — conference or program name:
  `JOSS` · `Linux Foundation` · `Grant` · `Conference CFP` · `Other`
  · `ICML 2026` · `MCP Conference` · `AI Engineer Fair 2026`
  · `MLSys 2026` · `MLOPS World 2026` · `KubeCon2026`
- `Type` (multi-select) — `Talk` · `Workshop` · `Demo` · `Tutorial` · `Paper`
- `Status` — `To draft` → `Drafting` → `Pending submission` → `In review` → `Submitted` → `Accepted` / `Rejected` → `Delivered`
- `Deadline` (date) — submission deadline
- `Owner` (person) — assign to Harshul
- `Evidence` (relation) — link EB1A evidence once accepted

**Rule**: One entry per proposal. The page body holds the full abstract, outline, and speaker bio. Always set `Program`, `Type`, `Status`, and `Deadline` — these drive the Pipeline board view.

---

### 2. Notes: Courses + Tech Talks + Blogs + Papers + Books
**URL (all notes)**: https://www.notion.so/hj1393/244e2e4aacb480b9a012f6852ef8862c
**URL (substack/deep-dive view)**: https://www.notion.so/hj1393/2f7e2e4aacb48093a4a1f3c0446b7723
**Collection ID**: `collection://9883f279-86ea-4d45-a916-2fe9f0fc32ad`
**Use for**: System design deep dives, article notes, topic deep dives, Substack prep, course notes, book notes, paper reads, blog research

**Schema**:
- `Topic Name` (title) — what you're studying/writing about
- `Status` — `Todo` | `In progress` | `In Review` | `Done`
- `Tags` (multi-select) — pick from taxonomy below
- `subtitle` (text) — one-line description
- `URL` — source link if applicable
- `Personal projects` (relation) — link to a project if this feeds into one

**Status workflow**: Todo → In progress → In Review → Done

---

### Tag Taxonomy (Notes DB)

Pick the most specific tag(s). Don't over-tag — 2-3 max per note.

**Architecture / Systems** (purple):
`Software Architecture` · `# System Design` · `# Backend` · `# Databases` · `# Microservices` · `# Scalability` · `# Performance` · `# Caching` · `# Load balancers` · `# Read Consistency`

**ML / AI** (purple):
`# GenAI` · `# AI Engineering` · `# AI Internals` · `# MLInfra` · `# ML - Traditional` · `# ML - Recsys` · `# ML - Computer Vision` · `# AI Evals` · `# Feature Stores` · `# GraphRAG`

**Specific Tech** (green):
`# dynamoDB` · `# GFS` · `# Multi Threading` · `# Web Browsers` · `# Double Payments` · `# LLMs From Scratch` · `# Programming Language` · `# Frontend` · `Vector Databases`

**Content Type** (blue/yellow/gray):
`# substack` · `# Course` · `# Book` · `# Cohort`

**Source** (red):
`Arpit Bhayani` · `Addy Osmani` · `Alex xu` · `Twitter` · `Data Intensive Application`

---

## Routing Decision Table

| What you're doing | Database | Key fields to set |
|---|---|---|
| Submitting a talk to a conference | CFP DB | Program=conference, Type=Talk, Status=To draft, Deadline |
| Submitting a workshop proposal | CFP DB | Program=conference, Type=Workshop, Status=To draft, Deadline |
| Submitting a demo | CFP DB | Program=conference, Type=Demo, Status=To draft, Deadline |
| Submitting a paper (JOSS, ICML, MLSys…) | CFP DB | Program=journal/conf, Type=Paper, Status=To draft, Deadline |
| Applying for a grant or Linux Foundation program | CFP DB | Program=Grant or Linux Foundation, Type=Paper, Deadline |
| Writing a Substack draft or prep | Notes DB | Tags=`# substack`, Status=In progress |
| Deep diving a system design paper/article | Notes DB | Tags=`# System Design` + specific tech |
| Reading/summarizing a book | Notes DB | Tags=`# Book` + topic |
| Taking notes on a course/cohort | Notes DB | Tags=`# Course` or `# Cohort` |
| Prepping for a tech talk (research phase) | Notes DB | relevant tech tags |

---

## Rule: Notes → Tasks

Any entry in the Notes DB can also become a task in a Personal project:
1. Create the note entry in Notes DB
2. Set `Personal projects` relation to the relevant project
3. The note then appears in that project's task view

This is the bridge between "I want to learn X" and "I'm working on project Y."

---

## Notion MCP Tools Reference

When creating pages, use:
- `notion-create-pages` — to create new entries in either database
- `notion-update-page` — to update status, add tags, or edit content on existing pages
- `notion-fetch` — to look up existing entries before creating duplicates
- `notion-search` — to find related content before starting a new entry

Always fetch the database first if unsure whether an entry already exists.
