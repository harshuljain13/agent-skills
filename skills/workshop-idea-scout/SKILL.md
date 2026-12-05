---
name: workshop-idea-scout
description: >
  Scout, pressure-test and pre-register research ideas that can become real workshop
  papers in weeks on a tiny GPU budget — and tell you honestly which ones could reach a
  main track. Use this skill whenever Harshul is looking for a research topic or angle:
  "find me a research idea", "what should I work on next", "is this novel", "has anyone
  measured this", "scoop risk", "has this been done already", "turn this observation into
  a paper idea", "which workshop should this go to", "is this workshop-sized or main-track",
  "write a topic brief", "pre-register this experiment", "what's the kill test", "design a
  cheap first experiment", or any time he brings a blog post, release note, GitHub issue,
  viral thread or someone else's research topic list and wonders what paper is hiding in
  it. Also use when he wants to audit an idea he already has for novelty, ownership
  (is someone already running this?) or prior art before spending money on GPUs. Produces
  a 3-page topic brief, a dated scoop-risk search, and a hash-locked decision rule with a
  kill clause and a dollar guard. Hand off to `research-paper-kit` once an idea survives,
  and to `applied-science-team` to actually run it.
---

# Workshop Idea Scout

A method for finding research ideas that are **small enough to finish**, **novel enough to
publish**, and **cheap enough to kill**. Reverse-engineered from how Vizuara's research
desk produces 37 workshop-targeted topics a season, plus the one step they skip.

**The core bet:** most publishable gaps are not new ideas. They are *crossings of existing
axes that nobody has measured*, found by reading industry output rather than papers. The
paper's contribution is the measurement, and the measurement is cheap.

**The thing that makes this honest:** the decision rule is written and hashed *before* the
first dollar is spent, and the first experiment is designed so it can kill the idea. If
you can only find experiments that confirm, you don't have a research question — you have
a marketing claim.

---

## The pipeline

Seven steps. Steps 1-4 cost nothing but time (budget ~2 days per idea, no GPU). Step 5 is
a gate. Only step 6 spends money.

| # | Step | Gate to pass | Output |
|---|---|---|---|
| 1 | Harvest triggers | Claim is asserted but unmeasured | `triggers.md` entries |
| 2 | State the gap as a crossing | Has a practitioner axis | One sentence |
| 3 | Dated scoop search | Scoop risk ≤ medium on the narrowed claim | `literature-review.md` §scoop |
| 4 | Ownership + altitude check | Not someone else's live topic; venue named | Owner label + venue |
| 5 | Pre-register | Rule hashed, kill clause real, dollar guard set | `decision_rule.json` + lock |
| 6 | Run Exp01 (≤$15) | Rule fires one way or the other | `lab-notes.md` |
| 7 | Outside review | One person who didn't run it reads rule + result | Review note |

Work the steps in order. Skipping step 3 is how you spend a month on a paper that came out
in October. Skipping step 5 is how you end up with a result you can't defend, because you
chose the threshold after seeing the data.

---

## Step 1 — Harvest triggers, not papers

Read what industry *shipped*, not what academia *published*. Papers are 6-12 months of
latency; a vendor blog post is 6-12 days. The gap you want is in that window.

Sources, in rough order of yield:
- Vendor engineering blogs and release notes (inference engines, model labs, agent companies)
- RFCs and issue trackers of the systems people actually run (e.g. vLLM, SGLang, llm-d, Dynamo)
- Open weight / open code releases and their accompanying posts
- Viral essays and threads — the view count *is* the evidence that practitioners care
- Pricing pages and billing docs (a new per-token price is a new cost axis to measure)

**The filter that matters: keep only claims asserted without a measurement.** You are
looking for sentences of the form "X is faster / cheaper / better" with no table behind
them. The best gap statement in the whole Vizuara corpus is a student starter repo saying
a thing is *"asserted everywhere and, as far as we can find, measured nowhere."* That is
the shape. Log each trigger with its date and a verbatim quote — the date is what makes
"[1] Why now" writable later.

Use `assets/triggers.md` as the running log. Quote, don't paraphrase; paraphrases lose the
unmeasured-ness.

## Step 2 — State the gap as a crossing

Write it in exactly this shape, then stop and look at it:

> **Nobody has measured `<quantity>` across `<axis A>` at `<axis B>`.**

Common axes that produce publishable crossings: model size, language (non-English),
precision / quantization format, dollars instead of FLOPs, cheap or PCIe-connected GPUs,
tail latency, energy, correctness-including-review-cost, and a frozen baseline held at
*equal cost* rather than equal configuration.

**Pick at least one axis that a practitioner is paid to care about** — dollars, tail
latency, correctness, energy. A crossing whose only novel axis is novelty itself (a new
language, a new dataset, one more model) reads as an exercise, and reviewers say so. The
difference between "we measured FP4 damage in a new language" and "we priced FP4 damage
per correct answer including human review" is the difference between a poster and a talk.

Read `references/gap-finding.md` for the full axis menu, the crossing matrix that
generates candidates mechanically, and worked before/after examples of weak crossings
rewritten into strong ones.

## Step 3 — Run a dated scoop search

This is the step that saves whole months, and it is the step everyone skips because it
feels like admin. It isn't: it is the only thing standing between you and a duplicate.

Run the protocol in `references/scoop-search.md`. In short: ~25 date-sorted queries over a
stated window, every candidate ID resolved through the arXiv API (never from memory), the
3-5 closest papers read in full, and then **two separate risk labels**:

- scoop risk for **the broad claim** (often high — that's fine and expected)
- scoop risk for **the narrowed claim** you will actually test (must be ≤ medium to proceed)

Searching arXiv alone is not enough for systems work. Also search the issue trackers and
RFC threads of the relevant engines — a lot of this ground is covered in GitHub issues that
will never become papers, and a reviewer who runs that engine will know.

`scripts/arxiv_scoop.py` runs the query list, dedups by ID, and writes the dated candidate
table so you spend your attention on reading rather than on tabulating:

```bash
python scripts/arxiv_scoop.py --queries queries.txt --since 2026-09-01 \
    --out docs/scoop-candidates.md
```

Write down corrections you find along the way. If a trigger post claimed "20x" and the
paper it cites says 20%, that correction belongs in the review in its own section — it is
genuinely useful to a reader and it proves you read the source.

## Step 4 — Ownership and altitude

**Ownership.** Before claiming an idea, label it. People get territorial about live topics,
and taking one without asking is a real cost to a real relationship:

- **Owned** — a public repo with experiments exists. Someone is running it. Don't take it; collaborate or pick another.
- **Offered** — it's on someone's published topic list but unstarted. Still theirs. Ask first.
- **Free** — not on anyone's list. Yours.

**Altitude — the step the source method skips.** A crossing alone is a workshop paper.
That is a perfectly good outcome and most ideas should stay there. But if you want a main
track, apply this test honestly:

1. Does the measurement reveal a **mechanism** that forces a different design — not just a number?
2. Does it hold on **two engines or two hardware types**, so it isn't one implementation's quirk?
3. Can you add a **general result** — a bound, or a law that predicts a third setting you didn't measure?

All three yes → main track is reachable; add the system or policy that the mechanism
implies. Any no → it is a workshop paper, and saying so now is worth more than discovering
it at submission. `references/venues.md` maps idea shapes to venue families and carries the
escalation test in full.

Name the target venue *before* running anything. The venue sets the evaluation bar, and an
evaluation designed for the wrong venue is wasted money.

## Step 5 — Pre-register, then hash

Copy `assets/decision_rule.json`, fill it in, lock it:

```bash
python scripts/lock_decision_rule.py lock decision_rule.json
# → writes decision_rule.sha256

python scripts/lock_decision_rule.py verify decision_rule.json  # exit 1 on mismatch
```

Call `verify` at the top of your analysis script and let it refuse to run on a changed
rule. This is not bureaucracy — it is the only mechanism that makes "we predicted this"
checkable by someone who wasn't there.

The rule needs four things, and a rule missing any of them is not a rule:

- **confirm** — the threshold that means the hypothesis held
- **kill** — the threshold that means it's dead. *Must be reachable.* If no plausible outcome triggers the kill, rewrite the question.
- **middle** — what you'll report when it lands between them, which is the most likely outcome
- **budget** — a dollar guard with a hard stop that the controller enforces, not a number in a doc

Write the risks section now too, while you still don't know the answer: "if the simple
baseline matches our clever thing, we report that the simple baseline is enough." Deciding
in advance how to read a negative result is what makes a negative result publishable
instead of embarrassing.

## Step 6 — One cheap experiment that can kill it

Target **≤$15 and one GPU for the first experiment.** Pick the single cell of the grid most
likely to kill the idea, not the one most likely to look good. Then run the rule.

In the lab notes, keep two sections rigorously apart:

- **What the rule decided in advance** — carries weight
- **What we noticed only afterwards** — interesting, carries less weight, say so

Mixing them is the most common way honest people produce dishonest papers. Ablations and
grid-filling come after the kill test passes, and are the right place to lean on a coding
agent with staged prompts.

## Step 7 — Get one outside review

One person who did not run the experiment reads the decision rule and the result. The
source method's own lab notes admit this was missing — *"nobody outside the run reviewed
them."* It costs an hour and it's the cheapest defect-catcher available.

---

## Output format

Default deliverable is a **3-page brief** using the 11-section template in
`references/brief-template.md`. The sections exist in that order because each one earns the
next: no "why now" means no reason to read, no prior-work check means no reason to believe
the gap, no compute number means no reason to think it's finishable.

Keep it to three pages. The constraint is load-bearing — an idea that needs ten pages to
explain its gap doesn't have a gap yet.

When asked for a quick scan rather than a brief, report candidates as a table with:
idea · owner label · the crossing (one sentence) · kill test · GPU cost · venue · scoop risk.
Rank by (feasibility × novelty), not by how exciting the idea sounds.

## Honesty rules

These are the rules that make the output trustworthy, which is the only reason to use a
method instead of just brainstorming:

- **State what you read and what you skimmed.** "I read 15 of 37 briefs in full and the rest by section headers" is a stronger document than silence.
- **Never cite an ID you haven't resolved.** Resolve every arXiv ID through the API before it appears in prose. A hallucinated reference costs the whole paper.
- **Date every claim about the state of the art.** Scoop searches go stale in weeks.
- **Separate pre-registered from post-hoc** everywhere, not just in the lab notes.
- **Report the kill.** An idea killed by a $9 experiment is a success of the method and belongs in the brief's outcome.

## Where this hands off

- Idea survives steps 1-5 → **`research-paper-kit`** to scaffold the repo and write the manuscript skeleton.
- Ready to actually run the study → **`applied-science-team`**.
- Venue chosen and you need the submission text → **`talks-and-proposals`** (also logs it to the CFP database).
- Want the scouting captured as notes rather than a brief → **`deep-dive`**.

## Reference files

| File | Read it when |
|---|---|
| `references/gap-finding.md` | Turning triggers into crossings; axis menu; weak→strong rewrites |
| `references/scoop-search.md` | Running the dated search; building queries; labeling risk |
| `references/venues.md` | Choosing a venue; the main-track escalation test |
| `references/brief-template.md` | Writing the 3-page brief, section by section |
| `assets/decision_rule.json` | Pre-registration template |
| `assets/triggers.md` | Running trigger log template |
| `scripts/arxiv_scoop.py` | Running the query sweep and dedup |
| `scripts/lock_decision_rule.py` | Hashing and verifying the rule |
