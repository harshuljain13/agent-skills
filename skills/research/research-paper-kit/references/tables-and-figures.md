# The table and figure program

A results section with no table is not finished. Four plots of the same kind count as one figure.

Grounded in a close read of SAFARI (arXiv:2606.24626), BinEval (arXiv:2606.27226), the GRPO analysis
(arXiv:2606.29238), BEDTime (arXiv:2509.05215), and The Verifier Tax
(ACM 10.1145/3786335.3813160). Every rule below names the paper it came from.

---

## The six tables

Draw all six **empty, with real column headers, before any code runs.** That set of empty tables is
your experiment plan. Anything that doesn't fill a cell gets cut.

| # | Table | Its one job | Seen in |
|---|---|---|---|
| **T1** | **Dataset stats** | size, length, provenance, class balance — *before* any result | SAFARI T1, BEDTime T1 |
| **T2** | **Main results** | every system on every metric, with floors | all five |
| **T3** | **Related work comparison** | prior work in rows, identical columns, ending in your delta | BEDTime T4 |
| **T4** | **Ablation** | one variable removed, named in the caption | SAFARI T6, GRPO T1 |
| **T5** | **Error / failure breakdown** | *why* it failed, kept away from the headline numbers | Verifier Tax T4 |
| **T6** | **Cost / latency** | tokens, dollars, seconds — never mixed into T2 | SAFARI T5, Verifier Tax T5 |

A short paper cuts T6 and folds T5 into T2. It does **not** cut T1 or T3.

### Rules for the main results table (T2)

1. **First column is the thing being compared** — model or method. Never a metric. All five papers.
2. **Group rows by family or architecture**, never one flat alphabetical list. BEDTime groups
   LLMs / VLMs / TSLMs; Verifier Tax groups by architecture.
3. **The floor rows come first and are visually separated** — chance, majority class, always-refuse,
   always-flag. A reader must see what beats-nothing looks like before they see your number.
4. **Paired metrics sit in adjacent columns** so neither can be read alone. Detection next to false
   alarms. Abstention next to over-abstention.
5. **Bold the best per column, and say in the caption what the bolding means.**
6. **Never merge automatic and human evaluation into one table.** Give each its own sub-table even
   for the same system. BEDTime splits T3a/T3b.
7. **Cost does not belong here.** A reader must be able to judge accuracy and cost independently.
8. **Report overhead with mean / median / p95 columns**, not an average buried in prose. Verifier
   Tax T5.

### Rules for the related-work table (T3)

This is the single highest-leverage table in a benchmark paper, and it is the one most often written
as a paragraph instead. BEDTime's Appendix T4 compares 8 prior benchmarks plus itself on identical
columns.

```
| Work | Unit | Ground truth | Attribution | Abstention | Context | What it does NOT do |
```

The last column **is your gap statement.** If you can fill it for every row, your Related Work
section is written. If you can't, you haven't read enough.

---

## The five figures

Each figure does **one** job. Do not mix jobs in one panel — none of the five papers does.

| # | Figure | Its one job | Seen in |
|---|---|---|---|
| **F1** | **Architecture / pipeline** | the reader never reconstructs your method from prose | both ACM papers, SAFARI |
| **F2** | **Distribution vs reference** | your outputs against the human/reference distribution | BEDTime |
| **F3** | **Per-unit, sorted by the reference** | which slices work, which don't — sorted, not alphabetical | BEDTime |
| **F4** | **Mechanism diagnostic** | *why* the numbers look that way; sits between results and examples | BinEval F3 (correlation heatmap), GRPO's 3 diagnostics |
| **F5** | **Qualitative worked example, typeset, with real numbers** | one real transcript of the method running | Verifier Tax F1, BinEval F4–5, SAFARI App. E |

### Rules

1. **F1 goes early.** Before the method section's details, not after.
2. **F5 is not optional and the text must point at it.** Both BinEval and SAFARI show one fully
   worked run, not only aggregate scores. An abstract metric with no concrete instance is unpersuasive.
3. **If you claim "robust" or "fragile", show a multi-panel stress curve across several named
   perturbations.** BEDTime F2 runs five perturbation types. A single robustness number convinces
   nobody.
4. **F4 sits at the pivot** — after the results table, before the examples. It answers the question
   the table creates.
5. **Correlations hide ceiling effects and degenerate spread.** Plot the distribution (F2), not only
   a correlation coefficient.
6. **Don't force a figure type you haven't earned.** Neither ACM paper has a confusion matrix or a
   scaling curve — add one only if your task is genuinely classification, or genuinely studies model
   size. A scaling curve over three points is not a curve.
7. **Theory papers validate on a controlled setup**, not a leaderboard. GRPO's three figures are all
   diagnostics tied directly to its equations.
8. **Every figure's caption states the takeaway in one sentence.** If the caption only names the
   axes, the figure has no job.

---

## The benchmark program

What separates a lab note from a result is evaluation breadth.

- **Each benchmark has a job.** At least one established external set with existing human labels;
  one chosen to isolate your named failure mode; ideally one from a different task family to show
  the method isn't tuned to one shape. Your own set is never the only set.
- **Backbone control.** Run the baselines on *your* backbone, not only as published, and run your
  method on two backbones. Otherwise every number is confounded with model choice, and a reviewer
  will say so.
- **A verifiable task beside the unverifiable one.** Any slice with mechanical ground truth — a
  written list, a lookup table, a solver, schema validation, tests — turns "the judge liked it" into
  "the checker passed". When a project is blocked on expert labels, this is usually the escape.
- **A control that wins for the wrong reason** — flags everything, abstains always, answers the
  majority class. It proves the mechanism, not caution, is doing the work.
- **A "why does it work" section** with named mechanisms and a separate piece of evidence per
  mechanism. Without it, a reviewer reads your win as specific to your data.

Scale down for a short paper by cutting **benchmarks**. Never by cutting T1, T3, F4, F5, the
mechanism section, or the negative results.

---

## Where limitations go

Of six papers, only BEDTime has a section literally titled *Limitations* — but **all five readable
ones state their limitation somewhere specific and findable**: GRPO in a "Scope" paragraph and the
conclusion, SAFARI in its worked appendix example, BinEval in a labelled Discussion subsection.

- **ACM tracks: give it its own numbered section**, immediately before or after the Conclusion.
  Never folded into Discussion. Both ACM papers do this.
- **Short papers: one honest sentence**, at the end of the abstract or the end of the conclusion.
- **Minimum bar, always**: a careful reader can find where the result stops being true.

Also state a **code/data availability line**, and repeat it in more than one place. Its absence in
The Verifier Tax is a reproducibility gap, not a model to copy.

---

## Venue page budgets observed

| Venue shape | Pages | Note |
|---|---|---|
| ACM companion tool demo | 4–6 | HeapLens is 5. Don't write it like a full paper. |
| ACM full paper (newer venues, e.g. CAIS) | up to 15 | Appendices after References sit outside the counted budget |
| Workshop paper (ICML/NeurIPS style) | 8–9 + appendix | SAFARI, GRPO |
| Full benchmark paper | 9–12 + appendix | BEDTime |

Appendices after the references are free space. Put prompts, extra tables, and the full worked
examples there — not in the counted pages.
