---
name: research-venue-selection-report
description: >
  Produce the venue strategy report artifact for a paper: a master comparison table
  with per-reviewer/per-criterion score columns, prestige-vs-odds charts, per-reviewer
  or per-venue deep-dive pages, and a submission playbook with traps-to-avoid. Use when
  a venue scan and/or review panel are done and Harshul wants the decision document:
  "write the venue report", "venue strategy", "compare the venues in one place",
  "where do we submit, show me", "make the venue decision artifact". This skill is the
  REPORTING layer over `research-venue-scan` (facts) and `research-blind-review-panel` (acceptance-odds
  judgment) — it owns none of the underlying method, only the artifact structure.
  Neither external reference collection (askyazi research-skills, RPL lifecycle skills)
  covers a decision-grade report artifact; their venue skills stop at the shortlist.
---

# Venue Selection Report

The scan produces facts, the panel produces odds judgment. Neither is a decision
document. This skill assembles the artifact Harshul actually decides from — one
self-contained HTML page, visual first, no walls of text.

Reference structure only: the sections below describe the SHAPE of the report. Never
copy content from a previous report — venue facts go stale in weeks and a copied table
is a lie waiting to be acted on.

## Inputs

- The `research-venue-scan` output: verified per-venue facts with sources.
- The `research-blind-review-panel` output (if run): per-reviewer acceptance-probability
  estimates, restated as judgment not measurement.
- The paper's profile: contribution type, timeline, existing or planned workshop
  versions.

## Artifact structure

One self-contained HTML artifact, four sections.

### 1. Master comparison table

One row per venue, sorted by the recommended submission order. Columns:

| Venue | Track | Deadline (tz) | Pages | CORE | Archival verdict | Fit grade | R1 | R2 | R3 | ... | Mean odds |
|---|---|---|---|---|---|---|---|---|---|---|---|

- The **per-reviewer score columns** (R1…RN) are the acceptance-probability estimates
  from each blind reviewer for that venue, NOT an average alone — the spread is the
  signal, and averaging hides the reviewer who hates it. If no panel was run, those
  columns say "no panel" rather than being filled with invented numbers.
- **Archival verdict** uses the venue-scan vocabulary: SAFE / COMMITTING /
  UNKNOWN — must verify.
- Fit grade is A/B/C with the one-line justification available on hover or in the
  deep-dive page.
- Color-code rows: recommended target, backup, rejected-with-reason. A rejected row
  stays in the table — the kill list is often more informative than the survivors.

### 2. Prestige-vs-odds chart

One scatter plot: x = prestige (CORE rank or tier), y = estimated acceptance odds,
one point per venue, point size or color marking deadline proximity. This chart is
the whole strategy conversation in one picture: the upper-right corner is empty
almost always, and seeing that forces the real trade-off conversation instead of a
prestige default.

If a parallel-coordinates or ladder chart better fits the number of venues, use it —
the job is showing the prestige-odds trade-off, not the chart type.

### 3. Per-venue deep-dive pages

One linked page or tab per shortlisted venue: the verified facts with source URLs
and verification dates, the fit paragraph, the relevant reviewer excerpts (what each
persona would say about THIS paper at THIS venue), and the exact next actions with
dates. Facts that couldn't be verified are listed at the top, labeled — not buried.

## Merging multiple evidence rounds

Real projects accumulate panels over time: a first quick venue panel, then deep
specialist reviewers, sometimes a venue-neutral panel. Do not flatten them into
one number — present evidence in labeled layers in the master table (e.g. one
column group per panel, with the panel name and date in the header), because
panels differ in instructions (audit-assumed vs as-written), paper version, and
reviewer personas, and mixing them silently fabricates precision. Where two
panels disagree on the same venue, show both numbers and say why they differ —
the disagreement is usually the most informative cell in the matrix (e.g. a
venue-specific panel scoring lower than a venue-neutral one reveals fit problems,
not paper problems).

## Verbatim rationale appendix

After the deep-dive pages, include the reviewers' verbatim rationales per venue,
labeled by persona. The matrix compresses judgment into numbers; the rationale
text is where the decision-relevant reasoning lives (which weakness dominates,
what would change the score). Compress it and the artifact becomes a false
precision machine.

### 4. Submission playbook

The operational section, in submission order:

- The sequence: which venue first, what happens on rejection, how long each rung of
  the ladder costs in elapsed time. Price the wait honestly — three months per
  review cycle adds up faster than authors assume.
- **Traps-to-avoid checklist**, specific to THIS paper:
  - workshop versions and the archival question, answered per workshop before
    anything is submitted anywhere;
  - anonymity risks (existing preprint, deployed system, repo visibility);
  - simultaneous-submission prohibition — one venue at a time, formal withdrawal in
    writing before the next;
  - page-limit and formatting compliance for the first target;
  - the rebuttal format of the first target, so the fix list knows what is
    rebuttal-defensible.
- Dates working backwards from the first deadline: anonymization pass, panel re-run,
  internal freeze.

## Rules

- **Reference structure, never copy content.** Every fact in a new report is
  re-verified or carries its stale label.
- **Odds are judgment.** Every chart and column derived from the panel carries the
  one-line disclaimer. No report presents the estimates as measured probabilities.
- **The report recommends, Harshul decides.** End with the one decision question,
  not a conclusion presented as done.
- Visual artifact, always — rendered HTML attached so it displays inline. No raw
  markdown tables dumped in chat.

## Reference files

| File | Read it when |
|---|---|
| `references/report-template.html` | Building the artifact — skeleton with the table, chart, and tab structure wired |
