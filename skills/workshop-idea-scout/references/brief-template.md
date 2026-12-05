# The 3-page topic brief

A fixed 11-section template. The order is not arbitrary — each section earns the right to
the next one. Three pages, hard limit: an idea that needs ten pages to explain its gap
doesn't have a gap yet.

Copy the skeleton at the bottom. The notes above it are what separates a brief that
survives contact with a reviewer from one that reads like a wish.

---

## Section by section

### [1] Why now

One paragraph, opening with a **dated** external event. Not a paper — a release, a post, a
price change, a production number.

> Good: "Z.ai's post of 17 September describes an agent that took a small flash model to
> production; Decagon's article of 28 October reports the same pattern at a different scale."

> Bad: "Recent work has shown increasing interest in efficient inference."

The date is the whole point. It is the evidence that this question is live rather than
merely unanswered. If your most recent trigger is nine months old, the gap probably closed
and you should re-run the scoop search before writing anything else.

### [2] What is known, and the prior-work check

Two paragraphs, then one sentence, then a label.

The paragraphs summarise the state of the art **in your axis vocabulary**, so the reader
can see the shape of the hole. Then the gap sentence:

> **Nobody has `<measured X>` across `<axis A>` at `<axis B>`.**

Then the posture label, which must match what your scoop search actually found:

- `Close work exists; question narrowed to the open part` — the honest default. Most briefs say this, and saying it costs you nothing.
- `Open problem` — rare, strong, and you will be asked to defend it.

Name the 2-3 closest papers here with resolved IDs. Burying them looks like you didn't find
them, which is worse than the competition itself.

### [3] Three research questions

Exactly three, numbered, each independently answerable. Three is the right number because
one is a single experiment (not a project) and five means you haven't decided what the
paper is about.

RQ1 should be the one your ≤$15 experiment answers. If none of the three can be attacked
for $15, the questions are too big — narrow them now rather than discovering it in week 3.

Each RQ needs a measurable quantity in it. "Is X better?" is not an RQ. "At what hit rate,
if any, does loading beat recomputing once GPU time is priced in?" is.

### [4] Approach

How you will measure, in enough detail that a skeptical reader can predict your confound
and you can pre-empt it. Name:

- the workload or trace, and where it comes from
- the engine/framework and version — versions matter and change results
- what is held fixed, and crucially *at what* (equal cost? equal memory? equal bytes?)
- what varies, and the grid: "21 cells = 7 context lengths × 3 hit rates"

Stating the grid size is how a reader checks your compute estimate against your ambition.

### [5] Week-by-week plan, split by owner

A table with a `Who` column. Even solo, splitting "me" from "agent" or "collaborator"
forces you to notice which weeks have no slack.

Week 1 is always: literature review complete, decision rule hashed, Exp01 run. The first
real experiment happens in week 1 — not week 4. An idea that takes three weeks to reach
its first number is an idea you cannot kill cheaply, which means you will finish it out of
sunk cost rather than merit.

### [6] New results we aim for

The specific artifacts — named tables and figures. "Table 2: cost per correct answer, 5
languages × 3 model sizes" rather than "we will analyse the results."

Drawing the empty tables now is the single highest-leverage thing in the brief: it turns
the project into a checklist and immediately reveals cells you have no way to fill.

### [7] How we evaluate

- **Baselines**, named, at least one embarrassingly simple. A paper without a simple baseline gets one supplied by a reviewer, and it will win.
- **Metrics**, with units, and the cost unit stated explicitly.
- **Hardware**, exactly: which GPU, which interconnect, which storage tier.
- **What equal-cost means here**, numerically.

### [8] Compute

A dollar range, the derivation, and the Exp01 stop:

> About $400-500 — roughly 140 GPU-hours on an L40S at about $2.40/hour. The first
> experiment is about $11 on one L40S, with a hard stop at $15.

Show the arithmetic. A single unexplained number is a guess, and the derivation is where
you notice the grid is 4× bigger than the budget. Typical honest ranges: $40-80 for a
cheap measurement paper, $400-700 for a grid across model sizes.

Real bills tend to come in well under brief estimates — single experiments of $6-15 are
normal. Estimate honestly anyway; the point of the number is to catch the idea that *can't*
be done cheaply.

### [9] Target venues

Name 2-3, with the family and why your shape fits. State archival status. If you've passed
the escalation test in `venues.md`, say which main track and which of the three tests was
hardest — that's the section a collaborator will argue with, productively.

### [10] Who we share it with

Co-authors, the outside reviewer for step 7, and anyone whose topic this is adjacent to.
If the idea is adjacent to someone's active work, name them here — it's how you avoid an
awkward conversation later, and it costs one line.

### [11] Risks

The section that makes negative results publishable. For each risk, state in advance **how
you will report that outcome**:

> "A hand-tuned watermark may match the gate on steady traffic. If it does, we report that
> a watermark is enough."

That sentence, written before the experiment, converts "our idea didn't work" into "we
determined that the simple method suffices" — which is a real contribution and frequently
the more useful one. Writing it afterwards is not the same thing and everyone can tell.

Close with references, every ID resolved through the API.

---

## Skeleton

```markdown
# <Title: the measurement, not the method>

**Layer:** <Serving | Kernels | Quantization | Parallelism | Agents | Speech | …>
**Arc:** <the theme this sits under>
**Owner:** <Free | Offered by X | Owned by X>
**Scoop risk:** broad <h/m/l> · narrowed <h/m/l> · searched <date>

## [1] Why now
<Dated external trigger, verbatim quote, why it makes this live.>

## [2] What is known
<Two paragraphs of state of the art in your axis vocabulary.>
<2-3 closest papers with resolved arXiv IDs.>

**Nobody has <measured X> across <axis A> at <axis B>.**

*Prior work: Close work exists; question narrowed to the open part.*

## [3] Research questions
1. <RQ1 — the one Exp01 answers, with a measurable quantity>
2. <RQ2>
3. <RQ3>

## [4] Approach
<Workload/trace · engine + version · held fixed at what · the grid, with cell count>

## [5] Plan
| Week | Who | What | Done when |
|---|---|---|---|
| 1 | | Lit review; rule hashed; Exp01 run | Rule fires one way |

## [6] New results we aim for
- Table 1: <name, axes>
- Figure 1: <name, what it shows>

## [7] How we evaluate
**Baselines:** <named, incl. one trivially simple>
**Metrics:** <with units and the cost unit>
**Hardware:** <GPU, interconnect, storage tier>
**Equal cost means:** <numerically>

## [8] Compute
<$range — derivation. Exp01 ~$N, hard stop $M.>

## [9] Target venues
<2-3, family, fit, archival status.>

## [10] Who we share it with
<Co-authors, outside reviewer, adjacent-work owners.>

## [11] Risks
| Risk | How we report that outcome |
|---|---|
| <the simple baseline matches us> | <we report the simple baseline is enough> |

## References
<Every ID resolved through the arXiv API.>
```
