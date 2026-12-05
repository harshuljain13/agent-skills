# Repo layout and starter content

Every file, its one job, and enough starter content to paste. Naming: `<topic>-research`,
local directory name matching the repo name, **private until citations are verified.**

```
paper/main.tex              the paper; \XX and \expect{} are the TODO list
paper/references.bib        header states IDs are UNVERIFIED until checked
docs/<CONCEPT>_DESIGN.md    the reasoning: principles, hard cases, anti-patterns
literature/READING_LIST.md  tiered, ordered by what each paper does for this work
literature/MATRIX.md        tracking; the Limitations column IS the gap statement
<CONCEPT>_SCHEMA.md         reference + "Open decisions" needing a human
MILESTONES.md               milestones + decision log with PENDING rows
CLAUDE.md                   rules for the coding agent + "things to push back on"
experiments/log_template.md one row per run; columns map 1:1 onto paper tables
configs/default.yaml        everything tunable; one switch per ablation row
src/                        runnable on seed data, CPU-only, no model downloads
results/<run>/              metrics.csv committed; per-item transcripts not
README.md                   status banner stating plainly that nothing is measured
.gitignore                  excludes real data; comment explains why
```

**Role separation, which must not blur:** `docs/*_DESIGN.md` is the reasoning and is
read first. `*_SCHEMA.md` is the reference. `src/` is the source of truth. When a doc
and the code disagree, the code wins and the doc gets corrected — say so in CLAUDE.md.

---

## README status banner

Goes directly under the title. Non-negotiable while anything is unmeasured.

```markdown
> **Status, honestly.** The paper skeleton, design docs and a runnable seed
> pipeline exist. **No experiments have been run and no number in this repo is
> measured.** Citation IDs in `paper/references.bib` are unverified.
```

Also in the README: a **placeholder table**, because this is where people get fooled.

```markdown
| Component | Now | Replace by |
|---|---|---|
| Generator | template (cannot hallucinate) | Week 5: real model |
| Baseline X | last-N stand-in (**generous**) | Week 5: real summariser |
```

Flag the traps where a placeholder makes a metric look *good*: a template generator
cannot hallucinate, so its hallucination rate reads 0.0 and means nothing; a last-N
stand-in for a learned summariser is more generous than the real thing, so that
baseline's score gets **worse** later, not better.

---

## `paper/references.bib` header

```bibtex
% !! BEFORE SUBMISSION !!
% Every arXiv ID, venue and year below was written from recall and MUST be
% verified against the actual paper. IDs are the easiest thing to get wrong and
% the most embarrassing. literature/READING_LIST.md marks which entries are
% high-confidence; work through that column. Entries left as {TBD} could not be
% pinned down: find the paper or drop the citation.
```

An LLM drafting a bibliography **will** produce plausible wrong IDs. This header and
the confidence column are what stop them reaching the manuscript.

---

## `literature/READING_LIST.md`

Order by **what each paper does for this work**, never by topic. Three tiers:

| Tier | Meaning | How to read | Budget |
|---|---|---|---|
| 🔴 Pre-emption risk | might already be our contribution | full PDF + appendix + code; write the delta paragraph | 2-3 h |
| 🟠 Load-bearing | we borrow a method/metric/formalism | relevant sections; copy formal definitions verbatim | 1 h |
| 🔵 Breadth | Related Work coverage | abstract, figures, limitations | 15 min |

Confidence column: `✓` verified · `⚠` real paper, metadata may be wrong · `TBD` could
not pin down, find it or drop it.

Open with **Stage 0: the 2-3 papers that decide whether this is novel**, and give each
the specific question you are reading to answer — not "read this", but "does it
separate X from Y, and is it evaluated on Z?" Close with a *"what is deliberately not
on this list"* section; it prevents scope creep and shows a reviewer you chose.

---

## `literature/MATRIX.md`

Columns: `# | Paper | Year | ID | Method | Key Results | Limitations | How It Informs This Work`

**The Limitations column is the gap statement** and only writes itself while you read.
If a paper is finished and that cell is empty, it isn't finished. The last column must
name a specific file, metric or section — not "useful background".

End with a **running gap statement**: one paragraph, rewritten weekly, marked as a
hypothesis until the Stage-0 reads are done. It is the draft of your positioning, and
if it stops being true the framing moves.

---

## `MILESTONES.md`

Four milestones (read/position → build/benchmark → experiments → write), each with
status, effort, **the paper section it fills**, a checklist, and acceptance criteria.

Acceptance criteria should include *sanity checks that catch a broken setup*:

- the floor baseline scores ≈ 0 (if not, the items leak their answers)
- the trivial heuristic scores poorly (if not, the benchmark is too easy)

Then a **decision log** — the highest-value file in the repo:

```markdown
| Date | Decision | Rationale |
|---|---|---|
| YYYY-MM-DD | <what was decided> | <why — the reason is the point> |
| **PENDING** | <open question> | <what it blocks, who must decide> |
```

`PENDING` rows are how blockers stay visible. Anything needing a human — consent, IRB,
access, legal, a schema choice that is expensive to reverse — is a PENDING row, not a
sentence buried in a doc.

---

## `experiments/log_template.md`

One row per run, columns mapping **1:1 onto the paper's tables**, so the paper is a
copy job rather than an archaeology project. One table per paper table, plus:

- a **per-class breakdown** — usually where the actual argument lives
- an **error stage-attribution** table (which pipeline stage produced each error);
  often the most interesting result in the paper
- a **failure taxonomy tally** with a quoted example per category
- a free-form **run journal**: changed / expected / observed / next. The entries that
  surprised you become the analysis section.

Build the paired-metric rule into the table shape, so there is no row where one half
can be filled and the other left blank. Always record which backend and which
component versions produced the numbers.

---

## `configs/default.yaml`

Everything tunable, nothing hard-coded in `src/`. **One switch per ablation row**, so
the ablation table is a loop and not a refactor:

```yaml
ablations:
  no_<component_a>: false
  no_<component_b>: false
```

Put warnings next to the knobs they concern, not buried in a doc — a comment at the
`summary_keep:` line saying the stand-in is generous is read; the same sentence in a
design doc is not.

---

## `CLAUDE.md`

Project goal, the research claim in one sentence, the named failure mode, layout, the
current-state placeholder table, next steps in order, and — most useful — a
**"things to push back on"** section:

```markdown
- Reporting any number as measured when it came from a placeholder component.
- Reporting <metric A> without <metric B>.
- Changing the evaluation set after it is frozen to improve a number.
- Claiming <the formalism> as novel. It is textbook (<prior art>).
- Treating a <correction> as a <change>; it invents an event that never happened.
```

That section is what keeps an eager agent from quietly making the repo dishonest.

---

## `src/`

**Must run end-to-end on seed data from day one**, CPU-only, no model downloads. A
pipeline you cannot execute hides its own design errors, and a harness verified before
you spend a GPU hour is worth the afternoon.

- Hand-written seed data lives in code, so it is reviewable and diffable.
- The real-data loader is a stub raising `NotImplementedError` that names its
  preconditions (consent, IRB, access) in the message.
- An `audit()` function enforcing the invariants, called automatically after any build.
  Every check exists because its violation moves a results-table number *silently*
  rather than raising.
- Comments explain **why a research choice was made**, not what the line does.

---

## `.gitignore`

Exclude real data, and say why in a comment rather than leaving a bare pattern:

```gitignore
# No real subject data enters this repo, de-identified or not. The consented
# export lives outside; we commit the export script and the data card, never
# the data.
data/**/*.jsonl
# The frozen test split IS committed: reproducibility depends on it and it
# contains only synthetic subjects.
!data/splits/*.jsonl
```

Also commit `results/*/metrics.csv` (the paper's tables cite it) but not per-item
transcripts (regenerable from a logged run).
