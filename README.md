# agent-skills

Personal AI agent skills and installer — a second brain for every AI platform I use.

## What's in here

```
agent-skills/
├── skills/                      # My personal skills (source of truth)
│   ├── notion/                  # Notion routing — which DB for what
│   ├── eb1a-judging/            # Hackathon judge outreach + EB1A evidence
│   ├── talks-and-proposals/     # CFP drafts → Notion CFP database
│   ├── deep-dive/               # System design, articles, Substack prep → Notion
│   ├── spec-dev/                # Spec-driven dev (requirements → spec → tasks)
│   ├── excalidraw/              # Create .excalidraw diagrams from a description
│   ├── mermaid-beautify/        # Style/prettify raw Mermaid diagrams
│   ├── slm-from-scratch/        # Train a domain SLM from scratch (playbook + templates)
│   ├── slm-training-and-data/   # Deep dive: SLM data collection/curation + training engineering
│   ├── voice-agent/             # Build a streaming, low-latency voice agent (ASR→RAG→LLM→tools→TTS)
│   ├── applied-science-team/    # Multi-agent research org (Chief + AS-III/II/I) → milestones, evals, report
│   ├── workshop-idea-scout/     # Scout + pre-register workshop-sized research ideas (triggers → crossings → scoop search)
│   ├── research-paper-kit/      # Turn an idea into a paper repo, paper-first, in any domain
│   ├── research-fanout/         # Orchestrate scouting + paper setup in parallel across many candidate ideas
│   ├── research-blind-review-panel/ # N independent blind reviewers in parallel child sessions + area-chair meta-review
│   ├── research-venue-scan/         # Systematic venue scan, official pages only, archival-status traps
│   └── research-venue-selection-report/ # Venue strategy report artifact (comparison table, charts, playbook)
│
└── skill-installer/             # CLI to install skills across AI platforms
```

## Skills

Each skill is a `SKILL.md` file with YAML frontmatter and Markdown instructions. Skills follow the [Agent Skills open standard](https://agentskills.io) and work across Claude Code, Cursor, Windsurf, Copilot, and more.

| Skill | What it does |
|---|---|
| `notion` | Master routing map — which Notion database to use for any task |
| `eb1a-judging` | Drafts hackathon judge outreach emails; logs evidence for EB1A petition |
| `talks-and-proposals` | Writes CFP submissions (talks, workshops, demos, papers); creates Notion entries |
| `deep-dive` | Structures system design dives, article notes, Substack drafts; captures to Notion |
| `spec-dev` | Spec-driven development: `requirements.md` → `spec.md` → `tasks.md` |
| `excalidraw` | Creates clean `.excalidraw` diagrams (architecture, flowcharts, system design) from a description |
| `mermaid-beautify` | Beautifies raw Mermaid diagrams — pastel colors, bold fonts, clean `.mmd` output |
| `slm-from-scratch` | Domain-agnostic playbook + templates to pretrain a small language model from scratch on rented GPUs |
| `slm-training-and-data` | Advanced deep dive on the two hardest SLM stages: data collection/curation (sourcing, blending, tokenizer, sharded tokenization) and training engineering (DDP loop, sweeps, SFT, eval) |
| `voice-agent` | Build a production, low-latency streaming voice agent — ASR→RAG→LLM→tools→TTS with barge-in, VAD endpointing, memory, and a first-class latency budget |
| `applied-science-team` | Spin up a multi-agent applied-science research team (1 Chief AI Applied Scientist + 1 AS-III + 2 AS-II + 2 AS-I) that decomposes a research problem into iterative milestones, runs parallel experiment tracks, adversarially verifies results, and ships an honest report |
| `workshop-idea-scout` | Find research ideas that are small enough to finish and cheap enough to kill — dated industry triggers → gaps stated as crossings → a dated scoop search with two risk labels → a 3-page brief → a hash-locked decision rule with a reachable kill clause and a ≤$15 first experiment. Includes the main-track escalation test |
| `research-paper-kit` | Turn a research idea into a paper repo, paper-first: named failure mode, week-1 pre-emption check, manuscript skeleton whose visible placeholders are the experiment TODO list, and honesty rules that stop an unmeasured repo reading like a finished one |
| `research-blind-review-panel` | Evaluate a paper with N independent blind reviewers in parallel child sessions — anonymous PDF only, venue-relevant personas, structured scores + acceptance-odds, verified citations, area-chair meta-review |
| `research-venue-scan` | Systematic venue scan across AI/ML, IR/data, NLP and health informatics clusters — official current-year pages only, per-venue deadlines/tracks/page limits/archival status, and the archival-workshop prior-publication traps |
| `research-venue-selection-report` | Produce the venue strategy report artifact — master comparison table with per-reviewer score columns, prestige-vs-odds chart, per-venue deep dives, submission playbook with traps-to-avoid |
| `research-fanout` | Run the whole idea-to-paper funnel in parallel — fan out generators by axis family, vet every candidate with an adversarial scoop refuter *and* a practitioner skeptic, brief the survivors, then hand the chosen one to `research-paper-kit`. Stops at a human gate before anything is spent |

## Skill Installer

A CLI that installs skills to any AI platform in the correct native format.

**Supported platforms:**

| Platform | Format | Location |
|---|---|---|
| Claude Code / Cowork | `SKILL.md` | `~/.claude/skills/` (global) or `.claude/skills/` (project) |
| Cursor | `.mdc` | `.cursor/rules/` |
| Windsurf | `.md` | `.windsurf/rules/` |
| GitHub Copilot | `.instructions.md` | `.github/instructions/` |
| Continue.dev | `.prompt` | `.continue/prompts/` |
| Notion | REST API | Creates pages in your workspace |

### Install the CLI

```bash
cd skill-installer
pipx install .
```

Or with pip:

```bash
pip install -e skill-installer/
```

### One-time setup

```bash
# Point at your skills directory
skills config set skills-dir /path/to/agent-skills/skills

# Optional: Notion integration
skills config set notion-token your_notion_token
skills config set notion-parent-id your_notion_database_id
```

### Usage

```bash
# See all available skills
skills list

# Install all skills to Claude (global)
skills install --platform claude

# Install to multiple platforms
skills install --platform claude --platform cursor

# Install a specific skill only
skills install notion --platform claude

# Install into current project (not global)
skills install --platform cursor --scope project

# Preview without writing anything
skills install --dry-run

# See what's installed where
skills status

# Force overwrite existing installs
skills install --platform claude --force
```

### Daily loop

Edit a skill in `skills/` → reinstall → done.

```bash
skills install --platform claude --force
```

## Adding a new skill

1. Create a new directory under `skills/`:

```bash
mkdir skills/my-new-skill
```

2. Create `SKILL.md` with frontmatter:

```markdown
---
name: my-new-skill
description: >
  Use this skill whenever... [be specific about triggers].
---

# My New Skill

[Instructions for the agent...]
```

3. Install it:

```bash
skills install my-new-skill --platform claude
```

## Config

Config is stored at `~/.config/skill-installer/config.yaml`.

```bash
skills config show     # see current config
skills config set skills-dir ~/path/to/skills
skills config set notion-token secret_xxx
skills config get skills-dir
```