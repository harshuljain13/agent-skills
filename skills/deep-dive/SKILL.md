---
name: deep-dive
description: >
  Use this skill whenever Harshul wants to do a deep dive on a system design topic,
  article, paper, technical concept, or prepare a Substack post — and capture it in
  Notion. Triggers include: "deep dive on X", "let's understand X", "summarize this
  paper/article", "system design of X", "substack prep on X", "notes on X", "I'm
  reading about X", "research X for me", "topic deep dive", or any request to study,
  summarize, or write about a technical topic that should be captured in the second brain.
  Always creates or updates an entry in the Notes DB.
---

# Deep Dive Skill

## Notion Database

**DB**: Notes: Courses + Tech Talks + Blogs + Papers + Books
**URL**: https://www.notion.so/hj1393/244e2e4aacb480b9a012f6852ef8862c
**Substack view**: https://www.notion.so/hj1393/2f7e2e4aacb48093a4a1f3c0446b7723
**Collection ID**: `collection://9883f279-86ea-4d45-a916-2fe9f0fc32ad`

**Properties**:
- `Topic Name` — title of the note/dive
- `Status` — start at `Todo`, move to `In progress` when Harshul begins, `Done` when captured
- `Tags` — pick 2–3 from the taxonomy below
- `subtitle` — one-line summary of what this note is about
- `URL` — source link (paper, article, video)
- `Personal projects` — link to a project if this feeds into one

---

## Tag Taxonomy — Pick the Best Fit

**Architecture / Systems**:
`# System Design` · `# Backend` · `# Databases` · `# Microservices` · `# Scalability`
`# Performance` · `# Caching` · `# Load balancers` · `# Read Consistency`
`Software Architecture` · `# Multi Threading` · `# Web Browsers`

**ML / AI**:
`# GenAI` · `# AI Engineering` · `# AI Internals` · `# MLInfra` · `# Feature Stores`
`# ML - Traditional` · `# ML - Recsys` · `# ML - Computer Vision` · `# AI Evals`
`# GraphRAG` · `# LLMs From Scratch` · `Vector Databases`

**Specific Tech**:
`# dynamoDB` · `# GFS` · `# Double Payments` · `# Evals` · `# Programming Language`
`# Frontend` · `Database Deletes` · `Schema` · `Encoding` · `Evolution`

**Content Type**:
`# substack` · `# Course` · `# Book` · `# Cohort`

**Source** (use when material is from a known creator):
`Arpit Bhayani` · `Addy Osmani` · `Alex xu` · `Twitter` · `Data Intensive Application`

---

## Task 1: System Design / Article Deep Dive

When Harshul says "deep dive on X" or shares a paper/article to analyze:

### Step 1 — Check if it already exists
Search the Notes DB for the topic before creating a duplicate.

### Step 2 — Produce the deep dive content

Structure for a system design deep dive:
```
## [Topic Name]
*subtitle: one-line description*

### Why it matters
[2-3 sentences: what problem this solves, who needs it]

### How it works — core mechanism
[The actual technical explanation. Be specific. No hand-waving.]

### Key design decisions
[The non-obvious choices. Why X over Y. What was sacrificed.]

### Real-world examples
[Named systems, companies, papers that implement this]

### Tradeoffs / failure modes
[What breaks, when, and why. This is the most valuable part.]

### Connection to Harshul's work
[How this maps to his experience at Audible, AgentShip, or his Substack]

### Further reading
[2-3 specific links, not generic "Google it"]
```

### Step 3 — Create Notion entry
Use `notion-create-pages` with:
- `Topic Name`: [topic]
- `Status`: `Todo` (or `In progress` if Harshul is actively working on it)
- `Tags`: [2-3 most relevant from taxonomy]
- `subtitle`: one-liner
- `URL`: source if applicable
- Body: the deep dive content above

---

## Task 2: Substack Prep

When Harshul is prepping a Substack post:

### Step 1 — Frame the piece
Answer before writing anything:
- **What's the one insight?** (If you can't state it in one sentence, the piece isn't ready)
- **Who is this for?** (ML engineers? Generalist engineers? Engineering managers?)
- **What do they walk away believing that they didn't before?**

### Step 2 — Structure the draft

Harshul's Substack style: grounded in production experience, specific numbers, honest
about tradeoffs. Never generic. The "here's what actually happened" structure:

```
## [Title — should hint at the insight, not just the topic]

**Hook** (1-2 paragraphs):
Real story or concrete problem. Make the reader feel they've been in this situation.
Not "today I want to talk about X." Start with the thing that happened.

**The insight / mechanism** (core, 40% of the post):
Explain the technical mechanism clearly. Use specific examples.
If there's a system, draw or describe it.
Show the non-obvious part — the thing most tutorials skip.

**Proof / what we did** (30% of the post):
What Harshul's team actually did. Real numbers. Real outcomes.
"We went from X to Y. Here's the specific change."

**What this means for you** (20% of the post):
Generalized takeaway. Concrete and actionable.
3 rules or 1 framework they can apply immediately.

**Close** (brief):
What to do next. Link, repo, or follow-up question.
```

### Step 3 — Create Notion entry
Use `notion-create-pages` with:
- `Topic Name`: post title
- `Status`: `In progress`
- `Tags`: [`# substack`] + topic tags (e.g., `# MLInfra`, `# GenAI`)
- `subtitle`: the one-insight summary
- Body: the draft or outline above

The substack view (2f7e2e4aacb48093a4a1f3c0446b7723) filters to `# substack` + Todo/In progress — so tagging correctly means it surfaces automatically.

---

## Task 3: Topic / Paper Notes

For a book chapter, paper, or course module:

```
## [Topic Name]

Source: [title, author, URL]
Type: Paper / Book / Course / Article

### Core claim
[What the author argues in one sentence]

### Key concepts
[3-5 concepts explained in Harshul's own words — not quotes, understanding]

### Evidence / data
[What proof do they offer? Is it convincing?]

### What I'd push back on
[Where the argument is weak or context-dependent]

### How I'd use this
[Specific application to Harshul's work at Audible, AgentShip, or his writing]
```

Create in Notion with `# Book`, `# Course`, or appropriate content-type tag.

---

## Task 4: Link Note to a Project (optional)

If the note feeds into an active project, link it via `Personal projects` relation
when creating the page. This makes the note appear in that project's task view —
bridging learning and building.
