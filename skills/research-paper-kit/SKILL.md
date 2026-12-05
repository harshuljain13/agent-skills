---
name: research-paper-kit
description: >-
  Turn a research idea into a paper repo, paper-first, in ANY domain. Use when
  the user says "turn this into a paper", "set up a research repo", "scaffold a
  paper", "new paper on X", "write the paper assuming the experiments get done",
  "is this a separate paper or one paper?", "what should I read for this", or
  wants a reproducible research project laid out before any experiment runs.
  Defines a kit that has survived real use: name the failure mode, run a week-1
  pre-emption check against the 2-3 papers that could kill the idea, write the
  manuscript skeleton with visible placeholders as the experiment TODO list, and
  apply honesty rules that stop an unmeasured repo from reading like a finished
  one. Also use when the problem is the WRITING rather than the repo: a dense or
  hard-to-follow abstract, a results section with no tables or figures, missing
  benchmarks, or unverified and possibly hallucinated references — the kit
  carries a sentence-by-sentence abstract recipe, a six-table/five-figure
  program, and a mechanical citation-verification protocol, all graded against
  accepted papers. NOTE ON SELECTION: if the work is HealthLogue research, use
  `healthlogue-research-kit` instead — it is this same method with HealthLogue's
  repo conventions, naming, and precedents baked in. Use THIS skill for any
  other project or domain. Complements `applied-science-team`, which runs the
  research; this sets up the repo and writes the paper.
---

# Research Paper Kit

Scaffolding a research project so the paper is the plan, not the write-up.

**The rule everything else serves: an unmeasured repo must not read like a
finished one.** Placeholders are visible in the compiled PDF, citations are
marked unverified until checked, and every number states which component
produced it. A repo that looks done but isn't will cost a week the moment
someone believes it.

**The three failures this kit exists to stop.** They are not hypothetical — they
are what has gone wrong before, in order of how much damage they do:

| Failure | The fix | Where |
|---|---|---|
| **Hallucinated references.** A recalled arXiv ID that points at a different paper, or no paper. | Mechanical verification protocol with a grep gate. No ID in prose until it resolves. | `references/citation-verification.md` |
| **An abstract nobody can follow.** Dense terminology, no number with a comparison, three sentences describing the method. | A sentence-by-sentence recipe with a mechanical pass/fail check. | `references/abstract-recipe.md` |
| **No tables, no figures, no benchmarks.** A results section that is prose. | Six named tables and five named figures, each with one job, drawn empty before any code. | `references/tables-and-figures.md` |

Those three files are graded against six accepted papers (SAFARI
arXiv:2606.24626, BinEval arXiv:2606.27226, the GRPO analysis arXiv:2606.29238,
BEDTime arXiv:2509.05215, The Verifier Tax ACM 10.1145/3786335.3813160, and
HeapLens ACM 10.1145/3837729.3840479). Every rule in them names the paper it
came from, so you can check it yourself.

**Write everything for a smart 16-year-old.** Short sentences, common words, one
idea per sentence. A domain term gets defined in five words, inline, at first
use. This is not dumbing down — the exemplar abstracts above all read this way,
and they got in.

**Division of labour.** This skill sets up the repo and writes the manuscript
skeleton. `applied-science-team` runs the actual investigation — milestones,
experiments, adversarial verification, the honest report. Use this one first,
then hand off. If the user only wants the study run and already has a repo,
skip straight to `applied-science-team`.

---

## Step 0 — Is this one paper or two?

Do this before scaffolding anything. The common failures are one bloated repo
holding two papers, and three repos holding one.

Five tests. If **three or more** differ, they're separate papers:

| Test | Question |
|---|---|
| Research question | A different *question*, or a different *section* of one? |
| Failure mode | Does each have its own named, measurable way of being wrong? |
| Evaluation | Could one methodology evaluate both? |
| Literature | Do the reading lists overlap less than about half? |
| Venue | Would they go to the same place? |

A dependency between two papers is normal and is **not** an argument for
merging — one paper's output is often the other's substrate. Cross-link the
READMEs and keep them apart.

Two signals that it's really one paper: the second "paper" has no failure mode
of its own, or its evaluation is a subsection of the first's results table.

---

## Step 1 — Name the failure mode

Organise the paper around **one named, measurable way the system is wrong** —
not a capability being added, a harm being removed. This is the highest-leverage
decision in the repo: it fixes the headline metric, the benchmark annotation,
and what every ablation is measured against.

A good failure mode is:

- nameable in two words,
- observable in a single transcript or output,
- countable as a rate over an evaluation set,
- not already named in the literature — and if it is (alert fatigue, hallucination,
  catastrophic forgetting), cite it and extend it rather than renaming it.

Worked examples from one deployed system, to show the shape:

| Named failure | What it collapses |
|---|---|
| **silent blending** | merges disagreeing knowledge sources without disclosing the disagreement |
| **temporal collapse** → *stale assertion* | flattens history, so once-true is indistinguishable from true-now |
| **ambient restatement** | re-describes data the user already has instead of deriving something new |

Then write the definition **formally** in the paper, and check it against its
honest neighbour. Retrieving a superseded record is legitimate; *asserting* it
as current is the failure. Without that distinction the metric degenerates into
a retrieval-error proxy and measures nothing new.

---

## Step 2 — Pre-emption check, before building

Name the **2-3 papers that could make this project unnecessary**. Read them in
full — paper, appendix, released code — in week 1. This is a novelty check, not
a survey, and it is the cheapest week of the project.

For each, write a **delta paragraph** straight into Related Work stating exactly
what they did and did not do. Then judge honestly: if the paragraphs are weak,
the framing has to move, and the usual direction is from *"we propose X"* toward
*"we measure what X buys and costs in a real setting"* — which is defensible
ground whenever you have a deployment or data others lack.

Decide the fallback framing **now** and log it as a decision. Deciding it in
week 1 is a plan; deciding it in week 9 is a rescue.

---

## Step 3 — Write the paper first

Before experiment code. Full structure, with two macros that make the TODO list
visible in the compiled PDF:

```latex
\newcommand{\XX}{\textcolor{red!70!black}{XX.X}}                    % number to measure
\newcommand{\expect}[1]{\textcolor{red!70!black}{[unmeasured: #1]}} % claim to establish
```

Both counts must reach **zero** at submission — `grep -c` is the entire
readiness check. Writing the paper first forces you to know what the results
table looks like before running anything, which is what stops you collecting
numbers nobody needs.

Copy-ready skeleton: **`references/paper-skeleton.tex`**.

Build with `tectonic -k main.tex` — self-contained, no TeX install, fetches
packages on demand. Guard fonts with `iftex`: a bare `\usepackage{times}`
silently falls back to Computer Modern under XeTeX, so it compiles and quietly
looks wrong.

---

## Step 4 — Scaffold the repo

Layout, what each file is for, and starter content: **`references/repo-layout.md`**.

The short version — each doc has one job, and they must not blur:

```
paper/main.tex              the paper; \XX and \expect{} are the TODO list
paper/references.bib        header states IDs are UNVERIFIED until checked
docs/<CONCEPT>_DESIGN.md    the reasoning: numbered principles, hard cases, anti-patterns
literature/READING_LIST.md  tiered, ordered by what each paper does for *this* work
literature/MATRIX.md        tracking; the Limitations column IS the gap statement
<CONCEPT>_SCHEMA.md         reference + "Open decisions" needing a human
MILESTONES.md               milestones + decision log with PENDING rows
CLAUDE.md                   rules for the coding agent + "things to push back on"
experiments/log_template.md one row per run; columns map 1:1 onto paper tables
configs/default.yaml        everything tunable; one switch per ablation row
src/                        runnable on seed data, CPU-only, no model downloads
README.md                   status banner stating plainly that nothing is measured
```

`docs/*_DESIGN.md` is the reasoning and is read first. `*_SCHEMA.md` is the
reference. `src/` is the source of truth. When a doc and the code disagree, the
code wins and the doc gets corrected.

Two details that pay for themselves: **src/ must run end-to-end on seed data
from day one** (a pipeline you can't execute hides its own design errors), and
**every ablation gets a config switch**, so the ablation table is a loop rather
than a refactor.

---

## Step 5 — Plan the evaluation and the figures, now

Decide this with the skeleton, not after the first results land. What separates
a paper that reads as a lab note from one that reads as an industrial-research
result is rarely the idea — it is evaluation breadth and figures that show
mechanism instead of restating the table. Full checklist, with a worked
reference: **`references/evaluation-and-figures.md`**.

The five decisions that have to be made before you run anything:

- **Benchmarks, each with a job.** Your own set is never the only set. At least
  one established external benchmark with existing human labels, one chosen
  specifically to isolate your named failure mode, and ideally one from a
  different task family to show the method isn't tuned to a single shape.
- **Backbone control.** Run the baselines on *your* backbone, not only as
  published, and run your method on two backbones. Otherwise every number is
  confounded with model choice and a reviewer will say so. This single table
  layout is the most persuasive thing in a method paper.
- **A verifiable task beside the unverifiable one.** Any slice with mechanical
  ground truth — tests, schema validation, a solver, a lookup table — converts
  "the judge liked it" into "the checker passed".
- **Four figures doing four different jobs**: distributions against the human
  or reference distribution (correlations hide ceiling effects and degenerate
  spread); per-unit results sorted by the reference; an internal-structure
  diagnostic showing your components measure distinct things; and one typeset
  qualitative case study with real numbers. Four plots of the same kind is one
  figure.
- **A "why does it work" section** with named mechanisms and a separate piece of
  evidence for each. Without it, a reviewer reads the win as specific to your
  data, and you have not earned the right to generalise.

Scale down for a short paper by cutting benchmarks — never by cutting the
internal-structure figure, the mechanism section, or the negative results.

Full table and figure program, with the venue page budgets and where limitations
go: **`references/tables-and-figures.md`**. The short version is six tables and
five figures, each with exactly one job:

```
T1 dataset stats      F1 architecture / pipeline
T2 main results       F2 distribution vs reference
T3 related work       F3 per-unit, sorted by reference
T4 ablation           F4 mechanism diagnostic
T5 error breakdown    F5 qualitative worked example, typeset
T6 cost / latency
```

Draw all six tables **empty, with real column headers**, before any code runs.
T3's last column — "what it does NOT do" — *is* your gap statement; if you can
fill it for every prior work, Related Work is written.

---

## Step 6 — Write the abstract last, to a recipe

The abstract is the only part most people read. If it is hard to follow, the
paper is rejected and nobody learns the result was good. Do not freestyle it.

Full recipe with a worked example: **`references/abstract-recipe.md`**. The
shape, in eight sentences and 150–210 words:

```
S1  the plain-words problem        — no acronym, no citation, no number
S2  what everyone does, and why it breaks
S3  the gap, as a fact about the literature — one gap
S4  what we built, ONE sentence, acronym spelled out once
S5  the scale, concretely          — how many datasets / models / items
S6  the headline number WITH its comparison point in the same breath
S7  the best finding, behind "Most significantly,"
S8  one honest sentence of scope
```

Two gates, both required. **The read-aloud gate**: say the abstract to an
imagined 16-year-old, then write what you actually said — if that version is
clearer, it *is* the abstract. **The mechanical gate**: 150–210 words, 6–8
sentences, longest sentence ≤35 words, zero acronyms in S1, zero banned words,
zero undefined concept terms, zero numbers without a floor, best number in the
last third, scope sentence present.

Banned until earned: *novel framework, holistic, robust, paradigm, leverage,
synergy, comprehensive suite, we posit, non-trivial, rich representation*.

A number is not mandatory — BinEval's abstract has none and reads strong,
because it names its baselines. A *comparison* is mandatory.

---

## The honesty rules

This is what the kit is actually for. Put them in the README and CLAUDE.md, not
buried three levels down.

**Verify every citation against the real record.** This is the first honesty
rule because it is the one that has done the most damage. Resolve the DOI or
arXiv ID; confirm title, authors, venue, and year. Mark each `✓ verified` /
`⚠ verify` / `TBD`, head the `.bib` with a warning while any are unresolved, and
**let nothing but `✓` appear in prose** — not in a hedge, not in a footnote.

A right-shaped arXiv ID pointing at a *different* paper is the most common LLM
error, so confirming the title is not optional. An LLM drafting a bibliography
produces plausible wrong IDs reliably, not occasionally. A reference that turns
out not to exist is worse than a missing one: it is the cheapest possible way to
lose a reviewer's trust in everything else you wrote.

Make it mechanical — `grep -c 'TBD\|⚠ verify' paper/references.bib` must be 0,
and every `\cite` key must exist in the bib. Full protocol, the per-source-type
procedure, the six specific traps, and expected reference counts and venue mix
by paper shape: **`references/citation-verification.md`**.

**If you could not read a paper, say so.** "Paywalled; we describe it from its
abstract only" costs a sentence. Inferring its contents from the title costs the
paper.

**Declare placeholders.** Keep a table of every stand-in component and when it
gets replaced, and never report a number that depends on one. Watch for the
traps where a placeholder makes a metric look *good*: a template-based generator
cannot hallucinate, so its hallucination rate reads 0.0 and means nothing; a
"last-N-items" stand-in for a learned summariser is *more* generous than the
real thing, so that baseline will get worse later, not better.

**Report paired metrics as pairs.** Precision without recall, abstention without
over-abstention, safety without over-refusal — each half alone is gameable by a
degenerate system. Make it structural: no row in the experiment log where one
can be filled and the other left blank.

**Include a control that wins for the wrong reason.** Every policy comparison
needs a variant that games the headline metric while being useless — hedge
everything, abstain always, flag always. It proves the gain comes from the
mechanism rather than from caution, and it is the first thing a reviewer probes.

**Give baselines every advantage.** A strawman comparison is worth nothing. If
the strong baseline has the information and only lacks the structure, say so —
that is a sharper claim than beating a weak one.

**Don't overclaim novelty.** Name the prior art that already established your
formalism and state that the contribution is the application and the
measurement. Reviewers who know an older literature are unforgiving about
reinvention dressed as novelty, and the older literature is usually databases,
statistics, or 1990s AI.

**Decide a negative result is publishable**, and write down what it becomes —
usually a cost, robustness, or auditability argument. Decide it before you have
the numbers, so the framing isn't a rescue.

**Ethics is design, not boilerplate.** Where humans are involved: no real user
data in the repo, synthetic content with empirically-sampled *structure* (which
serves ethics and validity at once — a model can't have memorised a synthetic
subject's answers), and the real-data loader gated behind an explicit
`NotImplementedError` naming the consent and IRB preconditions.

---

## Anti-patterns

- Writing experiment code before the paper skeleton. You end up measuring
  whatever was easy to measure.
- Treating the reading list as a survey instead of a novelty check.
- Burying blockers (consent, IRB, missing access, schema gaps) in a doc instead
  of the README status banner and the decision log as `PENDING`.
- Domain vocabulary borrowed from the wrong setting — it imports assumptions
  nobody checked. Match the vocabulary of the system you actually built.
- Blanket find-and-replace across a repo with no skip-list; it rewrites other
  people's paper titles and leaves doubled words. Review the residue.
- Reporting a number as measured because a script emitted it.
- Long numbered taxonomies in chat. Plain prose, one next step.
- **An abstract written in one pass, from the top, without the recipe.** It
  always comes out as three sentences of method description and no comparison.
- **A results section that is prose.** If there is no table, it is not finished.
- **Four plots of the same kind.** That is one figure, and the paper is missing
  the other four jobs.
- **Writing Related Work as a paragraph** instead of a table with a
  "what it does NOT do" column. The paragraph hides which rows you can't fill.
- **A bibliography that is 100% arXiv.** It tells a reviewer you only read the
  last two years.
- **Describing a paper you could not access.** Say it was paywalled instead.

---

## Sign-off gates

Pause after the **failure-mode name**, after the **pre-emption deltas**, and
after the **paper skeleton**. Each pause is a tight summary and one question,
not a wall of options. Naming, scoping and venue are the user's calls; file
layout and wording are yours — decide those and move.

## Bundled references

- `references/paper-skeleton.tex` — copy-ready manuscript with the placeholder
  macros, full section structure, and results/ablation table stubs.
- `references/repo-layout.md` — every file, its job, and starter content for
  the reading list, decision log, and experiment log.
- `references/evaluation-and-figures.md` — the benchmark program (external
  benchmarks, backbone control, verifiable/unverifiable pairing, metric
  families, breakdowns) and the four-figure program, with a checklist.
- `references/abstract-recipe.md` — the eight-sentence abstract recipe, the
  banned-word list, the read-aloud gate, and the mechanical pass/fail check.
- `references/tables-and-figures.md` — the six tables and five figures, each
  with one job; main-results-table layout rules; where limitations go; venue
  page budgets.
- `references/citation-verification.md` — the verification procedure per source
  type, the six traps, the grep gate, and expected reference counts by paper
  shape.
