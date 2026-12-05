# The evaluation and figure program

What separates a paper that reads as a lab note from one that reads as an
industrial-research result is rarely the idea. It is the **breadth of the
evaluation** and the **figures that show mechanism rather than restate the
table**. This file is the checklist for both.

Worked reference throughout: *Ask, Don't Judge: Binary Questions for
Interpretable LLM Evaluation and Self-Improvement* (Cho, Chawla, Cai, Liu, Zhu,
Zhang, Sahu — Capital One AI Foundations; ICML 2026 Workshop on Compositional
Learning; arXiv:2606.27226, verified). A 9-page workshop paper that carries
three established benchmarks, two task families, four figures, four tables, a
mechanism section, and a named-failure-modes discussion. Workshop length is not
the constraint people think it is.

---

## Part 1 — The benchmark program

### Rule 1: your own benchmark is never the only benchmark

A result on a set you built is a result about your set. At least one
**established external benchmark with existing human annotations** must appear,
even when it fits your setting imperfectly — the imperfect fit is a paragraph,
not a reason to skip it.

The reference paper evaluates on three (SummEval, Topical-Chat, QAGS) and names
what each is *for*: two general quality benchmarks and one chosen specifically
because it isolates the failure the method targets (QAGS = hallucination /
factual consistency). That third one carries the argument — "especially strong
results on factual consistency benchmarks such as QAGS" is a sharper claim than
any average.

Pick your benchmarks so each has a job:
- one the field will insist on, even if it is a weak fit;
- one that isolates **your** named failure mode;
- one that transfers to a different task family, to show the method is not
  tuned to a single shape.

### Rule 2: control the backbone, or you have measured the model

The single most common confound in a method paper: your method runs on a strong
model, the baseline ran on whatever its authors used. The fix is cheap and it is
the most persuasive table in the reference paper — run **your method and the
baselines on the same backbone**, and report your method on a second backbone
as well:

```
UniEval (T5)         ← the baseline as published
UniEval (gpt-oss)    ← the baseline, same backbone as ours
G-Eval  (GPT-4)      ← the baseline as published
G-Eval  (gpt-oss)    ← the baseline, same backbone as ours
Ours    (gpt-oss)    ← matched comparison. THIS is the method claim
Ours    (Claude)     ← the ceiling with a strong backbone
```

That layout lets you write the sentence reviewers cannot argue with: *under the
same backbone, the method gains X.* Without it, every number is contaminated by
model choice and a reviewer will say so.

### Rule 3: pair a verifiable task with an unverifiable one

The reference paper's Part II runs its mechanism on one task with **no
programmatic gold** (summarisation evaluator quality) and one with **executable
checkers** (instruction-following with verifiable constraints). The pairing is
the point: the verifiable task proves the mechanism does something real, the
unverifiable one proves it transfers to the setting you actually care about.

If your domain has any slice with a mechanical ground truth — unit tests, schema
validation, a lookup table, a solver — put it in. It converts "the judge liked
it" into "the checker passed".

### Rule 4: report the metric family, not one number

Correlation with human judgment is reported as **Spearman ρ, Kendall τ, and
Pearson r** together, because they disagree in informative ways: ρ and τ are
about ordering, r is about linear agreement, and a method that tracks the
ranking while compressing the range shows up as high ρ with low r. Pick the
family that fits your claim and report all of it.

Same discipline elsewhere: accuracy with macro F1 and per-class support;
recall with its over-trigger rate; cost with latency *and* price.

### Rule 5: break out every dimension and every category, and say what the
breakdown means

Two separate breakdowns, both required:

- **By dimension / class** — the reference paper's Table 1 is four dimensions
  plus an average, and the discussion goes dimension by dimension, including
  the one where the method loses ("Relevance remains the main exception").
- **By category, with a words column** — Table 4 is per-category accuracy with a
  literal `Trend` column reading "+17pp, responds to guidance", "no change",
  "degrades with more instructions". That column is where the interpretation
  lives, and it is what turns a table into a finding: it produced the paper's
  **promptable vs computational** distinction — constraints the model can follow
  once told improve by 17 points; constraints requiring it to maintain a counter
  do not improve at all.

Look for that kind of split in your own category table. A table where every row
moves the same way is a table that did not need to exist.

### Rule 6: state the protocol in two sentences, in the setup

Temperature, number of runs averaged, how randomness was controlled, which
split, which early-stopping rule. The reference paper: *"To reduce randomness on
LLM responses, we set the temperature to 0 in all experiments and report the
average over two runs."* Two runs is modest and they say so rather than
implying more.

### Rule 7: put the negatives in the results text, not the limitations

The reference paper's results section contains: a dimension that resists
improvement under both conditions, a run that **collapses by iteration 4**, and
a cross-model condition that *declines* after the first step. Those sentences
are why the rest is believable. A results section where everything worked reads
as either a weak evaluation or a filtered one.

---

## Part 2 — The figure program

Four figures, four different jobs. A paper with four plots of the same kind has
one figure.

### Figure type A — distributions, not just correlations

**Violin plots of score distributions, your method and every baseline beside the
human distribution**, one panel per dimension.

This is the highest-value figure in the reference paper and the one most people
skip, because a correlation coefficient already "showed" the result. It does
not. The violins show what the coefficient hides:

- **ceiling effects** — a baseline piling up at the top of the scale cannot
  discriminate good from excellent, whatever its correlation;
- **degenerate spread** — a near-zero-variance violin means the method is not
  distinguishing anything on that dimension, which the paper calls out
  explicitly ("near-zero fluency correlation, showing that a single yes/no
  question is often too coarse");
- **shape match to human** — the real claim is "my distribution looks like the
  human one", and only this plot can make it.

Annotate each violin with its mean. Order panels consistently. Put the human
distribution first in every panel.

### Figure type B — per-unit ordering, sorted by the reference

**One violin (or point-with-interval) per evaluated system, sorted by ascending
human mean.** With 16 systems this is a dense figure, and that is fine: the
reader is meant to see a *monotone trend* and whether each method tracks it.
The claim it supports — "preserves the monotonic trend while maintaining visible
separation among mid- and low-performing models" — cannot be made from a
correlation number.

Sorting by the reference (human) rather than by your method is what makes it
honest.

### Figure type C — internal-structure diagnostics (the mechanism figure)

**Pairwise correlation matrices among your method's sub-components**, as small
heatmaps, one per dimension.

This is the figure that explains *why* the method works, and it is the one that
most distinguishes a serious paper. The reference paper plots pairwise
φ-coefficients among its seven binary questions and reads the structure
directly: low off-diagonal values mean the questions capture distinct aspects
(good); a high pair (φ = 0.79 for "free of factual errors" vs "no
misrepresentation") means two components are measuring one thing; a zero pair
with different trigger rates means they catch **disjoint** failures.

Any decomposed system has this figure available: sub-scores, rubric items,
ensemble members, retrieval channels, classifier heads. If the off-diagonals are
uniformly high, your decomposition is one component wearing seven hats, and it
is better to find that out yourself.

### Figure type D — the typeset qualitative case study

**One boxed figure showing a single example end to end.** The reference paper's
Figure 4 is the model for this, and the structure is worth copying exactly:

```
┌─ Title: why <mechanism> outperforms <baseline> ─────────────────┐
│ Task:    what is being judged                                   │
│ Input:   source excerpt, with the problematic spans underlined  │
│ Output:  the system output under evaluation, spans underlined   │
│                                                                 │
│ ┌ comparison table ────────────────────────────────┐            │
│ │ Method  │ Score │ |Δ| vs human │ Why (one line)  │            │
│ │ Human   │ 2.0   │  —           │ ...             │            │
│ │ Ours    │ 1.57  │  0.43  ← best│ ...             │            │
│ │ Base A  │ 5.0   │  3.0         │ ...             │            │
│ └──────────────────────────────────────────────────┘            │
│                                                                 │
│ Ours, decomposed:                                               │
│   ✗ Q1. <check>  N — <the specific thing that is wrong>         │
│   ✓ Q4. <check>  Y — <why this one passes>                      │
│   Score: 3/7 → 1.57  (human 2.0, error 0.43)                    │
│                                                                 │
│ Key insight: <one sentence a reader will quote>                 │
└─────────────────────────────────────────────────────────────────┘
```

It does in one page what a results table cannot: shows that the baseline's
failure is **systematic** (it rewards surface plausibility) rather than
unlucky. Choose an example where the baselines fail in a way that is *obvious
once pointed out*, and keep the real numbers from your run — a fabricated
illustration is worse than no figure.

### Figure hygiene

- Every figure caption states the **finding**, not the contents. "BinEval shows
  its strongest correlation on consistency; its distribution is closest to the
  human shape while still preserving useful spread" — not "violin plots of
  scores".
- One colour per system, identical across every figure in the paper.
- Vector PDF, fonts matching the body text.
- If a figure needs the reader to consult the table to be understood, merge them.

---

## Part 3 — Sections that carry the weight

### "Why does it work?" — named mechanisms with evidence each

A section (§5.6 in the reference) that stops reporting *that* the method wins
and argues *why*, with a named mechanism per subsection and a measurement
attached to each:

| Named mechanism | The evidence offered for it |
|---|---|
| Complexity reduction | trigger-rate spread across sub-questions (0.75–0.95), showing each sits at a distinct difficulty |
| Variance reduction via aggregation | mean pairwise φ among components = 0.38; 80% of pairs below 0.3 ⇒ ~1/N variance reduction applies |
| Coverage of failure modes | two near-uncorrelated components (φ = 0.02) with very different trigger rates (0.71 vs 0.33) ⇒ they catch disjoint failures |

Then the honest closer: a **dimension-level summary** saying the three
mechanisms "contribute unequally", and naming which dominates where. That
paragraph is worth more than another benchmark.

This section is also where you earn the right to generalise. Without it, a
reviewer reads the win as specific to your data.

### Discussion with named failure modes

Not limitations-as-apology. Three labelled subsections in the reference paper:
**Failure Modes** (where the method is less reliable and why — "subjective
qualities, where human judgments are more holistic"), **Computational Cost**
(it trades efficiency for diagnostic value, with the cost named), and
**Limitations** (two specific assumptions, including one that is load-bearing:
that the fraction of satisfied sub-checks maps roughly linearly onto overall
quality, which "need not always hold").

Naming the assumption that might not hold is the single cheapest credibility
purchase in a paper.

### Impact statement

One short paragraph, concrete: what this could improve, and the specific way it
could go wrong. The reference paper's version names that evaluator models
inherit the biases and blind spots of the underlying model, so deployment in
high-stakes settings should be paired with human oversight. Specific beats
ceremonial.

---

## The checklist

Before claiming the evaluation is done:

- [ ] At least one established external benchmark with existing human labels
- [ ] One benchmark chosen specifically to isolate the named failure mode
- [ ] Baselines run on **your** backbone, not only as published
- [ ] Your method on two backbones (one modest, one strong)
- [ ] A verifiable-ground-truth task alongside the unverifiable one, if the
      domain allows
- [ ] Metric family reported together (ordering + magnitude; recall + over-rate)
- [ ] Per-dimension and per-category breakdowns, the category table with a
      words column
- [ ] Protocol stated: temperature, runs averaged, split, stopping rule
- [ ] At least one negative result in the **results** section
- [ ] Figure A: distributions vs the human/reference distribution
- [ ] Figure B: per-unit, sorted by the reference
- [ ] Figure C: internal-structure diagnostic (correlation among components)
- [ ] Figure D: one typeset qualitative case study with real numbers
- [ ] Every caption states a finding
- [ ] A "why does it work" section with named mechanisms, evidence per mechanism
- [ ] Discussion with named failure modes, cost, and the load-bearing assumption
- [ ] Impact statement that names a specific way it goes wrong

Scale down for a short paper by cutting benchmarks, never by cutting Figure C,
the mechanism section, or the negative results. Those three are the difference.
