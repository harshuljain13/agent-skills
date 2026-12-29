# Gap finding: triggers → crossings

How to get from "I read a blog post" to a sentence a reviewer accepts as an open question.

## Contents

1. Why triggers come from industry, not papers
2. The trigger log, and the filter
3. The axis menu
4. The crossing matrix
5. Weak → strong rewrites
6. Four gap shapes that are not crossings
7. Smell tests before you commit

---

## 1. Why triggers come from industry, not papers

Academic publication has 6-12 months of latency between the work and the paper. A vendor
engineering blog has days. If you start from papers, you are starting from a position
everyone else also occupies, and your "gap" is whatever is left over after a thousand
people picked. If you start from last month's release notes, the gap is wide because
nobody has had time yet.

This is also why the "[1] Why now" section of a good brief cites a dated post rather than a
citation. It is not informality — it is the evidence that the question is live.

Concretely, every trigger in the Vizuara corpus looks like one of these:

- A vendor describes a production system in a post dated weeks ago
- A lab open-sources an inference or training component
- An essay goes viral and the view count establishes practitioner demand
- A pricing page introduces a billing dimension nobody has measured against
- A runtime log reveals a workload shape nobody has replayed (e.g. one run spawning 633 subagents in 149 waves)

That last kind is the most valuable. A *measured workload shape* from someone else's
production system is a free trace for your evaluation, and "nobody has replayed this
traffic on an engine" is an unusually clean gap.

## 2. The trigger log, and the filter

Log triggers continuously, weekly at worst. Scouting works on inventory: ideas come from
having 40 dated triggers to cross against each other, not from thinking hard on demand.

**The filter: keep only claims asserted without a measurement.**

Keep:
- "Disk-backed KV cache is cheaper than recomputing." (asserted, no table)
- "Swapping models in and out is expensive." (asserted everywhere, measured nowhere)
- "Our agent takes a small model to production quality." (asserted, no cost accounting)

Discard:
- Claims that arrive with a benchmark table — already measured, go read it instead
- Claims about things you cannot access (closed weights, proprietary traces, hardware you can't rent)
- Claims that are true by definition rather than empirically

Record verbatim quotes with dates. Paraphrasing destroys the signal, because the signal is
precisely *how* unhedged the sentence was.

## 3. The axis menu

A crossing is two or more axes. Here are the ones that reliably produce publishable
crossings, with why each one works.

**Cost and resource axes** — these are what practitioners are paid about, so they carry
the most weight:

| Axis | Why it produces gaps |
|---|---|
| Dollars instead of FLOPs | Almost all published comparisons hold configuration equal, not cost. Holding *cost* equal often reverses the ranking. |
| Tail latency (p99) instead of mean | Means hide the behaviour that actually breaks SLOs. |
| Energy / joules | Rarely measured at all outside hardware venues. Nearly open ground for software-level questions. |
| Cost per *correct* answer, review included | Converts a quality claim into an economic one. Very few papers do this. |
| Equal-memory or equal-bytes comparison | Precision and caching papers usually compare at equal nominal precision, not equal real bytes. |

**Setting axes** — cheap to vary, so good as the second axis rather than the only one:

| Axis | Why it produces gaps |
|---|---|
| Model size sweep (e.g. 1B → 8B → 30B) | Most results are reported at one size and silently assumed to scale. |
| Non-English languages | Large literatures are English-only. Weak as a *sole* novelty axis; strong as a second one. |
| Cheap / PCIe-connected / consumer GPUs | Published systems work assumes NVLink and datacenter interconnect. Results often invert on PCIe. |
| Two engines, or two hardware generations | Cross-platform agreement is what separates a quirk from a mechanism. |
| Long context | Behaviour at 128k+ frequently contradicts behaviour at 4k. |

**Method axes:**

| Axis | Why it produces gaps |
|---|---|
| A frozen, honestly-tuned baseline | Headline speedups shrink dramatically against a tuned baseline. Measuring the shrinkage is itself a contribution. |
| Closed-loop vs open-loop evaluation | Replaying a fixed trace loses any behaviour that depends on the policy (retries, give-ups). |
| Correctness and integrity, not just speed | Silent wrongness in a fast path is a better paper than a 5% speedup. |

## 4. The crossing matrix

Mechanical candidate generation. Do this when you have inventory but no idea.

1. Put your dated triggers down one side of a table — each trigger's *unmeasured claim*, one per row.
2. Put the axis menu across the top.
3. In each cell, write the sentence "Nobody has measured `<this claim>` across `<this axis>`" and ask whether you believe it.
4. Most cells are either obviously measured or obviously uninteresting. You are hunting for the 2-3 cells that make you pause.
5. For cells that survive, cross a *second* axis in. The second axis is usually what takes it from "someone has probably done this" to genuinely open.

Then sanity-check: a cell that survives two axes but requires hardware you can't rent or
traces you can't get is not a candidate. Feasibility is part of novelty here, because the
reason the gap exists is often that it's hard — and if it's hard for the field it's hard
for you.

## 5. Weak → strong rewrites

**Weak:** "We evaluate 4-bit KV caches on Hindi."
Only novel axis is the language. Reads as an exercise.
**Strong:** "We measure 4-bit KV cache quality damage *per dollar saved*, across five
Indian languages and three model sizes, at equal real bytes."
Now there is a practitioner axis (dollars), an equal-cost comparison, and the language
axis is support rather than the whole claim.

**Weak:** "We propose a smarter admission controller for LLM serving."
A proposal, not a question. No gap stated, and the obvious baseline is unmentioned.
**Strong:** "A controller that sees only the request's call tree cuts tree completion time
by ≥20% over FCFS+LRU and over TTL pinning *at equal memory*. If TTL pinning comes within
5%, the simple policy is enough and we report that."
Now there is a number, two named baselines, an equal-resource constraint, and a kill clause.

**Weak:** "Disk KV caching is useful."
**Strong:** "Across 21 (context length × hit rate) cells on two storage tiers, we price
loading persisted KV against recomputing it, including GPU time, and find which cells —
if any — favour loading."
The grid is stated, the cost accounting is stated, and the answer "none of them" is a
publishable outcome rather than a failure.

**Weak:** "Agent frameworks are inefficient."
**Strong:** "We replay a public recursive-agent trace (633 subagents, 149 waves) on a real
engine and measure how often waiting parents are evicted and refilled under LRU."
A specific trace, a specific engine behaviour, a countable quantity.

Pattern across all four: **the strong version names the baselines, states the grid, picks a
cost unit, and says what outcome would be negative.**

## 6. Four gap shapes that are not crossings

Not everything worth doing is a crossing. These are the other productive shapes, and they
tend to have *higher* altitude because they are less crowded.

**Integrity / correctness gaps.** Something fast is silently wrong and nothing checks it.
Evidence often appears as an unexplained bug note in someone's lab notes ("the cache
restored wrong state in a smoke test, for a reason we did not find"). These are strong
because correctness bugs get cited *and* fixed, the first experiment is often CPU-only and
under $20, and systems venues like them. If you see an unresolved wrongness note in
anyone's repo, that is a gap and almost nobody is racing you for it.

**Methodology gaps.** Everyone's evaluation shares a bias, and you can show it reorders
their conclusions. The claim form is: "the standard evaluation misorders at least one pair
of real policies, and here is the correction." Mostly CPU, so very cheap. The risk is
social — you are critiquing other people's method — so be scrupulous about using their
work as a case study rather than re-proposing their contribution.

**Stale-state gaps.** A system caches or reuses something across a version boundary
(model refit, weight update, layout change) and nobody has characterised what happens.

**Replay-fidelity gaps.** A widely used trace or benchmark loses exactly the behaviour the
paper claims to study.

## 7. Smell tests before you commit

Run all five. Any "no" sends you back a step.

1. **Can I write the gap in one sentence with a number in it?** If not, it isn't a question yet.
2. **Can I name the two baselines I must beat, and is one of them embarrassingly simple?** If there's no simple baseline in the comparison, a reviewer will supply one and it will win.
3. **Is there an outcome that kills this?** If every outcome is interesting, none are.
4. **Is the first experiment under $15?** If not, narrow the grid until it is.
5. **Would a practitioner change something on Monday because of the answer?** If no, it's a workshop paper at best — which is fine, but know it now.
