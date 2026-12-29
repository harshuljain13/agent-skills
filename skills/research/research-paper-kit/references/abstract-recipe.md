# The abstract recipe

The abstract is the only part most people read. If it is hard to follow, the paper is rejected and
nobody ever learns the result was good. This file is a recipe, not advice.

Grounded in a close read of six accepted papers: SAFARI (arXiv:2606.24626, AIWILD@ICML 2026),
BinEval (arXiv:2606.27226), the GRPO policy-gradient analysis (arXiv:2606.29238), BEDTime
(arXiv:2509.05215), The Verifier Tax (ACM 10.1145/3786335.3813160), and HeapLens
(ACM 10.1145/3837729.3840479 — paywalled, style notes below do not rely on it).

---

## The shape, sentence by sentence

Write exactly these sentences, in this order. 6–8 sentences. **150–210 words.** Every one of the
five readable papers lands in that band; none pads past it.

| # | Sentence | Rule |
|---|---|---|
| 1 | **The plain-words problem.** | No acronym. No citation. No number. A 16-year-old understands it. |
| 2 | **What everyone does today, and why it breaks.** | Name the current approach and the specific way it fails. |
| 3 | **The gap, as a fact about the literature.** | "Nobody has X." One X. Not a feeling — a fact you checked. |
| 4 | **What we built, in one sentence, acronym spelled out once.** | `we introduce NAME (What It Stands For)`. One sentence only. |
| 5 | **The scale, concretely.** | How many datasets, models, items, people. Numbers, not adjectives. |
| 6 | **The headline number with its comparison point in the same breath.** | A number alone teaches nothing. |
| 7 | **The best/most surprising finding, flagged.** | Open with `Most significantly,` or `Notably,`. |
| 8 | **One honest sentence of scope or limitation.** | Where the result stops being true. |

Sentence 4 is the one people get wrong. It is **one** sentence. If your method needs three sentences
to describe in an abstract, the reader will not follow it and the method is probably too complicated
for the paper you are writing.

### Worked shape, from SAFARI

> *(1)* As autonomous agents tackle increasingly complex multi-step, multi-agent tasks, their
> execution trajectories have scaled beyond the constraints of even the largest context windows.
> *(2)* Current methods for effectively diagnosing agent failures load the full trajectory into an
> LLM's context window, which suffers from attention dilution and fails when agentic traces
> inevitably exceed context limits. *(4)* To address this, we introduce SAFARI (Scaling long-horizon
> Agentic Fault AttRibution via active Investigation), a framework that replaces linear context
> loading with a tool-augmented diagnostic loop. … *(6)* Our experiments demonstrate that SAFARI
> outperforms state-of-the-art results by 20% on the Who&When dataset within a 1M token budget, and
> by 19% on TRAIL GAIA subset on a 25K token budget. *(7)* **Most significantly,** SAFARI maintains
> a 0.58 precision even when the target fault resides 5x beyond the model's native context window, a
> scenario where traditional evaluators fail entirely.

168 words, 6 sentences, first number in sentence 5 of 6. Note what it does *not* do: no
"comprehensive framework", no "holistic", no three-clause method description.

---

## Hard rules

1. **No acronym in sentence 1.** All five readable papers obey this.
2. **Spell out your method's name exactly once, in parentheses, at first use.** Then use the short
   name.
3. **2–4 number-free sentences at the top.** Lead with the problem, not statistics. BEDTime runs 4
   number-free sentences before any figure; The Verifier Tax runs 2.
4. **A number is not mandatory — but a comparison is.** BinEval's abstract has **zero numbers** and
   still reads strong, because it names its baselines ("matches or outperforms UniEval and G-Eval").
   If you have one crisp number, use it; never force a weak one in.
5. **Every number arrives with its comparison point in the same sentence**: method + metric +
   dataset + baseline. `0.72 F1` is not a result. `0.72 F1 against a 0.66 majority-class floor` is.
6. **Save the best number for last, behind a signal phrase.** `Most significantly,` / `Notably,`.
   Never bury the best result in the middle.
7. **Three or more findings? Number them inline** — `(1)… (2)… (3)…`. BEDTime does this. Do not mash
   them into one run-on sentence.
8. **Coin one memorable name for the bad thing you found, and use it exactly once.** The Verifier Tax
   gets three names out of one paper: *Safety–Capability Gap*, *Integrity Leaks*, *verifier tax*.
   One name is a handle reviewers can repeat; four names is noise.
9. **End forward-looking or corrective**, not a flat restatement. Both ACM papers close by saying
   what prior work got wrong or what is needed next.
10. **One honest scope sentence.** GRPO names its own key limitation *inside* the result sentence.

---

## Banned from the abstract

These are the words that make a reviewer tired. None appears in any of the six papers' abstracts.

> novel framework · holistic · robust *(unless you measured robustness)* · paradigm · leverage ·
> synergy · comprehensive suite · we posit · non-trivial · rich representation · cutting-edge ·
> seamlessly · in-depth · multifaceted · we shed light on

Also banned: **any domain term you do not define in five words inline.** Proper-noun benchmark names
(`Who&When`, `τ-bench`) are fine undefined — those are names, not concepts. A *concept* the reader
must understand to parse your claim is not fine. SAFARI's one slip is "attention dilution", used and
never defined; don't copy that.

---

## The two gates

Run both before the abstract is done.

**Gate 1 — the read-aloud test.** Read the abstract out loud to an imagined 16-year-old. Now write
the version you actually *said*. If the spoken version is clearer, **the spoken version is your
abstract.** This fires roughly four times out of five.

**Gate 2 — the mechanical check.** Every one of these must pass:

```
word count                 150-210
sentence count             6-8
longest sentence           <= 35 words
acronyms in sentence 1     0
banned words               0
undefined concept terms    0
numbers without a floor    0
best number position       last third
scope/limitation sentence  present
```

A grader a reviewer will apply in ten seconds. Make it pass.

---

## Title and intro, briefly

**Title:** the thing you built or measured, plus the thing that is new. No colon-clause stacking
beyond one colon. `DoshaBench: ...` is fine; `DoshaBench: Towards a Holistic Framework for ...` is
not.

**First paragraph of the intro:** the same sentences 1–3 as the abstract, but with citations, and
room to breathe. If your intro's first paragraph does not survive being read on its own, it is not
an opening, it is background.
