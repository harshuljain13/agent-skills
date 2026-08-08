# Final research report — template

Written by the Chief from the milestone results + research log. Amazon-flavored: lead with the
claim and the honest bottom line, not the methodology. A reviewer should get the verdict in 30
seconds and be able to reproduce it in an afternoon.

```markdown
# <Project> — research report

## Bottom line (the falsifiable claim, ruled on)
One sentence: what we set out to prove, and whether the evidence **supports / refutes / leaves it
unresolved** — with the headline number next to its baseline/chance level.
> e.g. "A 300M domain SLM writes fluent, mostly-accurate domain prose (val-loss ↓, coherent
> generations) but is **capacity-bound** on multi-step reasoning (MCQ 0.29 vs 0.25 chance) — proven
> a *size* limit: 5× training + 3× data did not move it."

## What we built (artifacts)
The artifact(s), where they live, and how to run them. Model/config/seed/data pointers.

## Milestones (the iterative path)
| # | Milestone (question) | Kill/advance criterion | Outcome | Decision |
|---|---|---|---|---|
| 1 | … | … | met / failed / partial | advanced / iterated / dropped |
Include the **dead ends** — they're results, and they stop the next team re-walking them.

## Evidence
Per key result: the two experiment tracks (approaches), the metric **with baseline**, the
**ablation** that isolates the cause, and the **adversarial-verification verdict** (what refutation
was tried, whether it survived, whether it independently replicated). No result appears here that
didn't survive verification — say so explicitly.

- Separate **fluency** results from **reasoning** results.
- Report **hard slices**, not just averages.
- Note where the two tracks **converged** (stronger) vs **diverged** (and how you resolved it).

## Interpretation
Why the results came out this way: capability vs artifact, size vs data vs training, signal vs
noise. What the numbers do and do **not** license you to claim.

## Novelty & patent-worthy callouts
Each claimed contribution → its closest prior art → why it survives (or where the team found the
prior art that kills it). Only survivors are claimed as novel.

## Limitations (what we could NOT establish)
The honest list. Confounds not ruled out, distributions not tested, baselines not run, questions
left open. A strong report has a substantial section here; a weak one omits it.

## Next steps
The cheapest experiments that would resolve the open questions or extend the win — ordered by
value-per-cost, each with its kill/advance criterion.

## Reproducibility appendix
Data sources + sizes + **licenses**; configs, seeds, environment; **cost table** (GPU-hrs × rate);
every command needed to rerun end-to-end. If it can't be rerun, the result isn't finished.
```

## Quality gate before the Chief ships the report
- [ ] Bottom line is **falsifiable** and stated with a baseline.
- [ ] Every reported number has a baseline/chance level beside it.
- [ ] Every headline result **survived adversarial verification** (and ideally replication).
- [ ] Fluency and reasoning claims are **separated**.
- [ ] Two independent angles are represented; divergence is explained, not hidden.
- [ ] Limitations section is substantive and honest.
- [ ] Novelty claims each name their closest prior art.
- [ ] The whole thing is **reproducible** from the appendix.
