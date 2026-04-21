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
│   └── spec-dev/                # Spec-driven dev (requirements → spec → tasks)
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